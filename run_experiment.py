"""Run every system x model on the reviewed benchmark and score the run.

Only questions accepted in review are used: reviews come from
results/reviews/<benchmark>.reviews.jsonl (latest entry per question id, as
written by the UI) or from review_status in an exported, merged file.
Models run one at a time and are unloaded in between. Each answer is written
to outputs.jsonl as soon as it arrives.

Writes a new folder results/runs/<time>-<benchmark>/ with config.json,
questions.jsonl (the accepted questions), outputs.jsonl, scores.jsonl and
metrics.json / metrics.csv / metrics.md.

Example:
    python run_experiment.py --benchmark results/benchmark-saref-pilot.template.jsonl
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

from src.evaluate import evaluate_run, read_jsonl
from src.provenance import code_version
from src.questions import OLLAMA_URL
from src.systems.common import OllamaChat
from src.systems.llm_only import LLMOnly
from src.systems.text_rag import DEFAULT_K, TextRAG


MODELS = ("llama3.1:8b", "qwen2.5:7b-instruct")
SYSTEMS = ("llm_only_abstain", "llm_only_forced", "text_rag")


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reviews_path(benchmark):
    benchmark = Path(benchmark)
    return benchmark.parent / "reviews" / (benchmark.name[:-len(".jsonl")] + ".reviews.jsonl")


def select_questions(benchmark, reviews=None, allow_unreviewed=False):
    """Accepted questions with their review attached; all questions if allowed."""
    questions = read_jsonl(benchmark)
    reviews = Path(reviews) if reviews else reviews_path(benchmark)
    latest = {}
    if reviews.is_file():
        for record in read_jsonl(reviews):
            latest[record["id"]] = record
    for question in questions:
        review = latest.get(question["id"])
        if review:
            question["review_status"] = review["decision"]
            question["review_rationale"] = review["reason"]
    if allow_unreviewed:
        return questions, reviews
    accepted = [question for question in questions if question["review_status"] == "accepted"]
    if not accepted:
        counts = {}
        for question in questions:
            counts[question["review_status"]] = counts.get(question["review_status"], 0) + 1
        raise ValueError(f"No accepted questions in {benchmark} (reviews: {reviews}; statuses: {counts}). "
                         "Review them in the UI first, or pass --allow-unreviewed for a labelled smoke run.")
    return accepted, reviews


def make_systems(names, client, k, forbidden):
    systems = []
    for name in names:
        if name == "text_rag":
            systems.append(TextRAG(client, k, forbidden))
        elif name.startswith("llm_only_"):
            systems.append(LLMOnly(client, name[len("llm_only_"):]))
        else:
            raise ValueError(f"Unknown system {name!r}; choose from {SYSTEMS}")
    return systems


def run(arguments, log=print):
    version = code_version()
    if not version["tag"] or version["dirty"]:
        log(f"Warning: code is not an exact, clean tag ({version}); the run records this in config.json")
    questions, reviews = select_questions(arguments.benchmark, arguments.reviews, arguments.allow_unreviewed)
    if arguments.limit:
        questions = questions[:arguments.limit]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    label = arguments.benchmark.name[:-len(".jsonl")]
    suffix = "-UNREVIEWED" if arguments.allow_unreviewed else ""
    folder = arguments.output_root / f"{stamp}-{label}{suffix}"
    if folder.exists():
        raise FileExistsError(f"{folder} exists")
    folder.mkdir(parents=True)
    # The systems never see these: original registries are forbidden for retrieval.
    forbidden = sorted({question["support"]["original"]["registry"] for question in questions})
    for question in questions:
        if question["support"]["reduced"]["registry"] in forbidden:
            raise ValueError(f"{question['id']}: reduced registry is also an original registry")
    (folder / "questions.jsonl").write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in questions),
                                            encoding="utf-8")
    config = {
        "command": sys.argv,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "code_version": version,
        "benchmark": str(arguments.benchmark),
        "benchmark_sha256": sha256_file(arguments.benchmark),
        "reviews": str(reviews) if reviews.is_file() else None,
        "reviews_sha256": sha256_file(reviews) if reviews.is_file() else None,
        "reviewed_only": not arguments.allow_unreviewed,
        "questions": len(questions),
        "question_ids": [question["id"] for question in questions],
        "models": {},
        "systems": {},
        "seed": arguments.seed,
        "top_k": arguments.k,
        "note": "UNREVIEWED smoke run; not the experiment" if arguments.allow_unreviewed else "accepted questions only",
    }
    outputs = folder / "outputs.jsonl"
    for model in arguments.models:
        client = OllamaChat(model, arguments.ollama_url, arguments.seed)
        config["models"][model] = client.info
        systems = make_systems(arguments.systems, client, arguments.k, forbidden)
        for system in systems:
            config["systems"][system.name] = system.info
        (folder / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        log(f"{model} ({client.info['digest'][:12]}): {len(systems)} systems x {len(questions)} questions")
        for system in systems:
            for number, question in enumerate(questions, 1):
                if isinstance(system, TextRAG):
                    result = system.answer(question["question"], question["support"]["reduced"]["registry"])
                else:
                    result = system.answer(question["question"])
                result = {"question_id": question["id"], "split_group": question["split_group"], **result}
                with outputs.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(result, ensure_ascii=False) + "\n")
                state = "abstained" if result["abstained"] else "answered"
                log(f"  {system.name:<17} {number:>3}/{len(questions)} {question['id']} {state}"
                    f"{' ERROR ' + result['error'] if result['error'] else ''}")
        client.unload()
    (folder / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    _, table = evaluate_run(folder, arguments.seed)
    return folder, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--reviews", type=Path, help="reviews JSONL (default: results/reviews/<benchmark>.reviews.jsonl)")
    parser.add_argument("--models", nargs="+", default=list(MODELS))
    parser.add_argument("--systems", nargs="+", default=list(SYSTEMS), choices=SYSTEMS)
    parser.add_argument("--k", type=int, default=DEFAULT_K, help="records retrieved by text_rag")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--output-root", type=Path, default=Path("results/runs"))
    parser.add_argument("--allow-unreviewed", action="store_true",
                        help="smoke test on unreviewed questions; the folder is marked -UNREVIEWED")
    parser.add_argument("--limit", type=int, help="only the first N questions (smoke tests)")
    arguments = parser.parse_args()
    try:
        folder, table = run(arguments)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"\nRun written to {folder}\n")
    print(table)


if __name__ == "__main__":
    main()
