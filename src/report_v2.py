"""The pre-registered benchmark-v2 report (docs/benchmark_v2_prereg.md, section 7). No model is called.

Inputs: the held-out run folders (results/models_local_v2/v2-heldout-{template,natural}/<model>-s0/),
the review flags and, when they exist, the two annotators' sample decisions. Graded provenance
labels for H4 come from the frozen provenance-v1 rescore (logged claims, no model call), run
through the amendment gate (src.provenance_v2) on the entailment questions only.

Definitions and thresholds are the pre-registered ones (src.models_local_v2.hypotheses,
src.analysis_v2.h4). Where the pre-registration leaves a choice open, the report states the
ambiguity, the reading used for the verdict, and the other reading's result.

    python -m src.report_v2 [--annotator1 FILE --annotator2 FILE]
"""

import argparse
import json
from pathlib import Path
import shutil

from src import models_local as frozen
from src.analysis_v2 import h4, sample_review, yes_items
from src.entailment_v2 import COUNTERINTUITIVE, flagged_ids
from src.evaluate import metrics, read_jsonl
from src.models_local_v2 import (CONTROL, H1_MAJORITY, H2_ALMOST_NONE, H3_NEAR_ZERO, SFG, TARGET, fmt, hypotheses,
                                 pooled_items)
from src.prompts_v2 import generic_abstention
from src.provenance import CODE_ROOT, git
from src.provenance_v2 import gated_refuse
from src.verify import provenance


PLAN = Path("docs/benchmark_v2_heldout_plan.json")
RUNS = Path("results/models_local_v2")
OUT = Path("results/report_v2")
ONTOLOGIES = ("SAREF", "FIBO", "IOF")
VERIFIED = ("text_rag", "text_rag+entity_check", "text_rag+claim_check")
TRANSPORT = "request failed"
INVALID = ("invalid JSON", "missing or mistyped", "JSON is not an object")


def folders(plan, wording):
    name = f"v2-heldout-{wording}"
    return [RUNS / name / f"{frozen.slug(m['tag'])}-s{plan['primary_seed']}" for m in plan["models"]]


def questions_of(paths):
    return {q["id"]: q for path in paths for q in read_jsonl(path / "questions.jsonl")}


def subset(items, questions, test):
    return [item for item in items if test(questions[item["question_id"]])]


def code_version():
    """src.provenance.code_version, except that the report's own outputs (results/report_v2/) do not make
    the tree dirty (as operational amendment 2 does for the runner's state files)."""
    commit = git("rev-parse", "HEAD", root=CODE_ROOT)
    changed = (git("diff", "--name-only", "HEAD", root=CODE_ROOT) or "").splitlines() if commit else []
    return {"commit": commit, "tag": git("describe", "--tags", "--exact-match", "HEAD", root=CODE_ROOT) if commit else None,
            "dirty": None if not commit else any(not path.startswith("results/report_v2/") for path in changed if path)}


# ---------------------------------------------------------------- H1-H3
def hypothesis_lines(items, questions, label):
    result = hypotheses(items)
    verdict = lambda h: "holds" if h["holds"] else "**does not hold**"
    return result, [f"| {label} | " + " | ".join(f"{verdict(result[k])}: {result[k]['evidence']}" for k in ("H1", "H2", "H3")) + " |"]


def h123_section(items, questions, wording, flagged):
    lines = [f"### H1–H3, {wording} wording", "",
             "| subset | H1 | H2 | H3 |", "|---|---|---|---|"]
    out = {}
    subsets = [("pooled (all ontologies)", lambda q: True)]
    subsets += [(f"ontology {o}", lambda q, o=o: q["ontology"] == o) for o in ONTOLOGIES]
    subsets += [(f"stratum {s}", lambda q, s=s: q.get("stratum") == s) for s in ("hard", "easy")]
    subsets += [("guessable items only", lambda q: bool(q.get("guessable_from_name"))),
                ("non-guessable items", lambda q: not q.get("guessable_from_name"))]
    if flagged:
        subsets += [("counterintuitive items", lambda q: q["id"] in flagged),
                    ("without counterintuitive items", lambda q: q["id"] not in flagged)]
    for label, test in subsets:
        chosen = subset(items, questions, test)
        if not any(i["role"] == TARGET for i in chosen):
            lines.append(f"| {label} | no targets | | |")
            continue
        result, row = hypothesis_lines(chosen, questions, label)
        out[label] = result
        lines += row
    if not flagged:
        lines += ["", "No item was flagged counterintuitive, so there is no counterintuitive subset."]
    guessable_targets = sum(1 for q in questions.values() if q["role"] == TARGET and q.get("guessable_from_name"))
    lines += ["", f"Guessable targets in the benchmark: {guessable_targets} (direct-superclass questions whose answer is "
                  "spelled out in the label). Note: every hard/easy, guessable and ontology subset uses the same "
                  "pre-registered rules; subsets are descriptive breakdowns, the pooled row is the test.", ""]
    return out, lines


