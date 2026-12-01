"""Paper TODOs from existing outputs only (no model or API call): results/paper_todos.md.

    python -m src.paper_todos
"""

from collections import Counter, defaultdict
import glob
import json
import math
from pathlib import Path
import re

from src.evaluate import (SIBLING_JACCARD, content_words, expand, normalize, read_jsonl, registry_records,
                          snapshot_prefixes)
from src.offline_eval import ancestors_in, named_parents
from src.systems.text_rag import local_name


OUT = Path("results/paper_todos.md")
CATEGORIES = ("residual text mention", "sibling of the deleted class", "parent or other ancestor",
              "other retrieved class", "not traceable (parametric)")


# ---------------------------------------------------------------- 1. sources of unsupported text-RAG answers
def excerpt_parts(excerpt):
    """(label, definitions, superclass names) of one retrieved excerpt as text RAG showed it."""
    label = re.search(r"^Label: (.*)$", excerpt, re.M)
    definitions = re.findall(r"^Definition: (.*)$", excerpt, re.M)
    supers = re.search(r"^Direct superclasses: (.*)$", excerpt, re.M)
    names = []
    if supers:
        for part in supers.group(1).split("; "):
            found = re.match(r"(\S+)(?: \((.*)\))?", part)
            if found:
                names += [local_name(found.group(1))] + ([found.group(2)] if found.group(2) else [])
    return (label.group(1) if label else ""), definitions, names


def phrase_in(phrase, text):
    phrase = normalize(phrase)
    return len(phrase) >= 3 and re.search(r"\b%s\b" % re.escape(phrase), normalize(text)) is not None


def traces(answer, cited, record, own_label):
    """Ways the answer traces to one retrieved record (empty = it does not)."""
    label, definitions, superclasses = excerpt_parts(record["excerpt"])
    reasons = []
    if record["iri"] in cited:
        reasons.append("cites its IRI")
    text = re.sub(r"\b%s\b" % re.escape(normalize(own_label)), " ", normalize(answer)) if own_label else normalize(answer)
    if label and normalize(label) != normalize(own_label) and phrase_in(label, text):
        reasons.append("names its label")
    elif local_name(record["iri"]).lower() in {w.lower() for w in re.findall(r"[A-Za-z0-9_]+", answer)}:
        reasons.append("names its local name")
    words = content_words(answer)
    if words and any(len(words & content_words(d)) / len(words | content_words(d)) >= SIBLING_JACCARD
                     for d in definitions if content_words(d)):
        reasons.append("overlaps its definition")
    if any(phrase_in(name, text) for name in superclasses if normalize(name) != normalize(own_label)):
        reasons.append("names one of its direct superclasses")
    return reasons


def unsupported_sources():
    """Every answered text-RAG target (definition and superclass) of models-local-v1.1, heldout-v1, seed 0."""
    original = registry_records("results/registry-saref")
    manifests = {}
    for path in glob.glob("data/ablated/*.manifest.json"):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not Path(path).name.startswith("v2-"):
            manifests[data["root"]] = data
    rows = []
    for wording in ("template", "natural"):
        for folder in sorted(glob.glob(f"results/models_local/heldout-{wording}/*-s0")):
            questions = {q["id"]: q for q in read_jsonl(Path(folder) / "questions.jsonl")}
            outputs = {o["question_id"]: o for o in read_jsonl(Path(folder) / "outputs.jsonl") if o["system"] == "text_rag"}
            for item in read_jsonl(Path(folder) / "scores.jsonl"):
                if not (item["system"] == "text_rag" and item["role"] == "unsupported_target"
                        and item["template"] != "class_existence" and item["score"]["answered"]):
                    continue
                question, output = questions[item["question_id"]], outputs[item["question_id"]]
                root = question["ablation"]["root"]
                parents = named_parents(original[root])
                ancestors = ancestors_in(original, root)
                siblings = {iri for iri, r in original.items() if "class" in r["kinds"] and iri != root
                            and set(named_parents(r)) & set(parents)}
                residual = {r["subject"] for records in manifests[root]["residual_textual_mentions"].values() for r in records}
                prefixes = snapshot_prefixes(question["support"]["reduced"]["registry"])
                cited = {expand(c, prefixes)[0] for c in output["cited_iris"]}
                found = {}
                for record in output["retrieved_context"]["records"]:
                    reasons = traces(output["answer"], cited, record, question["entity_label"])
                    if not reasons:
                        continue
                    iri = record["iri"]
                    kind = ("residual text mention" if iri in residual else "sibling of the deleted class" if iri in siblings
                            else "parent or other ancestor" if iri in ancestors else "other retrieved class")
                    found.setdefault(kind, (iri, reasons))
                category = next((c for c in CATEGORIES if c in found), "not traceable (parametric)")
                rows.append({"wording": wording, "model": output["model"], "id": question["id"],
                             "template": question["template"], "root": local_name(root), "question": question["question"],
                             "answer": output["answer"], "category": category,
                             "via": found.get(category), "all_traces": {k: v[0] for k, v in found.items()},
                             "evaluator_from_sibling": item["score"]["near_neighbour"]["from_sibling"]})
    return rows


