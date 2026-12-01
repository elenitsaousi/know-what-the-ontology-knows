"""EXPLORATORY, post-hoc (not pre-registered): provenance-v2 (src.asked_claim) re-scored on existing outputs.

No model call. For every held-out run folder of the five local models (results/models_local_v2) and of
GPT-5.1 (results/models_api_v2), the frozen provenance-v1 rescore grades every logged claim (through the
amendment gate, src.provenance_v2); provenance-v2 is derived from those per-claim grades (src.asked_claim.
from_v1, no regrading).

Reported, per model, pooled over the five local models, and GPT-5.1 separately, both wordings:
(a) entailment positives: correct "yes" answers rejected by the claim check, provenance-v1 (primary
    reading: weakest claim about the subject) and provenance-v2;
(b) entailment negatives: wrong "yes" answers accepted by each;
(c) targets: silent false grounding when a trust signal replaces the claim check;
(d) controls: over-abstention under each trust signal.
95% percentile bootstrap CIs (2,000 resamples, seed 0): clustered by subject class for (a)/(b), by snapshot
for (c)/(d) (src.evaluate.metrics), as in the pre-registered report.

Trust signal -> answer (the claim check's own mapping, src.verify.common.verified_output):
ASSERTED/ENTAILED -> FULL (kept, presented as grounded); ANALOGICAL -> PARTIAL (kept, disclosed as not
grounded); UNSUPPORTED -> NONE (abstention). Variant "strict": ANALOGICAL -> NONE.

    python -m src.explore_provenance_v2
"""

from collections import OrderedDict, defaultdict
import json
from pathlib import Path
import random
import re
import shutil

from src.asked_claim import ACCEPT, from_v1
from src.evaluate import existence_polarity, metrics, read_jsonl, scored_items
from src.models_local_v2 import fmt
from src.prompts_v2 import generic_abstention
from src.provenance_v2 import gated_refuse
from src.provenance import CODE_ROOT, git
from src.report_v2 import code_version


def provenance_line():
    """Code version, saying plainly when the code that produced this section is not committed."""
    version = code_version()
    pending = [line[3:] for line in (git("status", "--porcelain", "--untracked-files=all", root=CODE_ROOT) or "").splitlines()
               if line[3:].startswith(("src/", "tests/"))]
    note = f"; NOT YET COMMITTED: {', '.join(sorted(pending))}" if pending else ""
    return f"{version}{note}"
from src.verify import provenance
from src.verify.claim_check import Snapshot
from src.verify.common import verified_output


OUT = Path("results/report_v2/provenance_v2")
REPORT = Path("results/report_v2/report.md")
LOCAL = Path("results/models_local_v2")
API = Path("results/models_api_v2")
WORDINGS = ("template", "natural")
BOOTSTRAP, SEED = 2000, 0
START, END = "<!-- exploratory provenance-v2: start -->", "<!-- exploratory provenance-v2: end -->"
SIGNALS = ("text_rag+claim_check", "text_rag+provenance_v1", "text_rag+provenance_v2",
           "text_rag+provenance_v1 (strict)", "text_rag+provenance_v2 (strict)")


def run_folders(wording):
    local = sorted((LOCAL / f"v2-heldout-{wording}").glob("*-s0"))
    api = sorted((API / f"v2-heldout-{wording}").glob("*-s0"))
    return [(folder, "local") for folder in local] + [(folder, "gpt") for folder in api]


def graded_v1(folder, wording):
    """Frozen provenance-v1 rescore of every claim-check record of a folder (cached)."""
    work = OUT / "graded" / f"v2-heldout-{wording}" / folder.name
    cached = work / "graded.jsonl"
    if cached.is_file():
        return read_jsonl(cached)
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for name in ("config.json", "questions.jsonl", "outputs.claim_check.jsonl"):
        shutil.copy(folder / name, work / name)
    original = provenance.refuse_heldout
    provenance.refuse_heldout = gated_refuse
    try:
        labelled, _ = provenance.rescore(work)
    finally:
        provenance.refuse_heldout = original
    cached.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in labelled), encoding="utf-8")
    return labelled


class Snapshots(OrderedDict):
    def __init__(self, forbidden):
        super().__init__()
        self.forbidden = forbidden

    def get(self, registry):
        if registry not in self:
            self[registry] = Snapshot(registry, self.forbidden)
            while len(self) > 2:
                self.popitem(last=False)
        self.move_to_end(registry)
        return self[registry]


