"""Build the natural-wording copy of the held-out benchmark from hand-written wordings.

Each record of results/benchmark-saref-heldout.template.jsonl is copied with only the
question text replaced; the template wording stays in question_template, and the gold
fields, ids and split groups are unchanged. Every wording must pass the frozen paraphrase
validator (src.questions.validate_paraphrase) and keep the quoted entity term. Refuses
to overwrite. Run from the repository root:

    python docs/heldout_build_natural.py
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.evaluate import read_jsonl  # noqa: E402
from src.provenance import code_version  # noqa: E402
from src.questions import validate_paraphrase  # noqa: E402

TEMPLATE = Path("results/benchmark-saref-heldout.template.jsonl")
WORDINGS = Path("docs/heldout-natural-wordings-saref.json")
OUTPUT = Path("results/benchmark-saref-heldout.natural.jsonl")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def spec_for(row):
    scope = re.search(r"\b(SAREF\w*)", row["question_template"]).group(1)
    leak = [] if row["template"] == "class_existence" else [answer["text"] for answer in row["acceptable_answers"]]
    return {"template": row["template"], "question": row["question_template"], "label": row["entity_label"],
            "scope": scope, "leak_terms": leak}


def main():
    meta_path = OUTPUT.with_suffix(".meta.json")
    if OUTPUT.exists() or meta_path.exists():
        sys.exit(f"Error: {OUTPUT} or its .meta.json exists")
    source = json.loads(WORDINGS.read_text(encoding="utf-8"))
    rows = read_jsonl(TEMPLATE)
    if set(source["wordings"]) != {row["id"] for row in rows}:
        sys.exit("Error: wordings and benchmark ids differ")
    out = []
    for row in rows:
        text = source["wordings"][row["id"]]
        reasons = validate_paraphrase(text, spec_for(row))
        if f'"{row["entity_label"]}"' not in text:
            reasons.append("entity term not quoted exactly")
        if reasons:
            sys.exit(f"Error: {row['id']} {text!r}: {reasons}")
        out.append({**row, "question": text, "wording": "paraphrase", "paraphrase": {
            "source": "hand-written", "author": source["author"], "wordings_file": str(WORDINGS),
            "candidate": text, "rejection_reasons": [], "accepted": True}})
    with OUTPUT.open("x", encoding="utf-8") as handle:
        for row in out:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    meta_path.write_text(json.dumps({
        "created_at": datetime.now(timezone.utc).isoformat(), "command": sys.argv,
        "code_version": code_version(), "template_benchmark": str(TEMPLATE),
        "template_benchmark_sha256": sha256(TEMPLATE), "wordings_file": str(WORDINGS),
        "wordings_sha256": sha256(WORDINGS), "author": source["author"], "questions": len(out),
        "wording": "natural (hand-written), entity term kept in quotes",
    }, indent=2) + "\n", encoding="utf-8")
    print(f"{len(out)} questions written to {OUTPUT}")


if __name__ == "__main__":
    main()