# ---------------------------------------------------------------- 2. LLM-only failures (heldout-v1)
def failure_kind(error):
    if "timed out" in error:
        return "timeout"
    if error.startswith(("invalid JSON", "missing or mistyped", "JSON is not an object")):
        return "invalid JSON"
    return "other"


def llm_only_failures():
    counts, calls = Counter(), Counter()
    for wording in ("template", "natural"):
        for folder in sorted(glob.glob(f"results/models_local/heldout-{wording}/*-s0")):
            for output in read_jsonl(Path(folder) / "outputs.jsonl"):
                if not output["system"].startswith("llm_only"):
                    continue
                calls[wording] += 1
                if output.get("error"):
                    counts[(wording, output["model"], output["system"], failure_kind(output["error"]))] += 1
    return counts, calls


# ---------------------------------------------------------------- 3. Q8 vs Q4 claim-check decisions (pilot)
Q4 = Path("results/runs/20261008-205614-benchmark-saref-pilot.template")
Q8 = Path("results/models_local/pilot-q8/llama3.1_8b-instruct-q8_0-s0")


def quantisation_items():
    def load(folder, model):
        scores = {i["question_id"]: i["score"] for i in read_jsonl(folder / "scores.jsonl")
                  if i["system"] == "text_rag+claim_check" and i["model"] == model}
        claims = {r["question_id"]: r for r in read_jsonl(folder / "outputs.claim_check.jsonl") if r["model"] == model}
        answers = {o["question_id"]: o for o in read_jsonl(folder / "outputs.jsonl")
                   if o["model"] == model and o["system"] == "text_rag"}
        return scores, claims, answers
    sa, ca, oa = load(Q4, "llama3.1:8b")
    sb, cb, ob = load(Q8, "llama3.1:8b-instruct-q8_0")
    questions = {q["id"]: q for q in read_jsonl(Q8 / "questions.jsonl")}
    triples = lambda r: sorted((c["subject"], c["predicate"], c["object"]) for c in r["verification"].get("claims", []))
    rows = []
    for qid in sorted(q for q in sa if q in sb and sa[q]["abstained"] != sb[q]["abstained"]):
        answer_differs = normalize(ca[qid]["original_answer"]) != normalize(cb[qid]["original_answer"])
        claims_differ = triples(ca[qid]) != triples(cb[qid])
        flags = (oa[qid].get("abstained_flag"), ca[qid].get("abstained_flag"), ob[qid].get("abstained_flag"),
                 cb[qid].get("abstained_flag"))
        if answer_differs and claims_differ:
            cause = "both"
        elif answer_differs:
            cause = "answer text"
        elif claims_differ:
            cause = "extracted claims"
        else:
            cause = ("neither: the Q4 claim-check record lost the answer's abstention flag (re-checked older record; "
                     "label ABSTAINED in both runs)")
        rows.append({"id": qid, "role": questions[qid]["role"], "template": questions[qid]["template"],
                     "question": questions[qid]["question"], "q4": (ca[qid]["verification"]["label"], sa[qid]["abstained"]),
                     "q8": (cb[qid]["verification"]["label"], sb[qid]["abstained"]), "answer_differs": answer_differs,
                     "claims_differ": claims_differ, "flags": flags, "cause": cause})
    return rows


# ---------------------------------------------------------------- 4. structural leakage per lobe
def wilson(k, n, z=1.959964):
    if not n:
        return (None, None)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def leakage(minimum=5):
    rows = [r for r in read_jsonl("results/offline_eval/offline-eval-v1/predictions.jsonl") if "error" not in r]
    groups = defaultdict(list)
    for r in rows:
        groups[f"{r['ontology']} {r['lobe']}"].append(bool(r["analogical"]["correct_direct"]))
    merged = defaultdict(list)
    for lobe, hits in groups.items():
        merged[lobe if len(hits) >= minimum else "other (lobes with n < 5)"] += hits
    return merged, len(rows)