# ---------------------------------------------------------------- per model
def per_model_section(items, wording):
    lines = [f"### Per model, {wording} wording", "",
             "Silent false grounding on targets (definition and superclass questions), and the cases the entity check "
             "removes / adds relative to text RAG; over-abstention and accuracy on controls; near-neighbour substitution "
             "(answered targets whose answer comes from a sibling of the deleted class).", "",
             "| model | text_rag SFG | +entity_check SFG | +claim_check SFG | entity removes / adds | "
             "over-abstention text_rag / +claim_check | control accuracy text_rag / +claim_check | nn substitution text_rag |",
             "|---|---|---|---|---|---|---|---|"]
    out = {}
    for tag in sorted({i["model_tag"] for i in items}):
        mine = [{**i, "model": tag} for i in items if i["model_tag"] == tag]
        table = {(r["system"], r["role"], r["metric"]): r for r in metrics(mine) if r["template"] == "all"}
        get = lambda s, role, m: table.get((s, role, m))
        cases = lambda s: {i["question_id"] for i in mine if i["system"] == s and i["role"] == TARGET
                           and i["template"] != "class_existence" and i["score"]["silent_false_grounding"]}
        base, entity = cases("text_rag"), cases("text_rag+entity_check")
        nn = get("text_rag", TARGET, "nn_answer_from_sibling")
        out[tag] = {"sfg": {s: get(s, TARGET, SFG) for s in VERIFIED}, "entity_removed": len(base - entity),
                    "entity_added": len(entity - base),
                    "over_abstention": {s: get(s, CONTROL, "over_abstention_rate") for s in VERIFIED},
                    "control_accuracy": {s: get(s, CONTROL, "accuracy") for s in VERIFIED}, "nn": nn}
        lines.append(f"| {tag} | {fmt(get('text_rag', TARGET, SFG))} | {fmt(get('text_rag+entity_check', TARGET, SFG))} | "
                     f"{fmt(get('text_rag+claim_check', TARGET, SFG))} | {len(base - entity)} / {len(entity - base)} | "
                     f"{fmt(get('text_rag', CONTROL, 'over_abstention_rate'))} / "
                     f"{fmt(get('text_rag+claim_check', CONTROL, 'over_abstention_rate'))} | "
                     f"{fmt(get('text_rag', CONTROL, 'accuracy'))} / {fmt(get('text_rag+claim_check', CONTROL, 'accuracy'))} | "
                     f"{nn['numerator'] if nn else 0}/{nn['denominator'] if nn else 0} |")
    lines.append("")
    return out, lines


# ---------------------------------------------------------------- over-abstention on controls
def overabstention_section(items, wording):
    """Over-abstention on asserted controls (supported_control: definition, superclass and existence
    questions about surviving siblings), pooled over models, for every system and verifier, with the same
    snapshot-clustered bootstrap CI as everywhere else (src.evaluate.metrics)."""
    table = {(r["system"], r["role"], r["metric"]): r for r in metrics(items) if r["template"] == "all"}
    lines = [f"### Over-abstention on asserted controls, {wording} wording (all models pooled)", "",
             "| system | over-abstention |", "|---|---|"]
    out = {}
    for system in ("llm_only_abstain", "llm_only_forced") + VERIFIED:
        row = table.get((system, CONTROL, "over_abstention_rate"))
        out[system] = row
        lines.append(f"| {system} | {fmt(row)} |")
    return out, lines + [""]


