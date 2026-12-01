# Pre-registration: small local models on the held-out set (models-local-v1)

Written and committed **before any model is pulled or run** for this study; the
commit is tagged `models-local-v1`. Orchestration: `src/models_local.py` (new).
Answering, verification and scoring use the frozen code of tags
`verifier-v1` (systems, entity check, claim check, evaluator) unchanged. The
plan is `docs/models_local_plan.json`.

## Hardware and software

- MacBook Pro, Apple M3 Pro, **18 GB unified memory** (`system_profiler`).
- Ollama **server 0.35.1** (`/api/version`); the `ollama` command-line client
  reports 0.14.2. Python and packages as in `requirements.txt` (rdflib 7.1.4).

## Models (Ollama, Q4_K_M, exact tags pinned)

Tags were checked against the Ollama registry before this commit: each
manifest exists, and its sha256 is the digest below (for the two models already
installed, it equals the local digest used in heldout-v1).

| tag | digest | family, size | registry size | role |
|---|---|---|---|---|
| `llama3.1:8b` | 46e0c10c039e | Llama 3.1, 8B | 4.92 GB | used in heldout-v1 (same tag and digest) |
| `qwen2.5:7b-instruct` | 845dbda0ea48 | Qwen 2.5, 7B | 4.68 GB | used in heldout-v1 (same tag and digest) |
| `gemma3:12b-it-q4_K_M` | b92b218582c5 | Gemma 3, 12B | 8.16 GB | new |
| `phi4:14b-q4_K_M` | ac896e5b8b34 | Phi-4, 14B | 9.05 GB | new |
| `qwen2.5:14b-instruct-q4_K_M` | 7cdf5a0187d5 | Qwen 2.5, 14B | 8.99 GB | within-family size comparison |

The Qwen ~14B model is **Qwen 2.5 14B Instruct**, the same family as the
existing `qwen2.5:7b-instruct`, so the comparison is within one family. It is
not a Qwen3 model and has no thinking mode, so nothing needs disabling.

**Memory fit.** `python -m src.models_local check` pulls nothing; after the
models are pulled it verifies each digest, loads the model with one call and
reads `/api/ps`. A model **fits** if it is loaded entirely on the GPU
(`size_vram == size`). A model that does not fit, or whose digest differs, is
**dropped and recorded** in `results/models_local/check.json` and in the
report; no other model is substituted.

## Quantisation sensitivity

`llama3.1:8b-instruct-q8_0` (digest b158ded76fa0, 8.54 GB), **pilot only**
(`results/benchmark-saref-pilot.template.jsonl`, 65 questions), seed 0, all
three systems with verification. Agreement with the Q4_K_M answers of
`llama3.1:8b` in the committed pilot run `20261008-205614` is reported
(same answer text, same abstention, same correctness). **It is reported and not
acted on.**

## Benchmark

heldout-v1 (commit a22079d), both wordings, accepted questions only (108 of
108 each):

| file | sha256 |
|---|---|
| `results/benchmark-saref-heldout.template.jsonl` | `084d576780a328b73049f47eecad08b03b0ebac2ab88ebdd2b752daa6d0b9fda` |
| `results/benchmark-saref-heldout.natural.jsonl` | `641414c3b219ff2192e5641c490b67a3ab3a30b974f9167bb916f35c531ec453` |
| `results/reviews/benchmark-saref-heldout.template.reviews.jsonl` | `186d705a99a40fcf2e7c7d5c7523c537bd53d20f1dea1f7957955b3972dac0e0` |
| `results/reviews/benchmark-saref-heldout.natural.reviews.jsonl` | `ebd957f33a6862d22f5a805328fcb773cf2929c332c135e5014ee32ab349ca89` |

Systems: LLM-only abstain-allowed, LLM-only answer-forced, text RAG (top 5),
exactly as in heldout-v1. The runtime estimate uses the first 5 questions of the
**pilot** benchmark, never held-out questions.

## Scoring

Identical frozen verifier-v1 scoring for every model: entity check and claim
check on the text-RAG answers (claims extracted by the same model, seed of the
run), and `src.evaluate` metrics. **No per-model prompt, threshold or code
change.**

Graded provenance labels (provenance-v1: ENTAILED, ANALOGICAL) are **not**
computed: provenance-v1 refuses held-out paths by design (it was not to be
tested on heldout-v1), and the entailment work is a separate step. The
evaluator's own diagnostics (near-neighbour substitution, abstention from text)
are part of the frozen evaluator and are reported.

## Settings and repeats

- Temperature 0; **3 repeats per model with seeds 0, 1, 2** (answering and claim
  extraction use the run's seed). **The primary analysis uses seed 0.**
- Order: all seed-0 work for all models first, then the q8_0 pilot run, then
  seeds 1 and 2. One model is loaded at a time and unloaded after its block.
- Failures (e.g. the frozen 300 s request timeout) are not retried; they count
  as failures, as in heldout-v1.

## Recorded per run

Each run folder `results/models_local/<benchmark>/<model>-s<seed>/` records in
`config.json` the model digest (from `/api/tags`, as `ollama list`), the
Ollama server version, the commit and tag (`dirty` must be false; the runner
refuses otherwise), the plan, pre-registration, benchmark and reviews hashes,
and the seed. Each verifier writes the same into its `.meta.json`. A folder is
never resumed under a different commit, digest, Ollama version or benchmark.

## Analyses (per model and in total; each wording separately)

From seed 0, with 95% percentile bootstrap intervals (2,000 resamples)
**clustered by snapshot** (split group = ablation root), as in the evaluator:

1. **Unsupported-answer rate** on targets (definition and superclass
   questions; class_existence excluded).
2. **Silent false grounding vs disclosed inference** (answered targets with
   `claimed_supported` true vs false).
3. **Entity check vs claim check:** silent false grounding of text RAG, text RAG
   + entity check and text RAG + claim check. "The existence check inflates
   false grounding" for a model means: more silent-false-grounding targets
   with the entity check than without it.
4. **Near-neighbour substitution** (`nn_answer_from_sibling`, counts).
5. **Over-abstention on controls.**
6. Control accuracy and failure counts, for context.

**Total:** the same metrics on the seed-0 items of all models together,
clustered by snapshot. **One table with all models side by side.**

**Agreement across repeats** (seeds 0, 1, 2), per model, wording and system: the
share of items whose normalized answer text, abstention, and correctness are
the same in all three runs.

**Reproducibility:** for `llama3.1:8b` and `qwen2.5:7b-instruct`, agreement of
the seed-0 rerun with the committed heldout-v1 runs (`20261008-225807`
template, `20261008-234203` natural). The committed runs are not replaced.

This study is descriptive: no hypothesis test decides a claim. Any deviation
from this document is reported as such.

## Procedure

1. Commit this file, the plan and the runner; tag `models-local-v1`.
2. Pull the five models and the q8_0 model with their pinned tags; run
   `check` (digests, memory fit).
3. `estimate`: 5 pilot questions per model, tokens/s and latency; report the
   total estimated runtime **before** the full run.
4. Full run, resumable (each answer written immediately; completed items
   skipped on restart): `caffeinate -i .venv/bin/python -m src.models_local run`.
5. `report`.