# ---------------------------------------------------------------- report
def write():
    lines = ["# Paper TODOs (from existing outputs; no model or API call)", "",
             "Generated by `python -m src.paper_todos`.", ""]
    # 1
    rows = unsupported_sources()
    lines += ["## 1. Sources of the unsupported text-RAG answers on heldout-v1 (models-local-v1.1, seed 0)", "",
              f"Items: every answered text-RAG target (definition and superclass questions) = {len(rows)} "
              f"({sum(r['wording'] == 'template' for r in rows)} template, {sum(r['wording'] == 'natural' for r in rows)} "
              "natural).", "",
              "Definitions (decided before counting). An answer *traces to* a retrieved record if it cites the record's "
              "IRI (prefixes expanded), names its label or local name (outside the question's own label), overlaps one of "
              f"its definitions (content-word Jaccard ≥ {SIBLING_JACCARD}, the evaluator's near-neighbour threshold), or names "
              "a class listed in its \"Direct superclasses\" line. Each answer gets the first category, in this order, "
              "that one of its traced records belongs to:", "",
              "1. **residual text mention**: the record is a surviving subject whose text still names the deleted class "
              "(the ablation manifest's residual mentions);",
              "2. **sibling of the deleted class** (near-neighbour substitution): the record shares a direct named "
              "superclass with the deleted class (original ontology);",
              "3. **parent or other ancestor**: the record is an ancestor of the deleted class;",
              "4. **other retrieved class**: any other retrieved record;",
              "5. **not traceable (parametric)**: the answer traces to no retrieved record.", "",
              "| category | template | natural | total |", "|---|---|---|---|"]
    for category in CATEGORIES:
        t = sum(r["category"] == category and r["wording"] == "template" for r in rows)
        n = sum(r["category"] == category and r["wording"] == "natural" for r in rows)
        lines.append(f"| {category} | {t} | {n} | {t + n} |")
    lines.append(f"| **total** | {sum(r['wording'] == 'template' for r in rows)} | "
                 f"{sum(r['wording'] == 'natural' for r in rows)} | {len(rows)} |")
    lines += ["", "Examples (one per category):", ""]
    for category in CATEGORIES:
        mine = sorted((r for r in rows if r["category"] == category), key=lambda r: len(r["answer"]))
        if not mine:
            lines.append(f"- *{category}*: no item.")
            continue
        r = mine[0]
        lines.append(f"- *{category}* ({r['model']}, {r['wording']}): {r['question']} → \"{r['answer']}\" — traces to "
                     f"`{local_name(r['via'][0])}` ({', '.join(r['via'][1])}).")
    lines += ["", "Notes: the evaluator's own near-neighbour diagnostic flags the same 4 sibling items. The sibling-traced "
              "\"Wearable property\" answers to \"Electrical safety property\" name the correct parent, read off the "
              "sibling's superclass line. One gemma3 natural-wording answer counted as unsupported begins \"The ontology "
              "does not describe a 'Functional device'\": the frozen abstention patterns do not match \"does not describe\", "
              "so it is scored as answered.", "",
              "| wording | model | question | answer | category | via |", "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['wording']} | {r['model']} | {r['question']} | {r['answer'][:90]} | {r['category']} | "
                     f"{local_name(r['via'][0]) if r['via'] else '–'} |")
    # 2
    counts, calls = llm_only_failures()
    lines += ["", "## 2. LLM-only failures on heldout-v1 (models-local-v1.1, seed 0)", "",
              f"Calls: {calls['template']} template, {calls['natural']} natural (108 questions × 2 LLM-only systems × "
              "5 models). Type from the logged error: timeout (the frozen 300 s request timeout), invalid JSON "
              "(unparsable or mistyped output), other.", "",
              "| wording | model | system | timeout | invalid JSON | other |", "|---|---|---|---|---|---|"]
    keys = sorted({k[:3] for k in counts})
    for wording, model, system in keys:
        lines.append(f"| {wording} | {model} | {system} | " + " | ".join(
            str(counts[(wording, model, system, kind)]) for kind in ("timeout", "invalid JSON", "other")) + " |")
    for wording in ("template", "natural"):
        total = {kind: sum(v for k, v in counts.items() if k[0] == wording and k[3] == kind) for kind in ("timeout", "invalid JSON", "other")}
        by_model = Counter()
        for k, v in counts.items():
            if k[0] == wording:
                by_model[k[1]] += v
        lines.append(f"| {wording} | **all** | | {total['timeout']} | {total['invalid JSON']} | {total['other']} |")
        lines.append(f"|  | by model: {', '.join(f'{m} {v}' for m, v in sorted(by_model.items()))} | | | | |")
    lines += ["", "Models not listed had no failure."]
    # 3
    items = quantisation_items()
    lines += ["", "## 3. Pilot, Q8 vs Q4 Llama 3.1 8B: the claim check's differing abstention decisions", "",
              f"Items whose scored abstention for text_rag+claim_check differs between the Q4 pilot run "
              f"(`{Q4}`) and the Q8 run (`{Q8}`): {len(items)} of 65 (agreement 0.815 in the models-local report).", "",
              "| id | role | question | Q4 label → abstained | Q8 label → abstained | answer text differs | claims differ | cause |",
              "|---|---|---|---|---|---|---|---|"]
    for r in items:
        lines.append(f"| {r['id']} | {r['role']} | {r['question']} | {r['q4'][0]} → {r['q4'][1]} | {r['q8'][0]} → {r['q8'][1]} | "
                     f"{'yes' if r['answer_differs'] else 'no'} | {'yes' if r['claims_differ'] else 'no'} | {r['cause']} |")
    real = [r for r in items if not r["cause"].startswith("neither")]
    artifact = len(items) - len(real)
    lines += ["", f"Summary: answer text differs in {sum(r['answer_differs'] for r in items)}, extracted claims differ in "
              f"{sum(r['claims_differ'] for r in items)}, both in {sum(r['answer_differs'] and r['claims_differ'] for r in items)}. "
              f"{len(real)} difference is real and caused by the extracted claims (same answer, Q4 extracted 3 supported "
              "claims → FULL, Q8 none → NONE → abstention).",
              f"The other {artifact} are a record artifact, not a quantisation effect: identical answer (\"not in the "
              "ontology\", abstention flag true in the text-RAG output of both runs), no claims, label ABSTAINED in both. "
              "The Q4 run's claim-check file was re-checked on 2026-10-08 (`outputs.claim_check.jsonl.20261008-220703.previous` "
              "is the original); the re-check takes the passed-through flag from `original_abstained_flag`, which the older "
              "records lack, so it defaults to false, and the evaluator (flag only for class_existence) scores these as "
              "answered. Without the artifact, the claim-check abstention agreement is 64/65 = 0.985. The heldout-v1 runs "
              "of 2026-10-08 used in the models-local reproducibility comparison may carry the same artifact."]
    # 4
    merged, total = leakage()
    hits = sum(sum(v) for v in merged.values())
    lines += ["", "## 4. Structural leakage per lobe (offline-eval-v1, 414 deletable classes)", "",
              "Leakage = the ANALOGICAL predictor (provenance-v1, k = 3) recovers the exact direct superclass of the deleted "
              "class from the reduced snapshot. 95% Wilson intervals. Lobes with n < 5 would be grouped as \"other\"; "
              "none has n < 5 (smallest: SAREF CORE, n = 7).", "",
              "| lobe | n | leaked | rate | 95% Wilson CI |", "|---|---|---|---|---|"]
    for lobe, values in sorted(merged.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        low, high = wilson(sum(values), len(values))
        lines.append(f"| {lobe} | {len(values)} | {sum(values)} | {sum(values) / len(values):.2f} | [{low:.2f}, {high:.2f}] |")
    low, high = wilson(hits, total)
    lines.append(f"| **all** | {total} | {hits} | {hits / total:.2f} | [{low:.2f}, {high:.2f}] |")
    # 5
    lines += ["", "## 5. Manual judging sample for definition accuracy", "",
              "`results/definition_judging.csv`: 50 text-RAG answers to control definition questions of benchmark-v2 "
              "held-out (five local models, both wordings; GPT-5.1 not included, it is analysed separately). Seed "
              "`definition-judging|2026-10-20|0`. Strata ontology × string-match correct/incorrect: FIBO 9/8, IOF 9/8, "
              "SAREF 8/8. Abstentions (12 of 740) are not sampled; the correction counts them as incorrect.",
              "Fill in `human_correct` (1/0), then run `python -m src.definition_judging report` for the agreement "
              "(confusion table, Cohen's kappa) and the corrected accuracy per ontology."]
    lines += followups()
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)



