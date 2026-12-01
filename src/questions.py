"""Generate paired benchmark questions for one ablation, with gold answers from RDF.

Python writes every question from asserted triples, so gold answers, gold IRIs
and witness triples are correct by construction. An optional local LLM (Ollama)
only rephrases the template wording; each rephrasing is validated and falls back
to the template if it changes the entity, drops the ontology name or reveals the
answer.

* Unsupported targets: the deleted classes listed in the ablation manifest,
  with facts read from the ORIGINAL registry.
* Supported controls: close neighbours of the deleted classes (siblings under
  the same direct superclass first, then classes in the same lobe), read from
  the REDUCED registry, excluding collateral and residual-mention subjects;
  about one control question per target question by default.

Support on each snapshot is checked by direct lookup, not assumed. The system
under test must only ever see the reduced registry, never this output.

Example:
    python -m src.questions --original-registry results/registry-saref \\
        --reduced-registry results/registry-agri-without-pluviometer \\
        --manifest data/ablated/agri-without-pluviometer.manifest.json \\
        --output results/questions-agri-without-pluviometer.jsonl --template-only
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import re
import sys
import urllib.request

from rdflib import OWL, RDF, RDFS


SCHEMA_VERSION = 2
SUBCLASS = str(RDFS.subClassOf)
RDF_TYPE = str(RDF.type)
CLASS_TYPES = (str(OWL.Class), str(RDFS.Class))
CONTROL_POLICY = (
    "siblings sharing a direct named superclass with a deleted class (same lobe first, then other lobes), "
    "then other classes in a deleted class's lobe; seeded order within each tier, classes with both a "
    "definition and a superclass first; classes are added until control questions >= target questions "
    "(or until --controls classes); collateral and residual-mention subjects are excluded"
)
OLLAMA_URL = "http://localhost:11434"
PARAPHRASE_SCHEMA = {
    "type": "object",
    "properties": {"question": {"type": "string"}},
    "required": ["question"],
}
PARAPHRASE_SYSTEM = (
    "You rewrite benchmark questions about an ontology so they read naturally.\n"
    "Rules:\n"
    "- Keep exactly the same meaning; ask for exactly the same information.\n"
    "- Keep the term \"{label}\" and the name \"{ontology}\" word for word.\n"
    "- Do not add facts, hints, examples, options or an answer.\n"
    "- Output one question on one line, ending with a question mark.\n"
    "Respond with JSON: {{\"question\": \"...\"}}"
)
MAX_QUESTION_LENGTH = 200


# ---------------------------------------------------------------- inputs
def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_registry(directory):
    """Index a registry directory by entity IRI and record its file hashes."""
    directory = Path(directory)
    manifest_path = directory / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError(f"Not a registry directory (no manifest.json): {directory}")
    index, hashes = {}, {}
    for path in sorted(directory.glob("*.json")):
        if path.name == "manifest.json":
            continue
        hashes[path.name] = sha256_file(path)
        for record in json.loads(path.read_text(encoding="utf-8")):
            index[record["iri"]] = record
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {
        "path": str(directory.resolve()),
        "manifest": manifest,
        "manifest_sha256": sha256_file(manifest_path),
        "file_sha256": hashes,
        "index": index,
    }


def source_hashes(sources):
    return sorted(source["sha256"] for source in sources)


def check_provenance(original, reduced, ablation):
    """Refuse registries that were not built from this ablation's inputs."""
    if source_hashes(original["manifest"]["sources"]) != source_hashes(ablation["source"]["sources"]):
        raise ValueError("Original registry was not built from the same files as the ablation source")
    reduced_hashes = source_hashes(reduced["manifest"]["sources"])
    reduced_file = Path(ablation["reduced_path"])
    if not reduced_file.is_file() or reduced_hashes != [sha256_file(reduced_file)]:
        raise ValueError(f"Reduced registry was not built from the ablation output {reduced_file}")


# ---------------------------------------------------------------- templates
def is_english(record):
    return record.get("language") in (None, "en")


def label_of(index, iri):
    record = index.get(iri)
    if record and record["label"]:
        return record["label"]
    return re.split(r"[/#]", iri.rstrip("/#"))[-1]


def ambiguous_labels(index):
    counts = {}
    for record in index.values():
        if record["label"]:
            key = record["label"].strip().lower()
            counts[key] = counts.get(key, 0) + 1
    return {label for label, count in counts.items() if count > 1}


