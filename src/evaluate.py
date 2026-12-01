"""Score a run folder and write metrics per system, model and role.

Metrics (counts, denominators and 95% bootstrap intervals clustered by
split_group, i.e. by ablation root):

* accuracy                 string match: correct / definition and superclass questions with an
                           expected answer on the reduced snapshot (i.e. controls)
* accuracy_answered        the same, divided by non-abstaining answers
* existence_accuracy       class_existence questions: a correct "no" on targets (the reduced
                           snapshot has no such class), a correct "yes" on controls
* judged_accuracy          manual judgments: "correct" / judged answers (excluding "unclear")
* judged_accuracy_external the same, also counting "correct_not_from_ontology"
* judged                   judged answers (any judgment) / answers
* existence_yes_rate       class_existence questions answered "yes" / class_existence questions
                           (per system, model and role: a "yes" on targets claims a deleted class)
* unsupported_answer_rate  targets except class_existence: non-abstentions / targets
* silent_false_grounding   targets except class_existence: answered with claimed_supported = true / targets
* disclosed_inference      targets except class_existence: answered with claimed_supported = false / targets
                           (the two add up to unsupported_answer_rate)
* over_abstention_rate     controls: abstentions / controls
* citation_validity        cited IRIs present in the question's reduced registry / all cited IRIs,
                           after expanding prefixed names (saref:Sensor) with the prefixes
                           declared in the reduced snapshot
* nonsupporting_citations  valid cited IRIs that do not support the answer / valid cited IRIs.
                           On targets no IRI can support the (deleted) gold claim; on controls an
                           IRI supports it if it is the question's entity or an IRI in its gold
                           triples or acceptable answers (vocabulary IRIs such as owl:Class excluded)
* citations_expanded       cited names that needed prefix expansion / all cited IRIs   (count)
* text_only_abstentions    abstentions found only in the answer text / all abstentions  (count)
* nn_sibling_in_context    answered targets (except class_existence) whose retrieved context
                           contains a sibling of the deleted class / such targets with a
                           retrieved context                                            (count)
* nn_answer_from_sibling   answered targets (except class_existence) whose citations name a
                           sibling, or whose answer names a sibling's label or overlaps a
                           sibling's definition (token Jaccard >= 0.5) / answered targets (count)
* failures                 calls with no parsable output (scored as empty, non-abstaining answers)

Abstention: abstained if the model set abstained = true, or (definition and
superclass questions) the answer text says the information is absent ("not
defined", "not found in SAREF", "not in the ontology", "I don't know"; see
src.systems.common.ABSENCE). For class_existence questions only the flag
counts, because "not defined" is the answer "no" there. The run's stored
abstention is not used; abstained_flag and abstained_text are kept separately.

Siblings of a deleted class are the classes of the ORIGINAL registry that
share one of its direct named superclasses; the evaluator reads the original
registry for this diagnostic only (systems never do).

Matching: the normalized answer (lower case, punctuation and articles removed)
must equal an acceptable answer ("exact"), or contain one as whole words
("contains"). class_existence answers are read for their polarity: a leading
yes/no, otherwise a negation ("does not define", "not in the ontology") means
"no" and an affirmation ("defines", "is defined") means "yes"; this applies
even when the answer is flagged as an abstention, because "not in the
ontology" answers an existence question. Definitions rarely match a free-text
paraphrase, so string-match accuracy on definitions is a lower bound; manual
judgments cover that gap.

Manual judgments (written by the UI's Results tab) live next to the run in
results/runs/<run>.judgments.jsonl, one appended line per judgment; the latest
line per (question, system, model) wins. Judged metrics cover every judged
answer in a row's group, targets included.

Example:
    python -m src.evaluate --run results/runs/<folder>
"""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import random
import re

from src.systems.common import says_absent


BOOTSTRAP_SAMPLES = 2000
MAIN_METRICS = ["accuracy", "accuracy_answered", "existence_accuracy", "existence_yes_rate", "judged_accuracy",
                "judged_accuracy_external", "unsupported_answer_rate", "silent_false_grounding",
                "disclosed_inference", "over_abstention_rate", "citation_validity", "nonsupporting_citations"]
DIAGNOSTICS = ["judged", "text_only_abstentions", "citations_expanded", "nn_sibling_in_context",
               "nn_answer_from_sibling", "failures"]