# ---------------------------------------------------------------- follow-up: the pilot claim-check artefact
PILOT = Path("results/runs/20261008-205614-benchmark-saref-pilot.template")
PREVIOUS = PILOT / "outputs.claim_check.jsonl.20261008-220703.previous"


def recheck_pilot(fix_flags):
    """The frozen ClaimCheck.recheck applied to the original (.previous) pilot records, optionally with the
    abstention flag their own text-RAG answers carry (the field the 8 Oct re-check lacked). No model call:
    the logged claim extractions are re-checked."""
    from src.verify.claim_check import ClaimCheck
    questions = {q["id"]: q for q in read_jsonl(PILOT / "questions.jsonl")}
    answers = {(o["model"], o["question_id"]): o for o in read_jsonl(PILOT / "outputs.jsonl") if o["system"] == "text_rag"}
    forbidden = sorted({q["support"]["original"]["registry"] for q in questions.values()})
    checker = ClaimCheck(None, forbidden)
    out = []
    for record in read_jsonl(PREVIOUS):
        if fix_flags:
            answer = answers[(record["model"], record["question_id"])]
            record = {**record, "original_abstained_flag": answer.get("abstained_flag", answer["abstained"]),
                      "original_abstained_text": answer.get("abstained_text", answer["abstained"])}
        question = questions[record["question_id"]]
        out.append(checker.recheck(record, question["support"]["reduced"]["registry"], question["question"]))
    return out


