"""Pre-registered benchmark-v2 analyses that need more than the frozen evaluator (docs/benchmark_v2_prereg.md).

* h4: entailment, graded provenance vs claim check (paired bootstrap clustered by the subject class X);
* sample review: Cohen's kappa between the two annotators of the 15% sample, and the post-hoc
  exclusion set (sample items rejected by either annotator).

H1-H3 are src.models_local_v2.hypotheses; entailment rates are src.entailment_v2.outcomes.
"""

import csv
from pathlib import Path
import random

from src.entailment_v2 import VERIFIERS, existence_polarity


BOOTSTRAP = 2000
SEED = 0


def yes_items(labelled, questions, flagged=(), subset="all"):
    """text-RAG entailment answers with polarity "yes", with their verifier verdicts."""
    out = []
    for item in labelled:
        question = questions.get(item["question_id"])
        if not question or question["template"] != "entailment":
            continue
        if subset == "unflagged" and item["question_id"] in flagged or subset == "flagged" and item["question_id"] not in flagged:
            continue
        if existence_polarity(item["original_answer"] or "") != "yes":
            continue
        out.append({"cluster": question["split_group"], "positive": question["gold_answer"] == "yes",
                    **{name: rule(item) for name, rule in VERIFIERS.items()}})
    return out


def rate(items, verifier, positive):
    """Positives: rejection rate of correct "yes"; negatives: acceptance rate of wrong "yes"."""
    chosen = [i for i in items if i["positive"] == positive]
    if not chosen:
        return None
    hits = sum((not i[verifier]) if positive else i[verifier] for i in chosen)
    return hits / len(chosen)


def paired_difference(items, first, second, positive, samples=BOOTSTRAP, seed=SEED):
    """rate(first) - rate(second) with a 95% percentile CI, resampling subject classes (clusters)."""
    clusters = {}
    for item in items:
        clusters.setdefault(item["cluster"], []).append(item)
    keys = sorted(clusters)
    point = None
    if rate(items, first, positive) is not None:
        point = rate(items, first, positive) - rate(items, second, positive)
    generator, values = random.Random(seed), []
    for _ in range(samples):
        drawn = [i for _ in keys for i in clusters[keys[generator.randrange(len(keys))]]]
        a, b = rate(drawn, first, positive), rate(drawn, second, positive)
        if a is not None and b is not None:
            values.append(a - b)
    values.sort()
    ci = (values[int(0.025 * (len(values) - 1))], values[int(0.975 * (len(values) - 1))]) if values else (None, None)
    return {"difference": point, "ci_low": ci[0], "ci_high": ci[1], "samples": len(values)}


def h4(labelled, questions, flagged=(), claim_check="claim_check"):
    """H4: graded provenance rejects fewer correct "yes" answers on positives than the claim check
    (difference claim check - graded > 0, 95% CI above 0), without more false acceptance of "yes" on
    negatives (graded rate <= claim-check rate). Reported for all, unflagged and flagged items;
    claim_check="claim_check_full_only" gives the sensitivity analysis."""
    result = {}
    for subset in ("all", "unflagged", "flagged"):
        items = yes_items(labelled, questions, set(flagged), subset)
        positives = paired_difference(items, claim_check, "graded", True)
        negatives = {"claim_check": rate(items, claim_check, False), "graded": rate(items, "graded", False),
                     **paired_difference(items, "graded", claim_check, False)}
        holds = bool(positives["ci_low"] is not None and positives["ci_low"] > 0
                     and negatives["graded"] is not None and negatives["claim_check"] is not None
                     and negatives["graded"] <= negatives["claim_check"])
        result[subset] = {"holds": holds, "yes_answers": len(items),
                          "positives_rejection": {"claim_check": rate(items, claim_check, True),
                                                  "graded": rate(items, "graded", True), **positives},
                          "negatives_false_acceptance": negatives}
    return result


# ---------------------------------------------------------------- sample review
DECISION_COLUMN = "decision (accepted/rejected)"


def read_decisions(path):
    """{question id: "accepted" | "rejected"} from a filled copy of results/benchmark_v2/review-sample.csv."""
    out = {}
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            decision = (row.get(DECISION_COLUMN) or "").strip().lower()
            if decision not in ("accepted", "rejected"):
                raise ValueError(f"{path}: {row['id']} has no accepted/rejected decision ({decision!r})")
            out[row["id"]] = decision
    return out


def cohen_kappa(first, second):
    """Cohen's kappa on the items both annotators decided (two categories)."""
    ids = sorted(set(first) & set(second))
    if not ids:
        return None
    observed = sum(first[i] == second[i] for i in ids) / len(ids)
    expected = sum((sum(first[i] == c for i in ids) / len(ids)) * (sum(second[i] == c for i in ids) / len(ids))
                   for c in ("accepted", "rejected"))
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def sample_review(annotator1_csv, annotator2_csv):
    first, second = read_decisions(annotator1_csv), read_decisions(annotator2_csv)
    if set(first) != set(second):
        raise ValueError("the two annotators decided different item sets")
    return {"items": len(first), "agreement": sum(first[i] == second[i] for i in first) / len(first),
            "kappa": cohen_kappa(first, second),
            "rejected_annotator1": sorted(i for i, d in first.items() if d == "rejected"),
            "rejected_annotator2": sorted(i for i, d in second.items() if d == "rejected"),
            "post_hoc_exclusions": sorted(i for i in first if "rejected" in (first[i], second[i]))}
