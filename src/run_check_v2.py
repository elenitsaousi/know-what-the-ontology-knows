"""Automatic check of finished benchmark-v2 run folders (used between the pilot and the held-out run).

For every model and benchmark of a plan (seed 0), the run folder must be complete and scored:
config.json, questions.jsonl, outputs.jsonl with one answer per system and question, entity-check
and claim-check records for every text-RAG answer, scores.jsonl with one item per system variant
and question, and metrics.json. Per folder and system, failures (an output with an error) and
empty answers (empty text without an abstention) must each be at most MAX_RATE of the answers.

Exit code 0 when everything passes; otherwise a message per problem and exit code 1, so that
`run pilot && check pilot && run held-out` stops before the held-out run.

    python -m src.run_check_v2 --plan docs/benchmark_v2_pilot_plan.json
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from src.evaluate import read_jsonl
from src.models_local import slug


ROOT = Path("results/models_local_v2")
SYSTEMS = ("llm_only_abstain", "llm_only_forced", "text_rag")
SCORED = SYSTEMS + ("text_rag+entity_check", "text_rag+claim_check")
MAX_RATE = 0.05


def check_folder(folder):
    """(problems, summary) for one run folder."""
    problems, summary = [], {}
    for name in ("config.json", "questions.jsonl", "outputs.jsonl", "outputs.entity_check.jsonl",
                 "outputs.claim_check.jsonl", "scores.jsonl", "metrics.json"):
        if not (folder / name).is_file():
            problems.append(f"{folder}: {name} is missing")
    if problems:
        return problems, summary
    try:
        questions = read_jsonl(folder / "questions.jsonl")
        outputs = read_jsonl(folder / "outputs.jsonl")
        entity = read_jsonl(folder / "outputs.entity_check.jsonl")
        claim = read_jsonl(folder / "outputs.claim_check.jsonl")
        scores = read_jsonl(folder / "scores.jsonl")
        json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
    except (ValueError, OSError) as error:
        return [f"{folder}: unreadable output ({error})"], summary
    ids = {q["id"] for q in questions}
    answers = Counter(o["system"] for o in outputs if o["question_id"] in ids)
    for system in SYSTEMS:
        if answers[system] != len(ids):
            problems.append(f"{folder}: {system} has {answers[system]} answers for {len(ids)} questions")
    rag = answers["text_rag"]
    for name, records in (("entity check", entity), ("claim check", claim)):
        if len({r["question_id"] for r in records}) != rag:
            problems.append(f"{folder}: {name} has {len(records)} records for {rag} text-RAG answers")
    scored = Counter(item["system"] for item in scores)
    for system in SCORED:
        if scored[system] != len(ids):
            problems.append(f"{folder}: scoring error, {system} has {scored[system]} scored items for {len(ids)} questions")
    for system in SYSTEMS:
        mine = [o for o in outputs if o["system"] == system]
        failures = sum(1 for o in mine if o.get("error"))
        empty = sum(1 for o in mine if not (o.get("answer") or "").strip() and not o.get("abstained"))
        summary[system] = {"answers": len(mine), "failures": failures, "empty": empty}
        for label, count in (("failures", failures), ("empty answers", empty)):
            if mine and count / len(mine) > MAX_RATE:
                problems.append(f"{folder}: {system} {label} {count}/{len(mine)} exceed {MAX_RATE:.0%}")
    return problems, summary


def check_plan(plan):
    problems, summaries = [], {}
    for name in plan["benchmarks"]:
        for model in plan["models"]:
            folder = ROOT / name / f"{slug(model['tag'])}-s{plan['primary_seed']}"
            found, summary = check_folder(folder)
            problems += found
            summaries[str(folder)] = summary
    return problems, summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plan", type=Path, required=True)
    arguments = parser.parse_args()
    plan = json.loads(arguments.plan.read_text(encoding="utf-8"))
    problems, summaries = check_plan(plan)
    for folder, summary in summaries.items():
        print(folder, json.dumps(summary))
    if problems:
        print(f"\nRUN CHECK FAILED ({arguments.plan}): {len(problems)} problem(s). The next run is NOT started.",
              file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        sys.exit(1)
    print(f"\nRun check passed ({arguments.plan}): every folder complete and scored; failures and empty answers "
          f"at most {MAX_RATE:.0%} per folder and system.")


if __name__ == "__main__":
    main()
