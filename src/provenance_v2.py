"""provenance-v1 on the benchmark-v2 held-out set (amendment: docs/provenance_v1_amendment1.md).

provenance-v1 (src.verify.provenance, unchanged) refuses every path containing
"heldout", because it was tuned on the pilot. This wrapper replaces that refusal by
a gate for one invocation and then runs the unchanged provenance-v1 command line.
The gate lets a path through only when all of the following hold; anything else
containing "heldout" (e.g. heldout-v1) is still refused:

* the git tag V2_TAG exists (the v2 benchmark and pre-registration are frozen);
* the path is a benchmark-v2 held-out benchmark file, or a run folder whose
  config.json names one, and that file is byte-identical to its copy at V2_TAG;
* the command is "rescore" or "offline" ("tune" on held-out data is never allowed).

Example:
    python -m src.provenance_v2 rescore --run results/models_local/v2-heldout-template/llama3-1-8b-s0
"""

import hashlib
import json
from pathlib import Path
import sys

from src.provenance import git
from src.verify import provenance


V2_TAG = "benchmark-v2"
V2_HELDOUT = ("results/benchmark-v2-heldout.template.jsonl", "results/benchmark-v2-heldout.natural.jsonl")
ALLOWED_COMMANDS = ("rescore", "offline")
ROOT = Path(__file__).resolve().parents[1]


def tagged_sha256(relative, tag=V2_TAG, root=ROOT):
    """sha256 of a file as committed at `tag`, or None."""
    import subprocess
    try:
        result = subprocess.run(["git", "show", f"{tag}:{relative}"], cwd=root, capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return hashlib.sha256(result.stdout).hexdigest() if result.returncode == 0 else None


def benchmark_of(path, root=ROOT):
    """The benchmark file a path stands for: itself, or the benchmark named in a run folder's config.json."""
    path = Path(path)
    if path.is_dir():
        config = path / "config.json"
        if not config.is_file():
            return None
        path = Path(json.loads(config.read_text(encoding="utf-8"))["benchmark"])
    path = path if path.is_absolute() else (root / path)
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None


def gate_reason(path, root=ROOT, tag=V2_TAG):
    """None if provenance-v1 may read `path`, else why not."""
    if provenance.HELDOUT_MARKER not in str(path):
        return None
    if not git("rev-parse", "--verify", "--quiet", f"refs/tags/{tag}", root=root):
        return f"tag {tag} does not exist yet; benchmark-v2 held-out stays sealed"
    benchmark = benchmark_of(path, root)
    if benchmark not in V2_HELDOUT:
        return f"{path} is not benchmark-v2 held-out (benchmark: {benchmark})"
    current = root / benchmark
    if not current.is_file() or hashlib.sha256(current.read_bytes()).hexdigest() != tagged_sha256(benchmark, tag, root):
        return f"{benchmark} differs from its copy at tag {tag}"
    return None


def gated_refuse(*paths):
    for path in paths:
        reason = gate_reason(path)
        if reason:
            raise ValueError(f"Refusing {path}: {reason}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ALLOWED_COMMANDS:
        sys.exit(f"Error: only {ALLOWED_COMMANDS} are allowed through this wrapper")
    original = provenance.refuse_heldout
    provenance.refuse_heldout = gated_refuse
    saved = sys.argv
    sys.argv = ["src.verify.provenance", *argv]
    try:
        provenance.main()
    finally:
        provenance.refuse_heldout, sys.argv = original, saved


if __name__ == "__main__":
    main()