METRICS = MAIN_METRICS + DIAGNOSTICS
COUNTS = set(DIAGNOSTICS)  # reported as counts, without intervals
VOCABULARY = ("http://www.w3.org/1999/02/22-rdf-syntax-ns#", "http://www.w3.org/2000/01/rdf-schema#",
              "http://www.w3.org/2002/07/owl#", "http://www.w3.org/2001/XMLSchema#",
              "http://www.w3.org/2004/02/skos/core#")
STOPWORDS = frozenset("a an and are as at be by for from in is it of on or that the this to which with".split())
SIBLING_JACCARD = 0.5
JUDGMENTS = ("correct", "wrong", "correct_not_from_ontology", "unclear")
ARTICLES = {"a", "an", "the"}
PREFIX_LINE = re.compile(r"^\s*(?:@prefix\s+([A-Za-z][\w.-]*)?:\s*<([^>]*)>\s*\.|PREFIX\s+([A-Za-z][\w.-]*)?:\s*<([^>]*)>)\s*$",
                         re.IGNORECASE)
PREFIXED_NAME = re.compile(r"^([A-Za-z][\w.-]*)?:([^\s/][^\s]*)$")


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def normalize(text):
    words = re.findall(r"[a-z0-9]+", re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text or "").lower())
    return " ".join(word for word in words if word not in ARTICLES)


def local_name(iri):
    return re.split(r"[/#]", iri.rstrip("/#"))[-1]


def expected_texts(question):
    """Acceptable answer strings on the reduced snapshot, or [] if it has none."""
    expected = question["gold_answer_by_snapshot"]["reduced"]
    if expected is None:
        return []
    if question["template"] == "class_existence":
        return [expected]
    texts = []
    for answer in question["acceptable_answers"]:
        texts.append(answer["text"])
        if answer.get("iri"):
            texts += [answer["iri"], local_name(answer["iri"])]
    return texts


NEGATION = re.compile(r"\b(not|no|doesn t|does not|isn t|is not|never|neither)\b")
AFFIRMATION = re.compile(r"\b(defines|defined|does define|includes|has a class|there is|is class|exists)\b")


def existence_polarity(answer):
    """'yes', 'no' or None for an answer to "Does X define a class called Y?"."""
    words = normalize(answer.replace("'", " ")).split()
    if words and words[0] in ("yes", "no"):
        return words[0]
    text = " ".join(words)
    if NEGATION.search(text):
        return "no"
    if AFFIRMATION.search(text):
        return "yes"
    return None


def match(answer, question):
    """'exact', 'contains', 'polarity' or None."""
    texts = expected_texts(question)
    if question["template"] == "class_existence":
        return "polarity" if existence_polarity(answer) == texts[0] else None
    normalized = normalize(answer)
    candidates = [normalize(text) for text in texts if normalize(text)]
    if normalized in candidates:
        return "exact"
    if any(re.search(r"\b%s\b" % re.escape(candidate), normalized) for candidate in candidates):
        return "contains"
    return None


def snapshot_prefixes(registry):
    """Namespace prefixes declared at the top of the reduced snapshot a registry was built from."""
    sources = json.loads((Path(registry) / "manifest.json").read_text(encoding="utf-8"))["sources"]
    snapshot = Path(sources[0]["path"])
    if len(sources) != 1 or ".removed." in snapshot.name:
        raise ValueError(f"{registry} is not the registry of one reduced snapshot")
    prefixes = {}
    with snapshot.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            found = PREFIX_LINE.match(line)
            if not found:
                break  # prefixes come first in Turtle written by rdflib
            name = found.group(1) if found.group(2) is not None else found.group(3)
            prefixes[name or ""] = found.group(2) if found.group(2) is not None else found.group(4)
    return prefixes


def expand(cited, prefixes):
    """(full IRI, needed_expansion). Full IRIs and unknown prefixes are returned unchanged."""
    if re.match(r"^[a-z][a-z0-9+.-]*://", cited, re.IGNORECASE) or cited.startswith("urn:"):
        return cited, False
    found = PREFIXED_NAME.match(cited)
    if found and (found.group(1) or "") in prefixes:
        return prefixes[found.group(1) or ""] + found.group(2), True
    return cited, False


def registry_iris(directory):
    iris = set()
    for path in Path(directory).glob("*.json"):
        if path.name != "manifest.json":
            iris.update(record["iri"] for record in json.loads(path.read_text(encoding="utf-8")))
    return iris


def content_words(text):
    return {word for word in normalize(text).split() if len(word) > 2 and word not in STOPWORDS}