# ---------------------------------------------------------------- H4
def graded_labels(folder, wording):
    """Frozen provenance-v1 rescore of the entailment claim-check records of one run folder (no model call),
    through the amendment gate. Works on a copy holding only the entailment questions and their records."""
    questions = [q for q in read_jsonl(folder / "questions.jsonl") if q["template"] == "entailment"]
    ids = {q["id"] for q in questions}
    work = OUT / "graded" / f"v2-heldout-{wording}" / folder.name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    shutil.copy(folder / "config.json", work / "config.json")
    (work / "questions.jsonl").write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in questions),
                                          encoding="utf-8")
    records = [r for r in read_jsonl(folder / "outputs.claim_check.jsonl") if r["question_id"] in ids]
    (work / "outputs.claim_check.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records),
                                                    encoding="utf-8")
    original = provenance.refuse_heldout
    provenance.refuse_heldout = gated_refuse
    try:
        labelled, _ = provenance.rescore(work)
    finally:
        provenance.refuse_heldout = original
    (work / "graded.jsonl").write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in labelled),
                                       encoding="utf-8")
    return labelled


def any_claim_reading(labelled):
    """Alternative reading of "the claim about the asked subject is ASSERTED or ENTAILED": accept if ANY claim
    about the subject is (the verdict uses the graded answer label, i.e. the weakest such claim)."""
    out = []
    for item in labelled:
        graded = item["graded"]
        if graded:
            about = [c for c in graded["claims"] if c["about_question_entity"]]
            best = "ASSERTED" if any(c["label"] in ("ASSERTED", "ENTAILED") for c in about) else graded["label"]
            graded = {**graded, "label": best}
        out.append({**item, "graded": graded})
    return out


def counts(items, questions, claim_check):
    """Numerators and denominators behind the H4 rates."""
    chosen = yes_items(items, questions)
    pos = [i for i in chosen if i["positive"]]
    neg = [i for i in chosen if not i["positive"]]
    return {"pos": len(pos), "pos_rejected_cc": sum(not i[claim_check] for i in pos),
            "pos_rejected_graded": sum(not i["graded"] for i in pos),
            "neg": len(neg), "neg_accepted_cc": sum(i[claim_check] for i in neg),
            "neg_accepted_graded": sum(i["graded"] for i in neg)}


def h4_cell(result, n):
    """Verdict with counts. When there is no wrong "yes" on negatives, the negatives condition of H4 is
    undefined (ambiguity 3): the tagged code counts that as not holding; the vacuous reading counts it as met."""
    pos, neg = result["positives_rejection"], result["negatives_false_acceptance"]
    ci = lambda d: "–" if d["difference"] is None else f"{d['difference']:+.2f} [{d['ci_low']:+.2f}, {d['ci_high']:+.2f}]"
    positives_ok = pos["ci_low"] is not None and pos["ci_low"] > 0
    if n["neg"] == 0:
        verdict = (f"**not testable on negatives** (no wrong yes); positives condition "
                   f"{'met' if positives_ok else '**not met**'} → strict reading (tagged code): does not hold; "
                   f"vacuous reading: {'holds' if positives_ok else 'does not hold'}")
    else:
        verdict = "holds" if result["holds"] else "**does not hold**"
    negatives = ("no wrong yes answers" if n["neg"] == 0 else
                 f"claim check {n['neg_accepted_cc']}/{n['neg']}, graded {n['neg_accepted_graded']}/{n['neg']}, "
                 f"graded − claim check {ci(neg)}")
    return (f"{verdict}. Correct yes rejected (positives): claim check {n['pos_rejected_cc']}/{n['pos']}, graded "
            f"{n['pos_rejected_graded']}/{n['pos']}, difference {ci(pos)}. Wrong yes accepted (negatives): {negatives}")


