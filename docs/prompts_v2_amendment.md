# Amendment: ontology-parametrised prompts (prompts-v2)

Status: recorded 2026-10-16, before any prompts-v2 or benchmark-v2 run. Cited by the
benchmark-v2 pre-registration.

## Why

The frozen verifier-v1 systems were written for SAREF. benchmark-v2 also asks about FIBO and
IOF, and three places in the frozen code treat SAREF differently from them:

1. **LLM-only "abstain" prompt.** It says "Answer the question from the SAREF ontology", also
   for FIBO and IOF questions. None of the other prompts names an ontology: the "forced"
   prompt, the text-RAG instruction, the output-field instructions and the claim-extraction
   prompt.
2. **Text-RAG retrieval query.** The stopword list drops "saref" but not "fibo", "iof" or
   lobe names ("sec", "core", "saref4bldg"). Scope words therefore enter BM25 retrieval only
   for some questions.
3. **Abstention from answer text.** "not in SAREF" counts as an abstention; "not in FIBO" or
   "not in IOF Core" does not. This pattern is applied by the output record, the verifier
   wrapper and the evaluator.

## What changes (new code only; tagged code unchanged)

`src/prompts_v2.py`, `src/models_local_v2.py`, tests in `tests/test_prompts_v2.py`.

1. **Prompt.** One template for all ontologies:
   - "Answer the question from the {ontology} ontology. If you don't know, say you don't know
     and set abstained to true." plus the frozen output-field instructions.
   - It is filled with the question's ontology name: SAREF, FIBO or IOF.
   - The lobe is not in the system prompt; it is named in the question ("Does FIBO SEC
     define …"). This keeps the SAREF prompt identical to the frozen prompt for every SAREF
     lobe.
   - For SAREF the prompt equals the frozen prompt character for character (tested).
   - All other prompts are the frozen ones.
2. **Text-RAG query.** The question's scope words are dropped from the retrieval query, as
   the frozen code drops "saref":
   - the scope words are the tokens of its ontology name, lobe and scope name, e.g. "fibo",
     "sec", "iof", "core", "supply", "chain", "saref4bldg";
   - they are dropped only outside the quoted entity label(s), so "manufacturing supply chain
     system" keeps all its words;
   - the frozen token order is kept;
   - index, BM25 parameters, k = 5, excerpts and instruction are frozen.
3. **Abstention.** prompts-v2 counts an answer as an abstention if it matches:
   - the frozen pattern (kept whole, so it is a subset), or
   - "not in / not part of / not defined in / not found in / not included in / not listed in
     / not present in / not mentioned in / not covered by" followed by an ontology or lobe:
     SAREF and SAREF extensions, FIBO, IOF, FIBO domains (FBC, SEC, DER, BE, IND, LOAN) and
     IOF modules (Core, Biopharma, Supply Chain, Maintenance, Certification).

   It is applied wherever the frozen pattern is: output records, the verifier wrapper and the
   evaluator. Tests cover FIBO and IOF phrasings, and answers that must not count.

Unchanged: models, quantisation, Ollama, temperature 0, seeds, output schema, the entity check
and claim check, the evaluator's metrics and bootstrap, the run-folder provenance rules, and
rotation (amendment 1).

## Expected effect on SAREF (measured before any run)

- **LLM-only prompts:** identical.
- **Abstention:** on all 5,400 seed-0 answers of models-local-v1.1 (both wordings, all models,
  systems and verifier records), the prompts-v2 patterns and the frozen patterns agree on
  every answer (0 differences).
- **Text-RAG query:** changes for 24 of 216 heldout-v1 questions (12 per wording). These are
  the 4 control groups whose question names a lobe (SAREF4CITY "City", SAREF4BLDG "Sensor",
  SAREF4ENVI "Building", SAREF4WATR "Pump"); the frozen query kept "saref4" and the lobe word.
  All other queries are token-for-token identical.

On heldout-v1, any difference from models-local-v1.1 can therefore come only from:
- those 24 retrievals;
- run-to-run variation, which models-local-v1.1 measured (agreement across seeds and with the
  committed heldout-v1 runs).

## Bridge run (pre-registered)

- **Plan:** `docs/prompts_v2_bridge_plan.json`.
  - Benchmark: heldout-v1, both wordings, accepted questions only (as in models-local-v1.1).
  - Models: the five models-local-v1.1 models, same tags and digests.
  - Seed 0. All three systems and both verifiers.
  - Output: `results/models_local_v2/<benchmark>/<model>-s0/`.
- **Primary check: H1–H3 of the benchmark-v2 pre-registration** (confirmed 2026-10-16).
  Evaluated on pooled seed-0 items (all models together, 95% bootstrap CIs clustered by
  snapshot), per wording. Each is reported as holds / does not hold, with numbers and CIs
  (`src.models_local_v2.hypotheses`):
  - **H1:** LLM-only presents most target answers as grounded, far more than text RAG.
    - Holds if, for both LLM-only variants (abstain and forced), pooled silent false
      grounding on targets is > 0.5 and its CI lies entirely above text RAG's CI.
  - **H2:** the entity check removes none or almost none of text RAG's silent-false-grounding
    cases; it can only keep or increase them.
    - Item level: the cases (model, question) that are silent false grounding for text RAG
      but not for text RAG + entity check.
    - Holds if they are at most 10% of text RAG's cases. Cases the entity check adds are
      reported too.
  - **H3:** the claim check reduces silent false grounding to 0 or near 0.
    - Holds if pooled silent false grounding of text RAG + claim check is ≤ 0.02.
    - Its cost, over-abstention on controls for text RAG vs text RAG + claim check, is reported
      with CIs, with no threshold.
  - **Thresholds:** confirmed 2026-10-16 and used unchanged in the benchmark-v2 pre-registration.
    "far more" (disjoint CIs), "almost none" (≤ 10%) and "near 0" (≤ 0.02) are
    fixed here, before any prompts-v2 run.
  - **Bridge check:** passes if each hypothesis has the same outcome as on the
    models-local-v1.1 seed-0 runs. Any hypothesis that does not hold is stated plainly in the
    report.
  - **Baseline (models-local-v1.1, computed 2026-10-16, no model call): H1, H2 and H3 all hold
    in both wordings.**
    - Template:
      - H1: LLM-only abstain 0.74 (134/180) [0.69, 0.81], forced 0.73 (132/180)
        [0.68, 0.79], text RAG 0.03 (6/180) [0.01, 0.07].
      - H2: the entity check removes 0 of 6 cases and adds 3.
      - H3: text RAG + claim check 0.00 (0/180). Over-abstention 0.07 (20/270) → 0.10
        (27/270).
    - Natural:
      - H1: 0.74 (133/180) and 0.71 (128/180) vs 0.05 (9/180).
      - H2: removes 0 of 9, adds 4.
      - H3: 0.00 (0/180). Over-abstention 0.06 (15/270) → 0.11 (30/270).
- **Reported:**
  - per model and system, answer-level agreement with the models-local-v1.1 seed-0 runs
    (same normalized answer text, same abstention, same correctness;
    `src.models_local.agreement_pair`);
  - the full models-local metric table for prompts-v2;
  - the evaluator-only effect: models-local-v1.1 outputs re-scored with the prompts-v2
    abstention patterns, with no model call (`rescore-v1`).
- **If a direction flips:**
  - it is reported as such;
  - benchmark-v2 still uses prompts-v2, since the SAREF-only prompt cannot serve FIBO and IOF;
  - the flip is discussed as a prompt sensitivity of that finding.
- **Runtime:** 108 questions × 2 wordings × 3 systems × 5 models × about 8 s = about 7.2 h.

## Commands (after the benchmark-v2 tag; run from the repository root)

    caffeinate -i .venv/bin/python -m src.models_local_v2 check      --plan docs/prompts_v2_bridge_plan.json
    caffeinate -i .venv/bin/python -m src.models_local_v2 run        --plan docs/prompts_v2_bridge_plan.json
    .venv/bin/python -m src.models_local_v2 rescore-v1 --plan docs/prompts_v2_bridge_plan.json
    .venv/bin/python -m src.models_local_v2 report     --plan docs/prompts_v2_bridge_plan.json

## Record of the bridge run (2026-10-19)

The bridge run (`docs/prompts_v2_bridge_plan.json`) ran to completion. H1, H2 and H3 have the
same outcome as on models-local-v1.1 in both wordings (`results/models_local_v2/bridge_report.md`).

Two commits were needed before the runner would start. **Neither changed any code.**

- **`77d83f2`** force-added `results/models_local_v2/check.json`, `progress.log` and
  `rotation.json`.
  - These runner state files were tracked since the benchmark-v2 results commit (`42414d8`).
  - The bridge `check` step had just rewritten them.
  - The runner refuses to start on a tree with modified tracked files.
- **`ed0d46f`** ran `git rm -r --cached results/models_local_v2`, because the runner writes
  `progress.log` into that folder and then fails its own dirty check.
  - This untracked all 124 files committed there in `42414d8`: the benchmark-v2 configs, metrics,
    verifier metadata and `MANIFEST.sha256`, besides the three state files.
  - The files themselves are unchanged on disk. On 2026-10-19 all 220 benchmark-v2 run files
    listed in the `42414d8` manifest were verified byte-identical, and the committed versions
    remain in history at `42414d8`.
  - The three state files changed only through the bridge run: `progress.log` was appended to,
    with its benchmark-v2 content an unchanged prefix; `check.json` was re-checked with identical
    digests; `rotation.json` records the bridge downloads and removals.
- **Bridge outputs** (raw answers, verification, rescore, report):
  - recorded by sha256 in `results/models_local_v2/BRIDGE_MANIFEST.sha256`;
  - the raw outputs stay untracked;
  - tag `bridge-v1`.
- **Re-tracked (2026-10-19):** the 121 benchmark-v2 files that `ed0d46f` had untracked (all files
  tracked in `42414d8` except `progress.log`, `check.json` and `rotation.json`) were force-added
  again after every hash was checked against the `42414d8` manifest.
- **Fix for future runs:** operational amendment 2 (`docs/benchmark_v2_amendment2_operational.md`)
  stops the runner from failing on its own state files.