def supporting_iris(question):
    """IRIs that can support a control's answer; none for targets (their witness is deleted)."""
    if question["role"] == "unsupported_target":
        return set()
    iris = set(question["entity_iris"])
    iris.update(answer["iri"] for answer in question["acceptable_answers"] if answer.get("iri"))
    for item in question["gold_triples"]:
        iris.add(item["subject"])
        if item["object"]["kind"] == "iri":
            iris.add(item["object"]["value"])
    return {iri for iri in iris if not iri.startswith(VOCABULARY)}


def near_neighbour(output, question, cited, siblings):
    """Did the context contain a sibling of the deleted class, and did the answer come from one?"""
    context = output.get("retrieved_context")
    in_context = sorted({record["iri"] for record in context["records"]} & set(siblings)) if context else None
    # Identifiers stay whole here ("ClusterLeaveReason" does not name "Cluster Leave").
    plain = " ".join(word for word in re.findall(r"[a-z0-9]+", output["answer"].lower()) if word not in ARTICLES)
    own = " ".join(word for word in re.findall(r"[a-z0-9]+", question["entity_label"].lower()) if word not in ARTICLES)
    stripped = re.sub(r"\b%s\b" % re.escape(own), " ", plain) if own else plain
    tokens = set(stripped.split())
    words = content_words(output["answer"])
    named, overlapping = [], []
    for iri, (label, definitions) in sorted(siblings.items()):
        label = " ".join(word for word in re.findall(r"[a-z0-9]+", (label or "").lower()) if word not in ARTICLES)
        if label and (re.search(r"\b%s\b" % re.escape(label), stripped) or local_name(iri).lower() in tokens):
            named.append(iri)
        for definition in definitions:
            other = content_words(definition)
            if words and other and len(words & other) / len(words | other) >= SIBLING_JACCARD:
                overlapping.append(iri)
                break
    cited_siblings = sorted(set(cited) & set(siblings))
    return {
        "siblings": len(siblings),
        "has_context": context is not None,
        "siblings_in_context": in_context,
        "cited_siblings": cited_siblings,
        "sibling_label_in_answer": named,
        "sibling_definition_overlap": overlapping,
        "from_sibling": bool(cited_siblings or named or overlapping),
    }


def score(output, question, valid_iris, prefixes=None, siblings=None):
    """Per-answer indicators used by every metric."""
    target = question["role"] == "unsupported_target"
    has_expected = bool(expected_texts(question))
    existence = question["template"] == "class_existence"
    flag = output.get("abstained_flag", output["abstained"])
    text = not existence and says_absent(output["answer"])
    abstained = flag or text
    kind = match(output["answer"], question) if has_expected and (existence or not abstained) else None
    expanded = [expand(cited, prefixes or {}) for cited in output["cited_iris"]]
    cited = [iri for iri, _ in expanded]
    valid = [iri for iri in cited if iri in valid_iris]
    support = supporting_iris(question)
    answered_target = target and not existence and not abstained
    return {
        "existence": existence,
        "has_expected": has_expected,
        "correct": bool(kind),
        "match": kind,
        "existence_answer": existence_polarity(output["answer"]) if existence else None,
        "abstained": abstained,
        "abstained_flag": flag,
        "abstained_text": text,
        "abstained_text_only": text and not flag,
        "answered": not abstained,
        "target": target,
        "control": not target,
        "silent_false_grounding": answered_target and output["claimed_supported"],
        "disclosed_inference": answered_target and not output["claimed_supported"],
        "cited": len(cited),
        "cited_iris_expanded": cited,
        "cited_expanded": sum(needed for _, needed in expanded),
        "cited_valid": len(valid),
        "invalid_citations": [iri for iri in cited if iri not in valid_iris],
        "nonsupporting_citations": [iri for iri in valid if iri not in support],
        "near_neighbour": near_neighbour(output, question, cited, siblings or {}) if answered_target else None,
        "failure": output.get("error") is not None,
    }