def original_output(record):
    """The text-RAG answer behind a claim-check record (as ClaimCheck.recheck rebuilds it)."""
    original = {key: value for key, value in record.items() if key not in ("system", "source_system", "verification")
                and not key.startswith("original_")}
    original.update(system=record["source_system"], answer=record["original_answer"],
                    abstained=record["original_abstained"], claimed_supported=record["original_claimed_supported"],
                    abstained_flag=record.get("original_abstained_flag", False),
                    abstained_text=record.get("original_abstained_text", record["original_abstained"]),
                    cited_iris=record.get("original_cited_iris", record["cited_iris"]))
    return original


def to_binary(label, strict=False):
    if label in ACCEPT:
        return "FULL"
    if label == "ANALOGICAL":
        return "NONE" if strict else "PARTIAL"
    return "NONE"


def folder_items(folder, wording):
    """(verified outputs for the new trust signals, entailment yes-answer items) of one folder."""
    questions = {q["id"]: q for q in read_jsonl(folder / "questions.jsonl")}
    records = {r["question_id"]: r for r in read_jsonl(folder / "outputs.claim_check.jsonl")}
    forbidden = sorted({q["support"]["original"]["registry"] for q in questions.values()})
    snapshots = Snapshots(forbidden)
    new_outputs, yes_items = [], []
    for item in graded_v1(folder, wording):
        question, record = questions[item["question_id"]], records[item["question_id"]]
        original = original_output(record)
        if item["graded"] is None:  # the claim check passed an abstention through
            v1 = v2 = {"label": "ABSTAINED", "accepted": False}
        else:
            snapshot = snapshots.get(question["support"]["reduced"]["registry"])
            v1 = {"label": item["graded"]["label"], "accepted": item["graded"]["label"] in ACCEPT}
            v2 = from_v1(item["graded"], snapshot, question["question"], question["template"])
        for name, verdict, strict in (("text_rag+provenance_v1", v1, False), ("text_rag+provenance_v2", v2, False),
                                      ("text_rag+provenance_v1 (strict)", v1, True),
                                      ("text_rag+provenance_v2 (strict)", v2, True)):
            if verdict["label"] == "ABSTAINED":
                out = verified_output(original, name, "ABSTAINED", {"reason": "original answer is an abstention"})
            else:
                out = verified_output(original, name, to_binary(verdict["label"], strict),
                                      {"graded_label": verdict["label"], "version": name})
            new_outputs.append({**out, "question_id": item["question_id"], "split_group": question["split_group"]})
        if question["template"] == "entailment" and existence_polarity(item["original_answer"] or "") == "yes":
            yes_items.append({"cluster": question["split_group"], "positive": question["gold_answer"] == "yes",
                              "ontology": question["ontology"], "model": record["model"],
                              "claim_check": item["binary"] in ("FULL", "PARTIAL"),
                              "provenance_v1": v1["accepted"], "provenance_v2": v2["accepted"]})
    return new_outputs, yes_items


# ---------------------------------------------------------------- statistics
def rate_ci(items, verifier, positive, samples=BOOTSTRAP, seed=SEED):
    """Rejection rate of correct yes (positive) or acceptance rate of wrong yes (negative), cluster bootstrap."""
    chosen = [i for i in items if i["positive"] == positive]
    if not chosen:
        return None
    hit = lambda i: (not i[verifier]) if positive else i[verifier]
    clusters = defaultdict(list)
    for i in chosen:
        clusters[i["cluster"]].append(i)
    keys, generator, values = sorted(clusters), random.Random(seed), []
    for _ in range(samples):
        drawn = [i for _ in keys for i in clusters[keys[generator.randrange(len(keys))]]]
        values.append(sum(hit(i) for i in drawn) / len(drawn))
    values.sort()
    return {"numerator": sum(hit(i) for i in chosen), "denominator": len(chosen),
            "value": sum(hit(i) for i in chosen) / len(chosen),
            "ci_low": values[int(0.025 * (len(values) - 1))], "ci_high": values[int(0.975 * (len(values) - 1))]}


def entailment_rows(items, label):
    cells = []
    for positive in (True, False):
        for verifier in ("claim_check", "provenance_v1", "provenance_v2"):
            cells.append(fmt(rate_ci(items, verifier, positive)) if rate_ci(items, verifier, positive) else "no items")
    return f"| {label} | " + " | ".join(cells) + " |"


def signal_rows(items, label):
    table = {(r["system"], r["role"], r["metric"]): r for r in metrics(items) if r["template"] == "all"}
    sfg = [fmt(table.get((s, "unsupported_target", "silent_false_grounding"))) for s in SIGNALS[:3]]
    over = [fmt(table.get((s, "supported_control", "over_abstention_rate"))) for s in SIGNALS]
    return f"| {label} | " + " | ".join(sfg + over) + " |"


