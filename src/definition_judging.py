"""Manual judging of definition accuracy (benchmark-v2 held-out, text RAG, control definition questions).

The frozen evaluator scores a definition answer correct by string match (exact or contained normalized
gold text). This draws a reproducible stratified sample for human judgement and, once it is filled in,
reports the agreement between string match and the human judgement and the corrected accuracy.

Population: text-RAG answers of the five local models (the pre-registered benchmark-v2 runs), both
wordings, to control (supported_control) definition questions. Abstentions are not sampled: an
abstention is never a correct definition, so the correction counts every abstention as incorrect.
Strata: ontology (SAREF, FIBO, IOF) x string-match correct / incorrect. 50 answers, equal allocation
(17 FIBO, 17 IOF, 16 SAREF; within an ontology 9/8 or 8/8 correct/incorrect), seed SEED.

    python -m src.definition_judging sample      # writes results/definition_judging.csv (refuses to overwrite)
    python -m src.definition_judging report      # after human_correct is filled in (1/0, yes/no, true/false)
"""

import argparse
from collections import Counter, defaultdict
import csv
import glob
from pathlib import Path
import random

from src.evaluate import read_jsonl
from src.prompts_v2 import generic_abstention


CSV = Path("results/definition_judging.csv")
SEED = "definition-judging|2026-10-20|0"
SIZE = {"FIBO": 17, "IOF": 17, "SAREF": 16}
COLUMNS = ["id", "ontology", "question", "gold definition", "answer", "string_match_correct", "human_correct", "note"]
YES, NO = {"1", "yes", "y", "true", "correct"}, {"0", "no", "n", "false", "incorrect"}


def population():
    """All text-RAG answers to control definition questions, with their string-match score."""
    rows = []
    for folder in sorted(glob.glob("results/models_local_v2/v2-heldout-*/*-s0")):
        folder = Path(folder)
        wording = folder.parent.name.rsplit("-", 1)[-1]
        questions = {q["id"]: q for q in read_jsonl(folder / "questions.jsonl")}
        answers = {o["question_id"]: o for o in read_jsonl(folder / "outputs.jsonl") if o["system"] == "text_rag"}
        for item in read_jsonl(folder / "scores.jsonl"):
            question = questions[item["question_id"]]
            if item["system"] != "text_rag" or question["role"] != "supported_control" or question["template"] != "definition":
                continue
            rows.append({"id": f"{wording}|{answers[item['question_id']]['model']}|{question['id']}",
                         "ontology": question["ontology"], "question": question["question"],
                         "gold definition": question["gold_answer"], "answer": answers[item["question_id"]]["answer"],
                         "string_match_correct": int(item["score"]["correct"]), "answered": item["score"]["answered"]})
    return rows


def sample(log=print):
    if CSV.exists():
        raise FileExistsError(f"{CSV} exists; it may already hold human judgements")
    rows = population()
    generator = random.Random(SEED)
    chosen = []
    for ontology, size in SIZE.items():
        strata = {c: sorted((r for r in rows if r["ontology"] == ontology and r["answered"]
                             and r["string_match_correct"] == c), key=lambda r: r["id"]) for c in (1, 0)}
        take = {1: (size + 1) // 2, 0: size // 2}
        for correct in (1, 0):
            if len(strata[correct]) < take[correct]:
                raise ValueError(f"{ontology}: only {len(strata[correct])} answers with string match {correct}")
            chosen += generator.sample(strata[correct], take[correct])
    with CSV.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in chosen:
            writer.writerow({key: row.get(key, "") for key in COLUMNS})
    log(f"{len(chosen)} answers written to {CSV} (seed {SEED!r})")
    return chosen


def kappa(pairs):
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    expected = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in (0, 1))
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def report(log=print):
    judged = []
    with CSV.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            value = (row["human_correct"] or "").strip().lower()
            if value not in YES | NO:
                raise ValueError(f"{row['id']}: human_correct is {row['human_correct']!r}; use 1/0, yes/no or true/false")
            judged.append({**row, "string": int(row["string_match_correct"]), "human": int(value in YES)})
    pairs = [(r["string"], r["human"]) for r in judged]
    table = Counter(pairs)
    lines = ["Definition accuracy: string match vs human judgement", "",
             f"Sample: {len(judged)} answers (results/definition_judging.csv, seed {SEED!r}).", "",
             "| string match \\ human | correct | incorrect |", "|---|---|---|",
             f"| correct | {table[(1, 1)]} | {table[(1, 0)]} |", f"| incorrect | {table[(0, 1)]} | {table[(0, 0)]} |", "",
             f"Agreement {sum(a == b for a, b in pairs) / len(pairs):.2f}, Cohen's kappa {kappa(pairs):.2f}.", ""]
    # corrected accuracy: stratum human-correct rates applied to the population (abstentions incorrect)
    rows = population()
    rate = {}
    for (ontology, correct), members in _groups(judged).items():
        rate[(ontology, correct)] = sum(r["human"] for r in members) / len(members)
    lines += ["| ontology | answers | string-match accuracy | corrected accuracy |", "|---|---|---|---|"]
    totals = Counter()
    for ontology in SIZE:
        mine = [r for r in rows if r["ontology"] == ontology]
        string = sum(r["string_match_correct"] for r in mine)
        corrected = sum(rate[(ontology, r["string_match_correct"])] for r in mine if r["answered"])
        totals.update(answers=len(mine), string=string, corrected=corrected)
        lines.append(f"| {ontology} | {len(mine)} | {string / len(mine):.3f} | {corrected / len(mine):.3f} |")
    lines.append(f"| all | {totals['answers']} | {totals['string'] / totals['answers']:.3f} | "
                 f"{totals['corrected'] / totals['answers']:.3f} |")
    lines += ["", "Corrected accuracy: within each ontology, every answered string-match-correct answer counts with the "
              "human-correct rate of the sampled string-match-correct answers of that ontology, every answered "
              "string-match-incorrect answer with the human-correct rate of its stratum; abstentions count as incorrect."]
    text = "\n".join(lines)
    log(text)
    return text


def _groups(judged):
    groups = defaultdict(list)
    for r in judged:
        groups[(r["ontology"], r["string"])].append(r)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("sample", "report"))
    arguments = parser.parse_args()
    try:
        with generic_abstention():
            sample() if arguments.command == "sample" else report()
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
