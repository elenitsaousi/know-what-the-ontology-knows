"""Apply the verifiers to the text-RAG answers of an existing run, then re-score it.

The answering models are not re-run. Claim extraction calls the model that
wrote each answer (one model at a time). New files go into the run folder:

    outputs.entity_check.jsonl, outputs.entity_check.meta.json
    outputs.claim_check.jsonl,  outputs.claim_check.meta.json

outputs.jsonl, the benchmark and the reviews are never changed; existing
verifier files are never overwritten. Each verifier gets only the original
output record, the question text and that question's reduced registry
(original registries are passed as forbidden).

Example:
    python -m src.verify --run results/runs/<folder>
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from src.evaluate import evaluate_run, read_jsonl
from src.provenance import code_version
from src.questions import OLLAMA_URL
from src.systems.common import OllamaChat
from src.verify.claim_check import ClaimCheck
from src.verify.entity_check import EntityCheck


VERIFIERS = ("entity_check", "claim_check")
SOURCE_SYSTEM = "text_rag"


def run_verifiers(folder, verifiers=VERIFIERS, ollama_url=OLLAMA_URL, seed=0, log=print):
    folder = Path(folder)
    questions = {row["id"]: row for row in read_jsonl(folder / "questions.jsonl")}
    sources = [output for output in read_jsonl(folder / "outputs.jsonl") if output["system"] == SOURCE_SYSTEM]
    if not sources:
        raise ValueError(f"No {SOURCE_SYSTEM} outputs in {folder / 'outputs.jsonl'}")
    forbidden = sorted({row["support"]["original"]["registry"] for row in questions.values()})
    targets = {name: (folder / f"outputs.{name}.jsonl", folder / f"outputs.{name}.meta.json") for name in verifiers}
    for name, paths in targets.items():
        if any(path.exists() for path in paths):
            raise FileExistsError(f"{paths[0]} already exists; verifier outputs are never overwritten")

    def task(output):
        question = questions[output["question_id"]]
        return question["question"], question["support"]["reduced"]["registry"]

    for name in verifiers:
        output_path, meta_path = targets[name]
        started = datetime.now(timezone.utc).isoformat()
        meta = {"command": sys.argv, "started_at": started, "code_version": code_version(),
                "source_system": SOURCE_SYSTEM,
                "source_outputs": "outputs.jsonl", "answers": len(sources), "seed": seed, "models": {}}
        if name == "entity_check":
            verifier = EntityCheck(forbidden)
            meta["verifier"] = verifier.info
            with output_path.open("x", encoding="utf-8") as handle:
                for output in sources:
                    _, registry = task(output)
                    handle.write(json.dumps(verifier.verify(output, registry), ensure_ascii=False) + "\n")
            log(f"entity_check: {len(sources)} answers -> {output_path.name}")
        else:
            with output_path.open("x", encoding="utf-8") as handle:
                for model in sorted({output["model"] for output in sources}):
                    client = OllamaChat(model, ollama_url, seed)
                    verifier = ClaimCheck(client, forbidden)
                    meta["models"][model] = client.info
                    meta["verifier"] = {key: value for key, value in verifier.info.items() if key != "extraction_model"}
                    batch = [output for output in sources if output["model"] == model]
                    for number, output in enumerate(batch, 1):
                        text, registry = task(output)
                        record = verifier.verify(output, registry, text)
                        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                        handle.flush()
                        log(f"  claim_check {model} {number:>3}/{len(batch)} {output['question_id']} "
                            f"{record['verification']['label']}")
                    client.unload()
            log(f"claim_check: {len(sources)} answers -> {output_path.name}")
        meta["finished_at"] = datetime.now(timezone.utc).isoformat()
        meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return evaluate_run(folder, seed)


def recheck_claims(folder, seed=0, log=print):
    """Re-apply the claim checks to the logged claims of outputs.claim_check.jsonl (no model
    calls), e.g. after a fix to the deterministic rules. The previous file is kept as
    outputs.claim_check.jsonl.<time>.previous."""
    folder = Path(folder)
    path, meta_path = folder / "outputs.claim_check.jsonl", folder / "outputs.claim_check.meta.json"
    questions = {row["id"]: row for row in read_jsonl(folder / "questions.jsonl")}
    forbidden = sorted({row["support"]["original"]["registry"] for row in questions.values()})
    verifier = ClaimCheck(None, forbidden)
    records = []
    for record in read_jsonl(path):
        question = questions[record["question_id"]]
        records.append(verifier.recheck(record, question["support"]["reduced"]["registry"], question["question"]))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = folder / f"outputs.claim_check.jsonl.{stamp}.previous"
    path.rename(backup)
    with path.open("x", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta.setdefault("rechecks", []).append({"at": datetime.now(timezone.utc).isoformat(), "previous": backup.name,
                                            "command": sys.argv, "code_version": code_version()})
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log(f"claim_check: rechecked {len(records)} answers from logged claims; previous file kept as {backup.name}")
    return evaluate_run(folder, seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", type=Path, required=True, help="run folder written by run_experiment.py")
    parser.add_argument("--verifiers", nargs="+", choices=VERIFIERS, default=list(VERIFIERS))
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--recheck-claims", action="store_true",
                        help="re-apply the claim checks to the logged claims, without model calls")
    arguments = parser.parse_args()
    try:
        if arguments.recheck_claims:
            _, table = recheck_claims(arguments.run, arguments.seed)
        else:
            _, table = run_verifiers(arguments.run, arguments.verifiers, arguments.ollama_url, arguments.seed)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(table)


if __name__ == "__main__":
    main()