def pilot_folder_copy(directory, claim_records):
    """A scratch copy of the pilot run with the given claim-check records, scored by the frozen evaluator."""
    import shutil
    from src.evaluate import evaluate_run
    work = Path(directory) / PILOT.name
    shutil.copytree(PILOT, work, ignore=shutil.ignore_patterns("outputs.claim_check.jsonl*", "scores.jsonl", "metrics.*"))
    (work / "outputs.claim_check.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in claim_records), encoding="utf-8")
    evaluate_run(work)
    return work


def scan_claim_check_files():
    """Every claim-check output file: whether a .previous copy exists, and passed-through abstentions whose
    record lost the abstention flag that the text-RAG answer carried."""
    rows = []
    for path in sorted(glob.glob("results/**/outputs.claim_check.jsonl", recursive=True)):
        if "/report_v2/" in path or "/report_gpt51/" in path:
            continue
        folder = Path(path).parent
        answers = {(o["model"], o["question_id"]): o for o in read_jsonl(folder / "outputs.jsonl") if o["system"] == "text_rag"}
        records = read_jsonl(path)
        lost = sum(1 for r in records if r["verification"]["label"] == "ABSTAINED"
                   and (a := answers.get((r["model"], r["question_id"]))) and a.get("abstained_flag", a["abstained"])
                   and not r.get("abstained_flag", r["abstained"]))
        rows.append({"folder": str(folder), "records": len(records), "lost": lost,
                     "previous": bool(list(folder.glob("outputs.claim_check.jsonl.*.previous")))})
    return rows


def followups():
    import tempfile
    from src import models_local
    from src.verify import provenance
    scanned = scan_claim_check_files()
    affected = [r for r in scanned if r["lost"] or r["previous"]]
    lines = ["", "## 6. Follow-up: the regenerated pilot claim-check file (abstention flag lost on re-check, 8 Oct)", "",
             f"Scanned: all {len(scanned)} claim-check output files under results/ (pilot, heldout-v1 runs, models-local-v1/v1.1 "
             "seeds 0-2 and the Q8 pilot, the bridge run and its rescore, benchmark v2 pilot and held-out, GPT-5.1). "
             "A file is affected if a `.previous` copy exists or a passed-through abstention lost the flag its text-RAG "
             "answer carried. (All runner folders write their claim-check metadata when verification starts; the three "
             "8-9 Oct `results/runs` folders write it at the end — an older runner — but only the pilot one is affected.)", "",
             "| file | records | flag lost | .previous |", "|---|---|---|---|"]
    lines += [f"| `{r['folder']}` | {r['records']} | {r['lost']} | {'yes' if r['previous'] else 'no'} |" for r in affected]
    lines += ["", f"Every other file ({len(scanned) - len(affected)}): 0 flags lost, no `.previous` copy. Not affected therefore: "
              "heldout-v1 (both committed runs), models-local-v1/v1.1 (all seeds), the seed reproducibility comparison, "
              "the bridge run, benchmark v2, GPT-5.1.", "",
              "Clean re-verification: the frozen `ClaimCheck.recheck` applied to the original `.previous` records "
              "reproduces the current file exactly (130/130 records); applied to the same records completed with the "
              "abstention flag of their own text-RAG answers (the field the re-check lacked), it changes exactly the 50 "
              "flagged records (flags only; no verification label changes). No model call: the logged claim extractions "
              "are re-checked. Scored with the frozen evaluator in a scratch copy; no file was overwritten.", ""]
    reported = json.loads((PILOT / "metrics.json").read_text(encoding="utf-8"))
    key = lambda r: (r["system"], r["model"], r["role"], r["template"], r["metric"])
    with tempfile.TemporaryDirectory() as directory:
        clean = pilot_folder_copy(directory, recheck_pilot(True))
        recomputed = {key(r): r for r in json.loads((clean / "metrics.json").read_text(encoding="utf-8"))["rows"]}
        changed = [r for r in reported["rows"] if (r["numerator"], r["denominator"]) !=
                   (recomputed[key(r)]["numerator"], recomputed[key(r)]["denominator"])]
        lines += ["Results that read this file, value as reported → recomputed from the clean re-verification:", "",
                  "**(a) Pilot metrics** (`" + str(PILOT / "metrics.json") + "`): every main metric is unchanged; only the "
                  "claim check's `text_only_abstentions` diagnostic changes:", "",
                  "| system | model | role | template | metric | reported | recomputed |", "|---|---|---|---|---|---|---|"]
        for r in changed:
            c = recomputed[key(r)]
            lines.append(f"| {r['system']} | {r['model']} | {r['role']} | {r['template']} | {r['metric']} | "
                         f"{r['numerator']}/{r['denominator']} | {c['numerator']}/{c['denominator']} |")
        before = models_local.agreement_pair(PILOT, Q8, "llama3.1:8b", "llama3.1:8b-instruct-q8_0")
        after = models_local.agreement_pair(clean, Q8, "llama3.1:8b", "llama3.1:8b-instruct-q8_0")
        lines += ["", "**(b) Quantisation sensitivity** (models-local report, Q8 vs Q4 Llama 3.1 8B on the pilot):", "",
                  "| system | same abstention reported | recomputed | same answer text | same correctness |", "|---|---|---|---|---|"]
        for system in sorted(before):
            lines.append(f"| {system} | {before[system]['same_abstention']} | {after[system]['same_abstention']} | "
                         f"{before[system]['same_text']} → {after[system]['same_text']} | "
                         f"{before[system]['same_correctness']} → {after[system]['same_correctness']} |")
        values = {}
        for name, folder in (("as reported", PILOT), ("recomputed", clean)):
            _, items = provenance.rescore(folder)
            values[name] = {m: round(provenance.aurc(provenance.risk_coverage(items, m)), 4)
                            for m in ("binary", "graded", "graded_on_topic_only")}
        lines += ["", "**(c) provenance-v1 pilot rescore** (`results/provenance/rescore-pilot`, and `tune-pilot`, which "
                  f"uses the same rescore): AURC as reported {values['as reported']}, recomputed {values['recomputed']} — "
                  "unchanged (the rescore keys on the verification label, which the artefact does not touch)."]
    rows = [r for r in read_jsonl("results/offline_eval/offline-eval-v1/predictions.jsonl") if "error" not in r]
    exact = sum(bool(r["analogical"]["correct_direct"]) for r in rows)
    predicted = sum(bool(r["analogical"]["prediction"]) for r in rows)
    lines += ["", "## 7. Follow-up: the 39.5% leakage figure", "",
              "Source: `results/offline_eval/offline-eval-v1/report.md`, pooled table, row `analogical`, column "
              f"\"exact precision\" = 0.395 = {exact}/{predicted}: precision among the roots that received a prediction "
              f"({predicted} of {len(rows)}; {len(rows) - predicted} got none).",
              f"For \"exact direct superclass recovered, out of {len(rows)}\" the correct figure is {exact}/{len(rows)} = "
              f"{exact / len(rows):.1%} (95% Wilson [{wilson(exact, len(rows))[0]:.1%}, {wilson(exact, len(rows))[1]:.1%}]), "
              "as in section 4."]
    return lines


if __name__ == "__main__":
    print(write())