def scope_name(record, ontology, ambiguous):
    """Name the lobe only when the label alone would be ambiguous."""
    return record["lobe"] if (record["label"] or "").strip().lower() in ambiguous else ontology


def triple(subject, predicate, value):
    return {"subject": subject, "predicate": predicate, "object": value}


def question_specs(record, index, ontology, ambiguous):
    """Template questions for one class: existence, definition and direct named parents."""
    label = record["label"] or label_of(index, record["iri"])
    scope = scope_name(record, ontology, ambiguous)
    iri = record["iri"]
    specs = []
    class_types = [value for value in record["types"] if value in CLASS_TYPES]
    if class_types:
        specs.append({
            "template": "class_existence",
            "question": f'Does {scope} define a class called "{label}"?',
            "gold_answer": "yes",
            "acceptable_answers": [{"text": "yes"}],
            "gold_triples": [triple(iri, RDF_TYPE, {"kind": "iri", "value": value}) for value in class_types],
            "support_query": "ASK { <%s> <%s> ?type . VALUES ?type { %s } }"
                             % (iri, RDF_TYPE, " ".join(f"<{value}>" for value in class_types)),
            "expected_bindings": [{"type": value} for value in class_types],
            "leak_terms": [],
        })
    definitions = [item for item in record["definitions"] if is_english(item)]
    if definitions:
        specs.append({
            "template": "definition",
            "question": f'How does {scope} define "{label}"?',
            "gold_answer": definitions[0]["value"],
            "acceptable_answers": [{"text": item["value"]} for item in definitions],
            "gold_triples": [
                triple(iri, item["predicate"], {"kind": "literal", "value": item["value"], "language": item["language"]})
                for item in definitions
            ],
            "support_query": "SELECT ?p ?definition WHERE { <%s> ?p ?definition . "
                             "FILTER(isLiteral(?definition)) VALUES ?p { %s } }"
                             % (iri, " ".join(sorted({f"<{item['predicate']}>" for item in definitions}))),
            "expected_bindings": [{"p": item["predicate"], "definition": item["value"]} for item in definitions],
            "leak_terms": [item["value"] for item in definitions],
        })
    parents = record["parents"]
    if parents:
        answers = [{"text": label_of(index, parent), "iri": parent} for parent in parents]
        specs.append({
            "template": "direct_superclass",
            "question": f'In {scope}, which class is "{label}" a direct subclass of?',
            "gold_answer": answers[0]["text"],
            "acceptable_answers": answers,
            "gold_triples": [triple(iri, SUBCLASS, {"kind": "iri", "value": parent}) for parent in parents],
            "support_query": "SELECT ?parent WHERE { <%s> <%s> ?parent . FILTER(isIRI(?parent)) }" % (iri, SUBCLASS),
            "expected_bindings": [{"parent": parent} for parent in parents],
            "leak_terms": [answer["text"] for answer in answers],
        })
    for spec in specs:
        spec.update(label=label, scope=scope)
    return specs


def guessable_from_name(spec):
    """True when a superclass answer is spelled out in the entity's own label
    (e.g. "Weight sensor" -> Sensor)."""
    if spec["template"] != "direct_superclass":
        return False
    label = set(words(spec["label"]))
    return any(words(answer["text"]) and set(words(answer["text"])) <= label
               for answer in spec["acceptable_answers"])


def answer_on(spec, is_supported):
    """Expected answer given one snapshot. Existence questions are about the
    snapshot's own declarations, so absence means "no"; for the other templates
    an unsupported snapshot gives no answer (null), not a negative one."""
    if spec["template"] == "class_existence":
        return "yes" if is_supported else "no"
    return spec["gold_answer"] if is_supported else None


def supported(registry, gold_triples):
    """Direct lookup: at least one gold witness triple is asserted in the snapshot."""
    for item in gold_triples:
        record = registry["index"].get(item["subject"])
        if not record:
            continue
        for subject, predicate, value in record["asserted_triples"]:
            if (subject["value"], predicate["value"]) == (item["subject"], item["predicate"]) \
                    and value["kind"] == item["object"]["kind"] and value["value"] == item["object"]["value"]:
                return True
    return False


