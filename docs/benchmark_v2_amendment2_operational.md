# benchmark-v2, operational amendment 2: the runner's own state files never block a run

Status: recorded 2026-10-19, after the prompts-v2 bridge run and before any further run.
Operational only: no question, prompt, model, setting, verifier rule or metric changes.

## Problem

- The runner writes three state files into `results/models_local_v2/`:
  - `progress.log` (the progress log);
  - `check.json` (model digests and memory fit);
  - `rotation.json` (models pulled and removed).
- They were committed with the benchmark-v2 results (`42414d8`), so they were tracked.
- The runner refuses to start on a tree with modified tracked files (frozen `code_version`).
  It therefore refused to start after its own `check` step had rewritten them.
- Before the bridge run, two commits worked around this; neither changed any code (see the
  entry of 2026-10-19 in `docs/prompts_v2_amendment.md`):
  - `77d83f2` committed the rewritten files;
  - `ed0d46f` untracked `results/models_local_v2`.

## Change (`src/models_local_v2.py`; tagged code unchanged)

- **Dirty check.** `runner_code_version()` is the frozen `code_version()`, except that
  modifications of exactly these three paths do not count:
  `results/models_local_v2/progress.log`, `results/models_local_v2/check.json` and
  `results/models_local_v2/rotation.json`.
  - Any other tracked change still makes the tree dirty and the run is refused. That includes a
    file of the same name elsewhere and any other file in `results/models_local_v2/`.
  - The ignored paths are recorded in each new run folder's `config.json` under
    `code_version.ignored_runner_state`.
- **Prepare step.** `RunFolderV2.prepare` now implements the frozen `prepare` step with this
  check. The provenance comparison when resuming is unchanged: commit, model digest, Ollama
  version and benchmark hash. The resume rule of operational amendment 1 is unchanged.
- **Resume rule file list.** The amendment-1 resume rule also accepts this document as an
  operational file.

## Tests

`tests/test_models_local_v2.py`, `RunnerStateTests`:
- the three state files are ignored;
- any other tracked change is still dirty, including `results/other/progress.log` and
  `results/models_local_v2/x/config.json`;
- a clean tree is clean.