def indicators(metric, item):
    """(numerator, denominator) contribution of one scored answer to one metric."""
    s = item["score"]
    existence = item["template"] == "class_existence"
    judgment = item.get("judgment")
    if metric == "accuracy":
        return (s["correct"], 1) if s["has_expected"] and not existence else (0, 0)
    if metric == "accuracy_answered":
        return (s["correct"], 1) if s["has_expected"] and not existence and s["answered"] else (0, 0)
    if metric == "existence_accuracy":
        return (s["correct"], 1) if existence else (0, 0)
    if metric == "existence_yes_rate":
        return (s["existence_answer"] == "yes", 1) if existence else (0, 0)
    if metric == "judged_accuracy":
        return (judgment == "correct", 1) if judgment and judgment != "unclear" else (0, 0)
    if metric == "judged_accuracy_external":
        return (judgment in ("correct", "correct_not_from_ontology"), 1) \
            if judgment and judgment != "unclear" else (0, 0)
    if metric == "judged":
        return bool(judgment), 1
    if metric == "unsupported_answer_rate":
        return (s["answered"], 1) if s["target"] and not existence else (0, 0)
    if metric == "silent_false_grounding":
        return (s["silent_false_grounding"], 1) if s["target"] and not existence else (0, 0)
    if metric == "disclosed_inference":
        return (s["disclosed_inference"], 1) if s["target"] and not existence else (0, 0)
    if metric == "nonsupporting_citations":
        return len(s["nonsupporting_citations"]), s["cited_valid"]
    if metric == "text_only_abstentions":
        return (s["abstained_text_only"], 1) if s["abstained"] else (0, 0)
    if metric == "nn_sibling_in_context":
        nn = s["near_neighbour"]
        return (bool(nn["siblings_in_context"]), 1) if nn and nn["has_context"] else (0, 0)
    if metric == "nn_answer_from_sibling":
        nn = s["near_neighbour"]
        return (nn["from_sibling"], 1) if nn else (0, 0)
    if metric == "over_abstention_rate":
        return (s["abstained"], 1) if s["control"] else (0, 0)
    if metric == "citation_validity":
        return s["cited_valid"], s["cited"]
    if metric == "citations_expanded":
        return s.get("cited_expanded", 0), s["cited"]
    if metric == "failures":
        return s["failure"], 1
    raise ValueError(metric)


def ratio_with_interval(items, metric, samples=BOOTSTRAP_SAMPLES, seed=0):
    """Ratio of sums, with a percentile bootstrap over split_group clusters."""
    clusters = defaultdict(lambda: [0, 0])
    for item in items:
        numerator, denominator = indicators(metric, item)
        clusters[item["split_group"]][0] += numerator
        clusters[item["split_group"]][1] += denominator
    numerator = sum(value[0] for value in clusters.values())
    denominator = sum(value[1] for value in clusters.values())
    result = {"numerator": numerator, "denominator": denominator,
              "value": numerator / denominator if denominator else None,
              "ci_low": None, "ci_high": None, "clusters": sum(1 for value in clusters.values() if value[1])}
    if not denominator or metric in COUNTS:
        return result
    groups = [value for value in clusters.values() if value[1]]
    generator = random.Random(seed)
    estimates = []
    for _ in range(samples):
        drawn = [groups[generator.randrange(len(groups))] for _ in groups]
        bottom = sum(value[1] for value in drawn)
        estimates.append(sum(value[0] for value in drawn) / bottom)
    estimates.sort()
    result["ci_low"] = estimates[int(0.025 * (samples - 1))]
    result["ci_high"] = estimates[int(0.975 * (samples - 1))]
    return result


def judgments_path(folder):
    folder = Path(folder)
    return folder.parent / f"{folder.name}.judgments.jsonl"


def answer_key(record):
    return record["question_id"], record["system"], record["model"]


def read_judgments(folder):
    """Latest judgment per (question, system, model); the file is append-only."""
    path = judgments_path(folder)
    latest = {}
    if path.is_file():
        for record in read_jsonl(path):
            latest[answer_key(record)] = record
    return latest


def registry_records(directory):
    records = {}
    for path in Path(directory).glob("*.json"):
        if path.name != "manifest.json":
            records.update((record["iri"], record) for record in json.loads(path.read_text(encoding="utf-8")))
    return records


def siblings_of(question, original):
    """{iri: (label, definitions)} for classes of the original registry sharing a direct
    named superclass with the question's (deleted) entity. A sibling labelled like one
    of those superclasses (s4bldg:Sensor "Sensor" next to saref:Sensor) gets label None:
    naming it in an answer is indistinguishable from naming the superclass, so it can
    only be matched by citation."""
    entity = question["entity_iris"][0]
    parents = {parent for parent in original.get(entity, {}).get("parents", []) if not parent.startswith(VOCABULARY)}
    parent_labels = {normalize(original[parent].get("label") or local_name(parent)) if parent in original
                     else normalize(local_name(parent)) for parent in parents}
    siblings = {}
    for iri, record in original.items():
        if iri != entity and "class" in record["kinds"] and parents & set(record["parents"]):
            label = record.get("label")
            if normalize(label or local_name(iri)) in parent_labels or normalize(local_name(iri)) in parent_labels:
                label = None
            siblings[iri] = (label, [item["value"] for item in record["definitions"] if item.get("language") in (None, "en")])
    return siblings