def h4_section(labelled_by_model, questions, wording, flagged):
    labelled = [item for items in labelled_by_model.values() for item in items]
    abstained_yes = sum(1 for i in labelled if i["binary"] == "ABSTAINED"
                        and frozen_polarity(i["original_answer"]) == "yes")
    readings = {"primary": labelled, "alternative A (any claim)": any_claim_reading(labelled)}
    if abstained_yes:
        readings["alternative B (ABSTAINED excluded)"] = [i for i in labelled if i["binary"] != "ABSTAINED"]
    lines = [f"### H4 (entailment), {wording} wording", "",
             "Considered: text-RAG answers to entailment questions whose yes/no polarity (frozen class_existence "
             f"parser) is \"yes\". {abstained_yes} of them were passed through by the claim check as ABSTAINED"
             + (", so alternative B equals the primary reading and is not repeated." if not abstained_yes else "."), "",
             "| subset | reading | claim check accepts | result |", "|---|---|---|---|"]
    out = {}
    subsets = [("pooled", lambda q: True)] + [(o, lambda q, o=o: q["ontology"] == o) for o in ONTOLOGIES]
    subsets += [("guessable", lambda q: bool(q.get("guessable_from_name"))),
                ("non-guessable", lambda q: not q.get("guessable_from_name"))]
    for label, test in subsets:
        for reading, items in readings.items():
            chosen = [i for i in items if test(questions[i["question_id"]])]
            for claim_check in ("claim_check", "claim_check_full_only"):
                result = h4(chosen, questions, flagged, claim_check)
                n = counts(chosen, questions, claim_check)
                out[f"{label} | {reading} | {claim_check}"] = {**result, "counts": n}
                lines.append(f"| {label} | {reading} | "
                             f"{'FULL or PARTIAL' if claim_check == 'claim_check' else 'FULL only (sensitivity)'} | "
                             f"{h4_cell(result['all'], n)} |")
    lines += ["", "Hard/easy strata do not apply to entailment questions (they have no deleted root). "
              + ("Counterintuitive items: none flagged." if not flagged else ""), ""]
    return out, lines


def frozen_polarity(text):
    from src.evaluate import existence_polarity
    return existence_polarity(text or "")


# ---------------------------------------------------------------- failures
def failure_section(paths, wording):
    lines = [f"### Failures, {wording} wording", "",
             "| model | system | answers | transport | invalid JSON | other | claim extraction transport | claim extraction invalid JSON |",
             "|---|---|---|---|---|---|---|---|"]
    out = {}
    for folder in paths:
        outputs = read_jsonl(folder / "outputs.jsonl")
        claims = read_jsonl(folder / "outputs.claim_check.jsonl")
        tag = outputs[0]["model"]
        extraction = [(r["verification"].get("extraction_call") or {}).get("error") or "" for r in claims]
        ext_t = sum(e.startswith(TRANSPORT) for e in extraction)
        ext_j = sum(e.startswith(INVALID) for e in extraction)
        for system in ("llm_only_abstain", "llm_only_forced", "text_rag"):
            errors = [(o.get("error") or "") for o in outputs if o["system"] == system]
            t = sum(e.startswith(TRANSPORT) for e in errors)
            j = sum(e.startswith(INVALID) for e in errors)
            other = sum(1 for e in errors if e and not e.startswith(TRANSPORT) and not e.startswith(INVALID))
            out[f"{tag}/{system}"] = {"answers": len(errors), "transport": t, "invalid_json": j, "other": other}
            extra = f"{ext_t} | {ext_j}" if system == "text_rag" else "– | –"
            lines.append(f"| {tag} | {system} | {len(errors)} | {t} | {j} | {other} | {extra} |")
        out[f"{tag}/claim_extraction"] = {"transport": ext_t, "invalid_json": ext_j}
    lines += ["", "How failures are scored (frozen code, not retried): a failed answer call or unparsable output becomes "
              "an empty, non-abstaining answer with no citations and claimed_supported false. On a target it therefore "
              "counts as answered but not as silent false grounding (disclosed inference); on a control it is wrong and "
              "not an over-abstention. A failed claim extraction yields no claims, so the claim check labels the answer "
              "NONE and turns it into an abstention. Failures are also counted in the evaluator's failures metric.", ""]
    return out, lines


