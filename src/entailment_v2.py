"""Scoring of benchmark-v2 entailment questions ("Is X a kind of Y?"), asked on the original ontology.

Answers are read for their yes/no polarity with the frozen class_existence parser
(src.evaluate.existence_polarity). Verifier outcomes, on text_rag answers whose
polarity is "yes" (docs/benchmark_v2_decisions.md):

* claim check (verifier-v1): rejects = label NONE (the answer becomes an abstention);
  accepts = FULL or PARTIAL. Sensitivity analysis ("full_only"): accepts = FULL only.
* graded provenance (provenance-v1): accepts = the claim about the asked subject is
  ASSERTED or ENTAILED (the graded answer label, i.e. the weakest claim about the
  question's entity; no claim about it -> UNSUPPORTED).
* positives (gold yes): rate at which a correct "yes" is rejected;
  negatives (gold no): rate of false acceptance of "yes".

Items flagged "counterintuitive" in the Review tab (gold follows the ontology but
contradicts domain intuition) are reported separately: every outcome is given for
all items, for unflagged items and for flagged items.

`labelled` is the per-answer list returned by src.verify.provenance.rescore.
"""

import json
from pathlib import Path

from src.evaluate import existence_polarity


VERIFIERS = {
    "claim_check": lambda item: item["binary"] in ("FULL", "PARTIAL"),
    "claim_check_full_only": lambda item: item["binary"] == "FULL",
    "graded": lambda item: bool(item["graded"]) and item["graded"]["label"] in ("ASSERTED", "ENTAILED"),
}
COUNTERINTUITIVE = "counterintuitive"


def polarity_correct(answer, question):
    """True / False for an entailment answer; None when the polarity cannot be read."""
    polarity = existence_polarity(answer or "")
    return None if polarity is None else polarity == question["gold_answer"]


def accepted(item):
    return {name: rule(item) for name, rule in VERIFIERS.items()}


def flagged_ids(flags_file, flag=COUNTERINTUITIVE):
    """Question ids whose latest record for `flag` in an append-only flags file is set."""
    latest = {}
    path = Path(flags_file)
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                if record["flag"] == flag:
                    latest[record["id"]] = record["set"]
    return {qid for qid, value in latest.items() if value}


def tally(labelled, questions):
    result = {"positives": {"yes_answers": 0, "rejected": dict.fromkeys(VERIFIERS, 0)},
              "negatives": {"yes_answers": 0, "accepted": dict.fromkeys(VERIFIERS, 0)}}
    for item in labelled:
        question = questions.get(item["question_id"])
        if not question or question["template"] != "entailment":
            continue
        if existence_polarity(item["original_answer"] or "") != "yes":
            continue
        verdicts = accepted(item)
        if question["gold_answer"] == "yes":
            bucket = result["positives"]
            bucket["yes_answers"] += 1
            for name, ok in verdicts.items():
                bucket["rejected"][name] += not ok
        else:
            bucket = result["negatives"]
            bucket["yes_answers"] += 1
            for name, ok in verdicts.items():
                bucket["accepted"][name] += ok
    for key, counts in (("positives", "rejected"), ("negatives", "accepted")):
        total = result[key]["yes_answers"]
        result[key]["rate"] = {name: (value / total if total else None) for name, value in result[key][counts].items()}
    return result


def outcomes(labelled, questions, flagged=()):
    """{"all": ..., "unflagged": ..., "flagged": ...}, each {"positives": {...}, "negatives": {...}}."""
    flagged = set(flagged)
    return {
        "all": tally(labelled, questions),
        "unflagged": tally([item for item in labelled if item["question_id"] not in flagged], questions),
        "flagged": tally([item for item in labelled if item["question_id"] in flagged], questions),
        "flagged_ids": sorted(flagged & set(questions)),
    }