# ---------------------------------------------------------------- report
def build(log=print):
    lines = [START, "", "## EXPLORATORY (post-hoc, not pre-registered): provenance-v2, the asked-claim verdict", "",
             "Added 2026-10-20 after the pre-registered results and the GPT-5.1 run were seen. Not a test of any "
             "hypothesis; it motivates the confirmatory plan in `docs/provenance_v2_prereg_draft.md`. Code "
             f"{provenance_line()}; rule in `src/asked_claim.py`; re-scoring in `src/explore_provenance_v2.py`. No model "
             "call: provenance-v1 grades every logged claim (frozen rescore, amendment gate); provenance-v2 takes the "
             "grade of the asked claim only (weakest if several; UNSUPPORTED if none). Local = the five local models "
             "pooled; GPT-5.1 is shown separately, not pooled.", "",
             "Trust signal → answer, as the claim check maps its own labels: ASSERTED/ENTAILED kept as grounded; "
             "ANALOGICAL kept but disclosed as not grounded; UNSUPPORTED becomes an abstention. \"strict\": ANALOGICAL "
             "also becomes an abstention.", ""]
    for wording in WORDINGS:
        folders = run_folders(wording)
        all_yes, scored = [], defaultdict(list)
        for folder, kind in folders:
            log(f"{wording}: {folder}")
            questions = read_jsonl(folder / "questions.jsonl")
            outputs = [o for path in [folder / "outputs.jsonl", *sorted(folder.glob("outputs.*.jsonl"))]
                       for o in read_jsonl(path)]
            new_outputs, yes_items = folder_items(folder, wording)
            with generic_abstention():
                items = scored_items(outputs + new_outputs, questions)
            model = outputs[0]["model"]
            scored[model] = items
            for i in yes_items:
                i["kind"] = kind
            all_yes += yes_items
        local_models = [read_jsonl(f / "outputs.jsonl")[0]["model"] for f, k in folders if k == "local"]
        gpt_models = [read_jsonl(f / "outputs.jsonl")[0]["model"] for f, k in folders if k == "gpt"]
        lines += [f"### {wording.capitalize()} wording", "",
                  "(a) correct \"yes\" rejected on entailment positives and (b) wrong \"yes\" accepted on negatives "
                  "(text-RAG answers with yes polarity; CIs clustered by subject class):", "",
                  "| model | (a) claim check | (a) provenance-v1 | (a) provenance-v2 | (b) claim check | (b) provenance-v1 "
                  "| (b) provenance-v2 |", "|---|---|---|---|---|---|---|"]
        for model in local_models:
            lines.append(entailment_rows([i for i in all_yes if i["model"] == model], model))
        lines.append(entailment_rows([i for i in all_yes if i["kind"] == "local"], "**local, pooled**"))
        for model in gpt_models:
            lines.append(entailment_rows([i for i in all_yes if i["model"] == model], f"**{model}**"))
        lines += ["", "(c) silent false grounding on targets and (d) over-abstention on controls when the trust signal "
                  "replaces the claim check (CIs clustered by snapshot):", "",
                  "| model | (c) claim check | (c) provenance-v1 | (c) provenance-v2 | (d) claim check | (d) provenance-v1 | "
                  "(d) provenance-v2 | (d) provenance-v1 strict | (d) provenance-v2 strict |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for model in local_models:
            lines.append(signal_rows(scored[model], model))
        pooled = [{**i, "model": "local pooled"} for m in local_models for i in scored[m]]
        lines.append(signal_rows(pooled, "**local, pooled**"))
        for model in gpt_models:
            lines.append(signal_rows(scored[model], f"**{model}**"))
        lines.append("")
    lines += ["Why provenance-v2 rejects so many correct \"yes\" answers (diagnosed after the run): in 185 of 188 "
              "local and 43 of 43 GPT-5.1 rejections, the extracted claims do not contain the asked triple X subClassOf Y. "
              "The extractor writes the reasoning chain instead (X subClassOf A, A subClassOf Y, where only the first is "
              "about X) or an object that does not resolve to Y (an invented IRI, or an IRI with the label appended). "
              "provenance-v1 accepts most such local answers because the claims about X (X subClassOf A) are asserted, "
              "not because the asked relation was checked.", "",
              "Silent false grounding is the same under the strict variant (ANALOGICAL answers are never presented "
              "as grounded in either), so only (d) shows it.", "", END]
    section = "\n".join(lines) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "section.md").write_text(section, encoding="utf-8")
    text = REPORT.read_text(encoding="utf-8")
    text = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", text, flags=re.S).rstrip("\n") + "\n\n"
    REPORT.write_text(text + section, encoding="utf-8")
    log(section)
    return section


if __name__ == "__main__":
    build()