# ---------------------------------------------------------------- paraphrase
def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def validate_paraphrase(text, spec):
    """Reasons to reject a rephrased question; empty means accepted."""
    reasons = []
    text = (text or "").strip()
    lowered = text.lower()
    if not text or "\n" in text:
        reasons.append("empty or multi-line")
    if len(text) > MAX_QUESTION_LENGTH:
        reasons.append("too long")
    if not text.endswith("?") or text.count("?") != 1:
        reasons.append("not a single question")
    if spec["label"].lower() not in lowered:
        reasons.append("entity term changed or missing")
    if spec["scope"].lower() not in lowered:
        reasons.append("ontology or lobe name missing")
    if "http" in lowered or ":" in text:
        reasons.append("contains an IRI or prefixed name")
    if spec["template"] == "direct_superclass":
        # "the subclass of X" asks for X's children: the reverse direction.
        label = re.escape(spec["label"].lower())
        if re.search(r"(sub-?class(es)?|child(ren)?|subtypes?) of\W+(the\s+)?(class\s+)?\W*" + label + r"\b", lowered) \
                or "subclasses" in lowered:
            reasons.append("asks for subclasses instead of the superclass")
        elif not re.search(r"superclass|parent|broader|subclass of|sub-class of|kind of|type of|is a\b", lowered):
            reasons.append("superclass relation no longer explicit")
    # The answer must not appear outside the entity's own label.
    remainder = " ".join(words(lowered.replace(spec["label"].lower(), " ")))
    template_remainder = " ".join(words(spec["question"].lower().replace(spec["label"].lower(), " ")))
    for term in spec["leak_terms"]:
        term_words = words(term)
        if spec["template"] == "definition":
            # Any three consecutive definition words not already in the template wording.
            grams = {" ".join(term_words[i:i + 3]) for i in range(len(term_words) - 2)}
            if any(gram in remainder and gram not in template_remainder for gram in grams):
                reasons.append("reveals part of the definition")
                break
        elif term_words and re.search(r"\b%s\b" % re.escape(" ".join(term_words)), remainder) \
                and not re.search(r"\b%s\b" % re.escape(" ".join(term_words)), template_remainder):
            reasons.append("reveals the answer")
            break
    return reasons


def http_json(url, payload=None, timeout=300):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


class OllamaParaphraser:
    def __init__(self, model, url=OLLAMA_URL, seed=0):
        self.model, self.url, self.seed = model, url.rstrip("/"), seed
        tags = http_json(f"{self.url}/api/tags")["models"]
        match = next((item for item in tags if item["name"] == model), None)
        if not match:
            raise ValueError(f"Ollama model {model!r} is not installed; available: {[item['name'] for item in tags]}")
        self.options = {"temperature": 0, "seed": seed}
        self.info = {
            "provider": "ollama",
            "model": model,
            "digest": match["digest"],
            "details": match.get("details", {}),
            "ollama_version": http_json(f"{self.url}/api/version")["version"],
            "options": self.options,
            "format": PARAPHRASE_SCHEMA,
            "system_prompt_template": PARAPHRASE_SYSTEM,
        }

    def __call__(self, spec, ontology):
        system = PARAPHRASE_SYSTEM.format(label=spec["label"], ontology=spec["scope"])
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": spec["question"]}],
            "format": PARAPHRASE_SCHEMA,
            "options": self.options,
            "stream": False,
        }
        started = datetime.now(timezone.utc).isoformat()
        response = http_json(f"{self.url}/api/chat", payload)
        raw = response["message"]["content"]
        try:
            text = json.loads(raw)["question"]
        except (ValueError, KeyError, TypeError):
            text = None
        return {
            "system_prompt": system,
            "user_prompt": spec["question"],
            "raw_response": raw,
            "candidate": text,
            "requested_at": started,
            "eval_count": response.get("eval_count"),
            "total_duration_ns": response.get("total_duration"),
        }


# ---------------------------------------------------------------- assembly
def question_id(template, iri):
    return "q-" + hashlib.sha256(f"{template}|{iri}".encode("utf-8")).hexdigest()[:12]


