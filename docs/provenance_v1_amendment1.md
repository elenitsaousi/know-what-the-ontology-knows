# provenance-v1, Amendment 1: use on the benchmark-v2 held-out set

Status: recorded 2026-10-15, before the benchmark-v2 tag and before any benchmark-v2 run.

## What changes

provenance-v1 (`src/verify/provenance.py`, tag `provenance-v1`) refuses every path that contains
`heldout`, because k and the threshold were chosen on the SAREF pilot. heldout-v1 was never
meant to test it.

benchmark-v2 is a new benchmark built after provenance-v1 was frozen. Its held-out split
contains no class of the pilot or of heldout-v1. The graded provenance labels (ASSERTED,
ENTAILED, ANALOGICAL, UNSUPPORTED) are therefore evaluated on it as a pre-registered outcome,
with k = 3 and threshold = 0, unchanged.

## How

- `src/verify/provenance.py` is unchanged. The new wrapper `src/provenance_v2.py` swaps the
  `heldout` refusal for a gate for one invocation, then runs the unchanged provenance-v1
  command line.
- The gate lets a path through only if all three conditions hold:
  1. the git tag `benchmark-v2` exists;
  2. the path is `results/benchmark-v2-heldout.template.jsonl` or `results/benchmark-v2-heldout.natural.jsonl`, or a run folder whose `config.json` names one of them;
  3. that file is byte-identical to its copy at the tag.
- Every other path containing `heldout` is still refused, including heldout-v1.
- Only `rescore` and `offline` are allowed. `tune` on held-out data is refused.
- Tests: `tests/test_provenance_v2.py`.

## Command, once the tag exists

    python -m src.provenance_v2 rescore --run results/models_local/<benchmark-v2 held-out run>/<model>-s0
