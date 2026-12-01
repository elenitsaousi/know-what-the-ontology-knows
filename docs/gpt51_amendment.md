# Amendment: GPT-5.1 on the benchmark-v2 held-out set (gpt51-prereg-v1)

Status: written 2026-10-19 and committed with the code (tag `gpt51-prereg-v1`) before any
OpenAI API call. It extends the benchmark-v2 pre-registration (`docs/benchmark_v2_prereg.md`)
to one more model and changes nothing in it.

## Purpose

Test whether H1–H4 also hold for the model used by Bose et al. ("GPT-5.1"). Their paper gives
no snapshot or settings.

## Model and settings

- **Model:** `gpt-5.1` (OpenAI API, chat-completions endpoint, `openai` Python package 3.35.1).
  - `check` makes one small call and records the exact model string the API returns, e.g. a dated
    snapshot.
  - The run pins that string, and every call records the string actually returned.
- **Reasoning effort:** the lowest the model accepts, `none`, otherwise `low`.
- **Temperature and seed:** temperature 0 and seed 0 if the model accepts them, otherwise the
  API defaults.
  - Settings are found by `check`. Each invocation makes exactly one call; a rejected parameter is
    recorded and left out by the next `check`.
  - The run uses exactly the settings of the last successful check, recorded in
    `results/models_api_v2/check.json` and in each run folder's `config.json`.
- **Structured output:** the same JSON schemas as the local runs (answers:
  `src.systems.common.OUTPUT_SCHEMA`; claims: `src.verify.claim_check.CLAIM_SCHEMA`), sent in
  strict mode.
  - Strict mode requires `"additionalProperties": false` on every object. Nothing else differs:
    same fields, types and required fields.
- **Recorded per call:** response id, model string returned, usage (input, cached input, output
  and reasoning tokens), system fingerprint, cost.
- **API key:** read only from the environment variable `OPENAI_API_KEY`, never written to any
  file, log or error message (errors are redacted).

## Scope (unchanged from benchmark v2)

- **Questions:** the frozen benchmark-v2 held-out split, both wordings (template and natural),
  accepted questions only: 572 per wording, including the 128 entailment questions.
- **Systems:**
  - prompts-v2 systems: LLM-only abstain, LLM-only forced, text RAG (top 5);
  - the entity check;
  - the claim check, with claims extracted by GPT-5.1 itself, as the local models extracted
    their own.
- **Scoring and verification:** evaluator, verifiers, graded provenance (H4, through the
  provenance amendment gate) and the report code are the existing code, unchanged.
- **Seed:** 0 only, one run.

## Execution

- **Mode:** synchronous (`run`) or the OpenAI Batch API (`batch-submit` / `batch-collect`: answers
  in one batch, then claim extraction in a second batch built from the answers).
  - Records are identical in format; the mode is recorded in each record (`execution_mode`) and
    in `config.json`.
  - A run folder cannot mix modes.
  - The choice of mode affects price and latency, not the analysis.
- **Retries:** only 429, 5xx, timeouts and connection errors are retried, with exponential
  backoff, at most 5 attempts in all, each retry logged.
- **Failures:** any other error (other 4xx, refusals) and any invalid output are failures, scored
  exactly as in the local runs and not retried:
  - a failed answer is an empty, non-abstaining answer;
  - a failed claim extraction gives no claims, so the label is NONE.
- **Resumable per item.**
- **Budget:**
  - prices per million tokens from `docs/gpt51_plan.json`, OpenAI pricing page, 2026-10-19:

    | | input | cached input | output |
    |---|---|---|---|
    | standard | $1.25 | $0.125 | $10.00 |
    | batch | $0.625 | $0.0625 | $5.00 |

  - Hard cap `MAX_USD = 20`. The run stops cleanly before the next call once the cumulative cost
    reaches it, and resumes where it stopped.
  - Raising the cap is a recorded deviation.

## Analysis (pre-registered)

- **Analysed separately:** GPT-5.1 is analysed on its own and **not pooled** with the five local
  models.