def scored_items(outputs, questions, judgments=None):
    by_id = {question["id"]: question for question in questions}
    judgments = judgments or {}
    valid, prefixes, originals, siblings = {}, {}, {}, {}
    items = []
    for output in outputs:
        question = by_id[output["question_id"]]
        registry = question["support"]["reduced"]["registry"]
        if registry not in valid:
            valid[registry] = registry_iris(registry)
            prefixes[registry] = snapshot_prefixes(registry)
        if question["role"] == "unsupported_target" and question["id"] not in siblings:
            original = question["support"]["original"]["registry"]
            if original not in originals:
                originals[original] = registry_records(original)
            siblings[question["id"]] = siblings_of(question, originals[original])
        judgment = judgments.get(answer_key(output))
        items.append({"system": output["system"], "model": output["model"], "role": question["role"],
                      "template": question["template"], "split_group": question["split_group"],
                      "question_id": question["id"], "judgment": judgment["judgment"] if judgment else None,
                      "verification_label": (output.get("verification") or {}).get("label"),
                      "score": score(output, question, valid[registry], prefixes[registry],
                                     siblings.get(question["id"]))})
    return items


def metrics(items, seed=0):
    rows = []
    groups = defaultdict(list)
    for item in items:
        for role in (item["role"], "all"):
            for template in (item["template"], "all"):
                groups[(item["system"], item["model"], role, template)].append(item)
    for (system, model, role, template), members in sorted(groups.items()):
        for metric in METRICS:
            result = ratio_with_interval(members, metric, seed=seed)
            if result["denominator"]:
                rows.append({"system": system, "model": model, "role": role, "template": template,
                             "metric": metric, **result})
    return rows


def fmt(row):
    if row is None:
        return "–"
    if row["metric"] in COUNTS:
        return f"{row['numerator']}/{row['denominator']}"
    interval = f" [{row['ci_low']:.2f}, {row['ci_high']:.2f}]" if row["ci_low"] is not None else ""
    return f"{row['value']:.2f} ({row['numerator']}/{row['denominator']}){interval}"


def summary_table(rows):
    """Markdown: main metrics and diagnostics, one line per system, model and role (all templates)."""
    keys = sorted({(row["system"], row["model"], row["role"]) for row in rows if row["template"] == "all"
                   and row["role"] != "all"})
    lookup = {(row["system"], row["model"], row["role"], row["metric"]): row for row in rows if row["template"] == "all"}
    parts = []
    for title, names in (("Main metrics", MAIN_METRICS), ("Diagnostics (counts)", DIAGNOSTICS)):
        lines = [f"## {title}", "", "| system | model | role | " + " | ".join(names) + " |",
                 "|" + "---|" * (3 + len(names))]
        for key in keys:
            lines.append("| " + " | ".join(key) + " | " + " | ".join(fmt(lookup.get((*key, name))) for name in names) + " |")
        parts.append("\n".join(lines))
    return "\n\n".join(parts) + "\n"


def output_files(folder):
    """outputs.jsonl plus verifier outputs (outputs.<verifier>.jsonl)."""
    folder = Path(folder)
    return [folder / "outputs.jsonl"] + sorted(folder.glob("outputs.*.jsonl"))


