# Amendment 1 to the models-local-v1 pre-registration

Made after the pre-registration was committed (tag `models-local-v1`, commit
0d8c567) and **before any model was pulled or run**. The pre-registration
itself is unchanged; this file records the deviation. New tag:
`models-local-v1.1`.

## Reason

The four models to pull need about 34.7 GB (8.16 + 9.05 + 8.99 + 8.54 GB), but
the disk had 21 GB free. The author chose to rotate models rather than delete
files or change storage.

## Changes

1. **Rotation.** Models are handled one at a time: pulled with the pinned tag if
   missing, digest-checked, used for all their work, then removed again if the
   runner pulled them (`src/models_local.py --rotate`). Models installed before
   the study (`llama3.1:8b`, `qwen2.5:7b-instruct`, and the unrelated
   `llama3:latest`, `llama3.2:latest`) are never removed. Every pull and removal
   is logged in `results/models_local/rotation.json`.
2. **Order.** Instead of "all seed-0 work first, then seeds 1 and 2", each model
   runs seeds 0, 1 and 2 on both wordings before the next model starts (plan
   order: llama3.1:8b, qwen2.5:7b-instruct, gemma3:12b-it-q4_K_M,
   phi4:14b-q4_K_M, qwen2.5:14b-instruct-q4_K_M), and the q8_0 pilot run comes
   last. Results do not depend on the order; if the run stops early, fewer
   models have their primary seed.
3. **Check and estimate** run per model in the same rotation, so each new model
   is downloaded twice (once for the estimate, once for the run).

Unchanged: models, tags, digests, memory-fit rule, benchmark, systems, frozen
scoring, seeds, analyses and everything recorded per run. Runs record the
commit and tag `models-local-v1.1` with `dirty: false`.
