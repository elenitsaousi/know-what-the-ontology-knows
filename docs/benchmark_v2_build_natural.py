"""Build the natural-wording copies of benchmark v2 from hand-written wordings.

As docs/heldout_build_natural.py for heldout-v1: each record of
results/benchmark-v2-{pilot,heldout}.template.jsonl is copied with only the question
text replaced; the template wording stays in question_template, and gold fields, ids
and split groups are unchanged. Every wording must pass the frozen paraphrase
validator and the v2 quoting rules (src.benchmark_v2.wording_problems). Refuses to
overwrite. Run from the repository root:

    python docs/benchmark_v2_build_natural.py
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.benchmark_v2 import wording_problems  # noqa: E402
from src.evaluate import read_jsonl  # noqa: E402
from src.provenance import code_version  # noqa: E402

WORDINGS = Path("docs/benchmark_v2_natural_wordings.json")
SPLITS = ("pilot", "heldout")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = json.loads(WORDINGS.read_text(encoding="utf-8"))
    templates = {split: Path(f"results/benchmark-v2-{split}.template.jsonl") for split in SPLITS}
    outputs = {split: Path(f"results/benchmark-v2-{split}.natural.jsonl") for split in SPLITS}
    for output in outputs.values():
        if output.exists() or output.with_suffix(".meta.json").exists():
            sys.exit(f"Error: {output} or its .meta.json exists")
    rows = {split: read_jsonl(path) for split, path in templates.items()}
    ids = {row["id"] for split in SPLITS for row in rows[split]}
    if set(source["wordings"]) != ids:
        sys.exit(f"Error: wordings and benchmark ids differ ({len(set(source['wordings']) ^ ids)} ids)")
    failures = []
    built = {split: [] for split in SPLITS}
    for split in SPLITS:
        for row in rows[split]:
            text = source["wordings"][row["id"]]
            reasons = wording_problems(text, row)
            if reasons:
                failures.append(f"{row['id']} {text!r}: {reasons}")
                continue
            built[split].append({**row, "question": text, "wording": "paraphrase", "paraphrase": {
                "source": "hand-written", "author": source["author"], "wordings_file": str(WORDINGS),
                "candidate": text, "rejection_reasons": [], "accepted": True}})
    if failures:
        sys.exit("Error: wordings rejected:\n  " + "\n  ".join(failures))
    for split in SPLITS:
        with outputs[split].open("x", encoding="utf-8") as handle:
            for row in built[split]:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        outputs[split].with_suffix(".meta.json").write_text(json.dumps({
            "created_at": datetime.now(timezone.utc).isoformat(), "command": sys.argv,
            "code_version": code_version(), "template_benchmark": str(templates[split]),
            "template_benchmark_sha256": sha256(templates[split]), "wordings_file": str(WORDINGS),
            "wordings_sha256": sha256(WORDINGS), "author": source["author"], "questions": len(built[split]),
            "wording": "natural (hand-written), entity term(s) kept in quotes",
        }, indent=2) + "\n", encoding="utf-8")
        print(f"{len(built[split])} questions written to {outputs[split]}")


if __name__ == "__main__":
    main()