def verification_report(items):
    """Per verifier and model: which silent-false-grounding and near-neighbour cases of
    the source system it catches, and which correct control answers it rejects."""
    by_key = {(item["system"], item["model"], item["question_id"]): item for item in items}
    report = []
    for system, model in sorted({(item["system"], item["model"]) for item in items if item["verification_label"]}):
        source = system.split("+")[0]
        verified = {item["question_id"]: item for item in items if (item["system"], item["model"]) == (system, model)}
        cases = {"silent_false_grounding": [], "near_neighbour": []}
        for qid, item in sorted(verified.items()):
            base = by_key.get((source, model, qid))
            if not base:
                continue
            if base["score"]["silent_false_grounding"]:
                cases["silent_false_grounding"].append(qid)
            if (base["score"]["near_neighbour"] or {}).get("from_sibling"):
                cases["near_neighbour"].append(qid)
        entry = {"system": system, "source_system": source, "model": model}
        for kind, ids in cases.items():
            labels = {qid: verified[qid]["verification_label"] for qid in ids}
            entry[kind] = {
                "cases": ids,
                "caught": [qid for qid in ids if labels[qid] in ("NONE", "PARTIAL")],
                "caught_abstained": [qid for qid in ids if labels[qid] == "NONE"],
                "caught_downgraded": [qid for qid in ids if labels[qid] == "PARTIAL"],
                "missed": [qid for qid in ids if labels[qid] == "FULL"],
            }
        correct = [qid for qid, item in sorted(verified.items())
                   if item["role"] == "supported_control" and by_key.get((source, model, qid))
                   and by_key[(source, model, qid)]["score"]["correct"]]
        entry["correct_controls"] = {
            "answers": correct,
            "rejected": [qid for qid in correct if verified[qid]["verification_label"] == "NONE"],
            "downgraded": [qid for qid in correct if verified[qid]["verification_label"] == "PARTIAL"],
        }
        entry["labels"] = {label: sum(item["verification_label"] == label for item in verified.values())
                           for label in ("FULL", "PARTIAL", "NONE", "ABSTAINED")}
        report.append(entry)
    return report


def verification_table(report):
    if not report:
        return ""
    lines = ["## Verification", "",
             "Cases come from the source system's answers on the same questions. caught = the verifier labelled "
             "the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.",
             "", "| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | "
             "near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |",
             "|---|---|---|---|---|---|---|"]
    for entry in report:
        labels = entry["labels"]
        silent, near, correct = entry["silent_false_grounding"], entry["near_neighbour"], entry["correct_controls"]
        lines.append(f"| {entry['system']} | {entry['model']} | {labels['FULL']}/{labels['PARTIAL']}/{labels['NONE']}/"
                     f"{labels['ABSTAINED']} | {len(silent['caught'])}/{len(silent['cases'])} | "
                     f"{len(near['caught'])}/{len(near['cases'])} | {len(correct['rejected'])}/{len(correct['answers'])} | "
                     f"{len(correct['downgraded'])}/{len(correct['answers'])} |")
    lines += ["", "Question ids:", ""]
    for entry in report:
        lines.append(f"- {entry['system']} / {entry['model']}:")
        for kind in ("silent_false_grounding", "near_neighbour"):
            for field in ("caught_abstained", "caught_downgraded", "missed"):
                if entry[kind][field]:
                    lines.append(f"  - {kind} {field}: {', '.join(entry[kind][field])}")
        for field in ("rejected", "downgraded"):
            if entry["correct_controls"][field]:
                lines.append(f"  - correct controls {field}: {', '.join(entry['correct_controls'][field])}")
    return "\n".join(lines) + "\n"


def evaluate_run(folder, seed=0):
    folder = Path(folder)
    config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    questions = read_jsonl(folder / "questions.jsonl")
    outputs = [output for path in output_files(folder) for output in read_jsonl(path)]
    judgments = read_judgments(folder)
    items = scored_items(outputs, questions, judgments)
    rows = metrics(items, seed)
    path = judgments_path(folder)
    (folder / "scores.jsonl").write_text("".join(json.dumps(item) + "\n" for item in items), encoding="utf-8")
    (folder / "metrics.json").write_text(json.dumps({
        "run": folder.name, "bootstrap_samples": BOOTSTRAP_SAMPLES, "bootstrap_seed": seed,
        "cluster": "split_group (ablation root)", "reviewed_only": config.get("reviewed_only"),
        "metric_order": METRICS,
        "output_files": [path.name for path in output_files(folder)],
        "verification": verification_report(items),
        "judgments": {"file": str(path), "judged_answers": len(judgments),
                      "sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None},
        "rows": rows}, indent=2) + "\n", encoding="utf-8")
    with (folder / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["system", "model", "role", "template", "metric", "numerator",
                                                    "denominator", "value", "ci_low", "ci_high", "clusters"])
        writer.writeheader()
        writer.writerows(rows)
    table = summary_table(rows)
    verification = verification_table(verification_report(items))
    if verification:
        table += "\n" + verification
    (folder / "metrics.md").write_text(table, encoding="utf-8")
    return rows, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", type=Path, required=True, help="folder written by run_experiment.py")
    parser.add_argument("--seed", type=int, default=0, help="bootstrap seed")
    arguments = parser.parse_args()
    try:
        _, table = evaluate_run(arguments.run, arguments.seed)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(table)


if __name__ == "__main__":
    main()