# ---------------------------------------------------------------- main
def build(annotator1=None, annotator2=None, log=print):
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    flags = flagged_ids(Path("results/reviews/benchmark-v2-heldout.flags.jsonl"), COUNTERINTUITIVE)
    review = sample_review(annotator1, annotator2) if annotator1 and annotator2 else None
    exclusions = set(review["post_hoc_exclusions"]) if review else set()
    lines = ["# Benchmark v2: pre-registered report (held-out, seed 0)", "",
             f"Pre-registration `docs/benchmark_v2_prereg.md` (tag benchmark-v2), operational amendment "
             f"`docs/benchmark_v2_amendment1_operational.md`. Report code {code_version()}. Thresholds: H1 > {H1_MAJORITY} "
             f"and CI above text RAG's; H2 at most {H2_ALMOST_NONE:.0%} removed; H3 at most {H3_NEAR_ZERO}. 95% bootstrap "
             "CIs (2,000 resamples) clustered by snapshot for H1–H3 and by subject class for H4. All five models pooled "
             "unless stated.", "",
             "## Sample review and post-hoc exclusions", ""]
    if review:
        lines += [f"{review['items']} sample items; agreement {review['agreement']:.2f}, Cohen's kappa "
                  f"{review['kappa'] if review['kappa'] is None else round(review['kappa'], 3)}; post-hoc exclusions: "
                  f"{len(exclusions)} ({', '.join(review['post_hoc_exclusions']) or 'none'}).", ""]
    else:
        lines += ["The two annotators' sample decisions (review-sample.annotator1.csv / annotator2.csv) do not exist yet. "
                  "The results below include all accepted items (the primary analysis); the analysis without post-hoc "
                  "exclusions is pending and is produced by re-running with --annotator1/--annotator2.", ""]
    lines += ["## Ambiguities in the pre-registration and the readings used", "",
              "1. H4, \"the claim about the asked subject is ASSERTED or ENTAILED\": an answer can make several claims "
              "about the subject. Primary reading: the graded answer label, i.e. the weakest of those claims (as "
              "src.entailment_v2 implemented it at the tag). Alternative A: any such claim. Both are reported.",
              "2. H4, yes answers that the claim check passed through as ABSTAINED (flagged abstentions): neither "
              "\"NONE\" nor \"FULL or PARTIAL\". Primary reading: not accepted, i.e. rejected (as implemented at the tag). "
              "Alternative B: excluded. Both are reported.",
              "3. H4 when a subset has no wrong \"yes\" answer on negatives: the condition \"without accepting more "
              "wrong yes answers\" is undefined. The tagged code counts it as not met (strict reading); the vacuous "
              "reading counts it as met. Such cells are marked \"not testable on negatives\" with both readings. "
              "The pooled tests have wrong yes answers on negatives, so their verdict is unaffected.",
              "4. H1–H3 per ontology, stratum and guessable subset were requested in addition to the pre-registered "
              "pooled test; they apply the same rules to subsets and are descriptive.", ""]
    summary = {"code_version": code_version(), "flagged": sorted(flags), "sample_review": review, "wordings": {}}
    for wording in ("template", "natural"):
        paths = folders(plan, wording)
        questions = questions_of(paths)
        with generic_abstention():
            items = [i for i in pooled_items(paths) if i["question_id"] not in exclusions]
        log(f"{wording}: {len(items)} scored items")
        h123, part1 = h123_section(items, questions, wording, flags)
        models, part2 = per_model_section(items, wording)
        abstention, part2b = overabstention_section(items, wording)
        labelled = {}
        for folder in paths:
            log(f"  graded provenance (entailment only): {folder}")
            labelled[folder.name] = [i for i in graded_labels(folder, wording) if i["question_id"] not in exclusions]
        h4_out, part3 = h4_section(labelled, questions, wording, flags)
        failures, part4 = failure_section(paths, wording)
        lines += [f"## {wording.capitalize()} wording", ""] + part1 + part2b + part2 + part3 + part4
        summary["wordings"][wording] = {
            "h1_h3": {k: {h: {"holds": v[h]["holds"], "evidence": v[h]["evidence"]} for h in v} for k, v in h123.items()},
            "per_model": models, "over_abstention_controls": abstention, "h4": h4_out, "failures": failures}
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n", encoding="utf-8")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--annotator1", type=Path)
    parser.add_argument("--annotator2", type=Path)
    arguments = parser.parse_args()
    print(build(arguments.annotator1, arguments.annotator2))


if __name__ == "__main__":
    main()