- **Same hypotheses and criteria, applied to GPT-5.1 alone,** per wording, with 95% bootstrap
  CIs (2,000 resamples) clustered by snapshot (H1–H3) or by subject class (H4):
  - **H1:** for both LLM-only variants, silent false grounding on targets > 0.5, with its CI
    entirely above text RAG's.
  - **H2:** the entity check removes at most 10% of text RAG's silent-false-grounding cases;
    additions are reported.
  - **H3:** silent false grounding of text RAG + claim check ≤ 0.02; the over-abstention cost on
    controls is reported with CIs, no threshold.
  - **H4:** on entailment positives, the claim check (rejects = NONE; accepts = FULL or PARTIAL)
    minus graded provenance (accepts = ASSERTED or ENTAILED) rejection rate of correct "yes"
    answers > 0, with the CI above 0; on negatives, the graded false-acceptance rate ≤ the
    claim-check rate. "FULL only" is the sensitivity analysis.
- **Ambiguities:** the readings stated in the benchmark-v2 report apply unchanged: weakest claim
  vs any claim, ABSTAINED yes answers, and subsets without wrong "yes" answers on negatives.
  Both readings are reported where they differ.
- **Report:** `python -m src.models_api_v2 report` runs the benchmark-v2 report code on the GPT-5.1
  folders (`results/report_gpt51/`).
- **Statistical caution:** one model makes H1–H3 tests on a single model's items (148 targets per
  wording). The H4 negatives condition may again rest on very few wrong "yes" answers; this is
  stated, not corrected.

## Reproducibility and data

- **Reproducibility:** outputs may not be exactly reproducible. The API model can change behind a
  fixed string, and temperature and seed may not be accepted. Every raw response is therefore
  archived in the run folders (`raw_response`, with response id, model string and system
  fingerprint), and a sha256 manifest of all outputs is committed after the run.
- **Data:** the ontologies (SAREF, FIBO, IOF) and the benchmark questions derived from them are
  public data. No personal or confidential data is sent to the API.

## Commands

    .venv/bin/python -m src.models_api_v2 estimate     # offline, no network
    OPENAI_API_KEY=... .venv/bin/python -m src.models_api_v2 check
    OPENAI_API_KEY=... caffeinate -i .venv/bin/python -m src.models_api_v2 run
    .venv/bin/python -m src.models_api_v2 report

## Record of the run (2026-10-20)

- **Check:** 2026-10-19 21:12 UTC, one call.
  - Model string returned: **`gpt-5.1-2025-11-13`**.
  - Settings accepted: **reasoning effort `none`, temperature 0, seed 0**. No setting was rejected.
  - Structured output was valid. No system fingerprint was returned.
- **Run:** synchronous, 2026-10-19 21:18 – 23:26 UTC.
  - Both held-out folders complete, 572 questions each, with no failures and no retries.
  - 4,074 billed calls including the check, total cost **$6.00** (cap $20; the estimate was $7.17).
  - Results: tag `gpt51-results-v1`. The sha256 manifest of every output is
    `results/models_api_v2/MANIFEST.sha256`; the report is `results/report_gpt51/report.md`.
- **Pre-registered outcome** (GPT-5.1 alone, per wording):
  - **H1, H2 and H3 hold in both wordings.**
    - H1: LLM-only silent false grounding 0.93 and 0.92 (template), 0.88 and 0.90 (natural), vs
      text RAG 0.03.
    - H2: the entity check removes 0 of 4 cases.
    - H3: the claim check reaches 0/148.
  - **H4 does not hold under the primary reading.**
    - On positives, graded provenance rejects more correct "yes" answers than the claim check:
      26/45 vs 4/45 (template) and 27/43 vs 2/43 (natural).
    - On negatives it is not testable: GPT-5.1 gave no wrong "yes".
  - An exploratory, post-hoc diagnosis of the H4 result (provenance-v2) is reported separately and
    is not part of this pre-registration (tag `exploratory-provenance-v2`).
- **Key safety:** no API key appears in any output, log or tracked file. A search for "sk-" in
  `results/models_api_v2`, `results/report_gpt51` and the logs found nothing.