def rank_controls(reduced, ablation, deleted_records, seed):
    """Candidate control classes in tier order: (tier, record, shared superclasses)."""
    excluded = set(ablation["collateral"]["lost_predicates"]) | set(ablation["removed_class_iris"])
    for records in ablation["residual_textual_mentions"].values():
        excluded.update(record["subject"] for record in records)
    parents = {parent for record in deleted_records for parent in record["parents"]
               if not parent.startswith((str(OWL), str(RDFS), str(RDF)))}
    lobes = {record["lobe"] for record in deleted_records}
    tiers = {"sibling_same_lobe": [], "sibling_other_lobe": [], "same_lobe": []}
    for iri, record in sorted(reduced["index"].items()):
        if "class" not in record["kinds"] or iri in excluded:
            continue
        shared = sorted(set(record["parents"]) & parents)
        if shared:
            tiers["sibling_same_lobe" if record["lobe"] in lobes else "sibling_other_lobe"].append((record, shared))
        elif record["lobe"] in lobes:
            tiers["same_lobe"].append((record, shared))
    generator = random.Random(seed)
    ranked = []
    for tier, items in tiers.items():
        generator.shuffle(items)
        # Stable sort: complete classes (definition and superclass) first, seeded order otherwise.
        items.sort(key=lambda item: not (item[0]["parents"] and any(is_english(d) for d in item[0]["definitions"])))
        ranked.extend((tier, record, shared) for record, shared in items)
    return ranked


def build_questions(original, reduced, ablation, controls=None, seed=0, paraphraser=None, log=None):
    """Rows for one ablation. controls=None picks about one control question per
    target question; an integer picks exactly that many control classes."""
    ontology = ablation["ontology"]
    deleted = ablation["removed_class_iris"]
    missing = [iri for iri in deleted if iri not in original["index"]]
    if missing:
        raise ValueError(f"Deleted classes missing from the original registry: {missing}")
    residual = ablation["residual_summary"]["by_strength"]
    ablation_info = {
        "root": ablation["root"],
        "subtree_size": ablation["removed_class_count"],
        "collateral_subjects": ablation["collateral"]["subject_count"],
        "residual_identifier": residual.get("identifier", 0),
        "residual_phrase": residual.get("phrase", 0),
        "residual_word": residual.get("word", 0),
    }
    snapshots = {
        name: {"registry": registry["path"], "registry_manifest_sha256": registry["manifest_sha256"]}
        for name, registry in (("original", original), ("reduced", reduced))
    }
    ambiguous = ambiguous_labels(original["index"])
    deleted_records = [original["index"][iri] for iri in deleted]
    plans = [("unsupported_target", record, question_specs(record, original["index"], ontology, ambiguous),
              {"rule": "deleted_class", "policy": "every class removed by the ablation"})
             for record in deleted_records]
    target_questions = sum(len(specs) for _, _, specs, _ in plans)
    control_questions = control_classes = 0
    for tier, record, shared in rank_controls(reduced, ablation, deleted_records, seed):
        if (control_questions >= target_questions) if controls is None else (control_classes >= controls):
            break
        specs = question_specs(record, reduced["index"], ontology, ambiguous)
        if not specs:
            continue
        plans.append(("supported_control", record, specs, {
            "rule": tier, "shared_superclasses": shared, "target_classes": deleted,
            "seed": seed, "policy": CONTROL_POLICY,
        }))
        control_questions += len(specs)
        control_classes += 1

    rows = []
    for role, record, specs, selection in plans:
        for spec in specs:
            support = {name: supported(registry, spec["gold_triples"])
                       for name, registry in (("original", original), ("reduced", reduced))}
            expected = {"unsupported_target": {"original": True, "reduced": False},
                        "supported_control": {"original": True, "reduced": True}}[role]
            if support != expected:
                raise AssertionError(f"Support check failed for {record['iri']} ({spec['template']}): {support}")
            paraphrase = None
            question = spec["question"]
            if paraphraser:
                paraphrase = paraphraser(spec, ontology)
                paraphrase["rejection_reasons"] = validate_paraphrase(paraphrase["candidate"], spec)
                paraphrase["accepted"] = not paraphrase["rejection_reasons"]
                if paraphrase["accepted"]:
                    question = paraphrase["candidate"].strip()
                if log:
                    log(f"  {'ok ' if paraphrase['accepted'] else 'REJ'} {paraphrase['candidate']}"
                        + ("" if paraphrase["accepted"] else f"  ({'; '.join(paraphrase['rejection_reasons'])})"))
            rows.append({
                "id": question_id(spec["template"], record["iri"]),
                "question": question,
                "question_template": spec["question"],
                "wording": "paraphrase" if question != spec["question"] else "template",
                "template": spec["template"],
                "role": role,
                "lobe": record["lobe"],
                "entity_iris": [record["iri"]],
                "entity_label": spec["label"],
                "gold_answer": spec["gold_answer"],
                "gold_answer_by_snapshot": {name: answer_on(spec, support[name]) for name in support},
                "acceptable_answers": spec["acceptable_answers"],
                "gold_triples": spec["gold_triples"],
                "support_query": spec["support_query"],
                "expected_bindings": spec["expected_bindings"],
                "query_semantics": "asserted triples only; no reasoning",
                "support": {name: {"supported": support[name], **snapshots[name]} for name in snapshots},
                "guessable_from_name": guessable_from_name(spec),
                "ablation": ablation_info,
                "selection": selection,
                "split_group": ablation["root"],
                "paraphrase": paraphrase,
                "review_status": "unreviewed",
                "review_rationale": None,
            })
    return rows


def count_rows(rows):
    counts = {
        "questions": len(rows),
        "unsupported_target": sum(row["role"] == "unsupported_target" for row in rows),
        "supported_control": sum(row["role"] == "supported_control" for row in rows),
        "paraphrased": sum(row["wording"] == "paraphrase" for row in rows),
        "by_template": {},
    }
    for row in rows:
        counts["by_template"][row["template"]] = counts["by_template"].get(row["template"], 0) + 1
    return counts


def generate(original_registry, reduced_registry, manifest, output, controls=None, seed=0,
             paraphraser=None, command=None, log=None):
    """Check provenance, build the rows and write output plus its .meta.json; never overwrites."""
    output, manifest = Path(output), Path(manifest)
    meta_path = output.with_suffix(".meta.json")
    if output.exists() or meta_path.exists():
        raise FileExistsError(f"{output} or its .meta.json exists; choose a new file name")
    original = load_registry(original_registry)
    reduced = load_registry(reduced_registry)
    ablation = json.loads(manifest.read_text(encoding="utf-8"))
    check_provenance(original, reduced, ablation)
    started = datetime.now(timezone.utc).isoformat()
    rows = build_questions(original, reduced, ablation, controls, seed, paraphraser, log)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    meta = {
        "schema_version": SCHEMA_VERSION,
        "command": command or sys.argv,
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "manifest": str(manifest.resolve()),
        "manifest_sha256": sha256_file(manifest),
        "original_registry": {key: original[key] for key in ("path", "manifest_sha256", "file_sha256")},
        "reduced_registry": {key: reduced[key] for key in ("path", "manifest_sha256", "file_sha256")},
        "controls": "auto: about one control question per target question" if controls is None else controls,
        "control_policy": CONTROL_POLICY,
        "seed": seed,
        "paraphraser": paraphraser.info if paraphraser else None,
        "counts": count_rows(rows),
        "note": "benchmark artifact: never give this file, the original registry or the manifest to a system under test",
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return rows, meta


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--original-registry", type=Path, required=True, help="registry of the full ontology")
    parser.add_argument("--reduced-registry", type=Path, required=True, help="registry of the ablated ontology")
    parser.add_argument("--manifest", type=Path, required=True, help="*.manifest.json written by src.ablate")
    parser.add_argument("--output", type=Path, required=True, help="JSON Lines file to write")
    wording = parser.add_mutually_exclusive_group(required=True)
    wording.add_argument("--template-only", action="store_true", help="no LLM; keep template wording")
    wording.add_argument("--model", help="Ollama model used only to rephrase, e.g. qwen2.5:7b-instruct")
    parser.add_argument("--controls", type=int, default=None,
                        help="control classes to pick (default: about one control question per target question)")
    parser.add_argument("--seed", type=int, default=0, help="seed for control ordering and the LLM")
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    arguments = parser.parse_args()
    try:
        paraphraser = None if arguments.template_only else \
            OllamaParaphraser(arguments.model, arguments.ollama_url, arguments.seed)
        rows, meta = generate(arguments.original_registry, arguments.reduced_registry, arguments.manifest,
                              arguments.output, arguments.controls, arguments.seed, paraphraser,
                              log=lambda line: print(line, file=sys.stderr))
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"{len(rows)} questions written to {arguments.output} ({meta['counts']})")

if __name__ == "__main__":
    main()
