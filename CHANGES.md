# Changes (2026-10-08)

Validity
- `src/ablate.py` now reports **residual textual mentions**: surviving
  comments, examples and change notes that still name a deleted class, graded
  `identifier` / `phrase` / `word`, with excerpts and an ontology-header flag.
- **Collateral damage** is reported per surviving entity with the predicates it
  lost (`collateral.lost_predicates`), e.g. `saref:observes` losing its domain.
- **Subtree-size guard**: deletions larger than 10 classes are refused unless
  `--max-classes` is raised. Lobes spanned by the deletion are recorded.
- Directory loading skips `*.removed.ttl` audit files, so removed evidence can
  never be loaded back by accident.

New tool
- `src/candidates.py` ranks every possible root by subtree size, collateral
  damage, residual mentions and presence of a definition, and writes a CSV.

Speed
- `--fast` (ablate, registry) skips canonicalisation, the round-trip check and
  isomorphic digests: full-SAREF ablation goes from ~3 min 15 s to ~2 s with an
  isomorphic result. The source digest is computed at most once per run.

Multi-ontology
- `--ontology SAREF|FIBO|IOF` selects namespace ownership; RDF/XML, OWL and
  N-Triples are loaded; `--recursive` loads module subdirectories (FIBO, IOF).
- `profile_ontologies.py` replaced by the current version (production-release
  filtering for FIBO/IOF, file-based ownership for IOF).

Tests and docs
- 9 new tests (20 total), all passing with rdflib 7.1.4 and 7.6.0.
- README rewritten around the workflow, with measured numbers; validation
  status updated (tests and all README commands have now been run).
- Pilot protocol: how to choose ablation roots.

Not done yet
- Production-release filtering and IOF file-based lobes in the loader/registry
  (they exist in `profile_ontologies.py` only).

New tool (question generator)
- `src/questions.py`: `definition` and `direct_superclass` questions with gold
  answers, witness triples and support queries written from RDF; deleted
  classes read from the original registry, controls from the reduced one;
  support on both snapshots checked by lookup; provenance hashes checked.
- Optional Ollama rephrasing (temperature 0, seed, JSON-schema output) with a
  validator and template fallback; model digest, prompts and raw responses
  recorded. `--template-only` needs no LLM.
- 4 new tests (24 total).

New tool (review UI)
- `python -m src.ui`: local standard-library web UI on 127.0.0.1:8765 with
  Candidates, Snapshot, Questions, Review and Ask tabs; pipeline steps run as
  subprocesses of the existing modules; append-only review files and export;
  Ask calls logged to `results/ask-log.jsonl`.
- 8 new endpoint tests (32 total), including review persistence and that the
  Ask path never reads removed evidence or registries.

Benchmark batch
- `src/benchmark.py` and `docs/pilot-roots-saref.txt`: 11 one-class snapshots
  (one per SAREF extension), checked before and after deletion, merged into
  `results/benchmark-saref-pilot.template.jsonl` (65 questions).
- `src/questions.py` (schema 2): `class_existence` template;
  `gold_answer_by_snapshot`; `guessable_from_name`; neighbour controls (siblings
  first, then same lobe; about one control question per target question) with
  the rule in `selection`; `split_group` = ablation root for every record;
  `--controls` now defaults to automatic.
- UI: shows merged benchmark files; automatic controls; uses the new field.
- Removed `data/ablated/agri-without-pluviometer-2.*` (byte-identical to the
  originals apart from their own paths).
- 3 new tests (35 total).

First experiment
- `src/systems/`: `llm_only` (abstain-allowed and answer-forced prompts) and
  `text_rag` (standard-library BM25 over the question's reduced registry only),
  one shared output schema, Ollama JSON-schema output, temperature 0, seed,
  model digest recorded.
- `src/evaluate.py`: accuracy, unsupported-answer, false-grounding,
  over-abstention, citation validity and failures, with counts, denominators
  and split_group-clustered bootstrap intervals.
- `run_experiment.py`: all systems x both models on accepted questions only,
  one model at a time, into `results/runs/<time>-<benchmark>/`.
- UI: Results tab.
- 7 new tests (42 total), including that text RAG opens only the reduced
  registry.

Evaluation changes before the first full run
- `class_existence` questions are excluded from the unsupported-answer and
  false-grounding rates and reported as `existence_accuracy` (correct "no" on
  targets, correct "yes" on controls); `accuracy` now covers definition and
  superclass questions only.
- Prefixed citations are expanded with the reduced snapshot's declared
  prefixes before the validity check; `citations_expanded` reports how many.
- Manual judging in the Results tab (`correct`, `wrong`,
  `correct_not_from_ontology`, `unclear`, optional note), stored append-only in
  `results/runs/<run>.judgments.jsonl`; `judged_accuracy`,
  `judged_accuracy_external` and `judged` in the metrics; Re-evaluate button.
- 2 new tests (44 total).

Scoring fixes (re-scored run 20261008-205614 without re-running models)
- Abstention is recomputed: the flag, or (definition and superclass questions)
  answer text saying the information is absent; shared detector
  `src.systems.common.ABSENCE`; `text_only_abstentions` reported. 7 Llama
  answers ("Not defined in SAREF", "not defined", ...) became abstentions.
- False grounding split into `silent_false_grounding` and
  `disclosed_inference`; valid but non-supporting citations reported as
  `nonsupporting_citations`, no longer counted as false grounding.
- `existence_yes_rate` per system, model and role.
- Near-neighbour diagnostic (`nn_sibling_in_context`, `nn_answer_from_sibling`)
  using siblings from the original registry.
- metrics.md split into main metrics and diagnostics; Results tab updated.
- 3 new tests (47 total), including the 7 real absence answers.

Verification layers
- `src/verify/entity_check.py` (cited IRIs exist in the reduced registry) and
  `src/verify/claim_check.py` (claims extracted by the answering model, resolved
  and checked against asserted facts of the reduced registry; the subject must
  be the question's entity). FULL / PARTIAL / NONE, NONE -> abstention.
- `python -m src.verify --run ...` writes `outputs.entity_check.jsonl` and
  `outputs.claim_check.jsonl` into the run folder; `--recheck-claims`
  re-applies the deterministic checks to logged claims.
- Evaluator: verifier outputs scored as extra systems; Verification section in
  metrics.md / metrics.json; Results tab shows it and each answer's verdict,
  claims and extraction call.
- `OllamaChat.request` for calls with any JSON schema.
- Applied to run 20261008-205614; one checker fix (external superclasses such
  as geo:Feature) applied with `--recheck-claims`; abstentions now drop their
  citations.
- 5 new tests (52 total).

Freeze (tag verifier-v1)
- `src/provenance.py`: commit, exact tag and dirty state recorded as
  `code_version` in each run's config.json and each verifier's .meta.json;
  `run_experiment.py` warns if the code is not a clean tagged commit.
- `tests/test_freeze.py` pins the answering prompts, the extraction prompt and
  schema, and the system and verifier code until the held-out run.
- `.gitignore` fixed (two rules were fused on one line, so results/ and *.pyc
  were not ignored).
- 3 new tests (55 total).

Held-out benchmark (tag heldout-v1)
- 18 unseen roots (13 hard_siblings, 5 word_residual), template and
  hand-written natural wordings (108 questions each), fully reviewed.
- Runs 20261008-225807 (template) and 20261008-234203 (natural) with all five
  systems x both models at verifier-v1 (dirty: false); committed with the
  benchmark files and reviews. Code unchanged since verifier-v1.

Graded provenance (tag provenance-v1)
- `src/verify/provenance.py`: ASSERTED / ENTAILED (owlrl 7.1.4 OWL-RL closure,
  cached per snapshot) / ANALOGICAL (k lexical neighbours, confidence) /
  UNSUPPORTED per claim; answer label and ranking score; `rescore`, `offline`
  (superclass prediction scored against the original ontology, reliability
  diagram) and `tune` commands; refuses held-out paths.
- k = 3, threshold = 0, tuned on the pilot only (results/provenance/tune-pilot).
- docs/provenance.md; owlrl==7.1.4 pinned (keeps rdflib at 7.1.4).
- tests/test_freeze.py pins exactly the verifier-v1 files (new modules are not
  frozen); hashes unchanged.
- 8 new tests.

Offline evaluation, pre-registered (tag offline-eval-v1)
- `src/offline_eval.py`: selection, per-root ablation + reduced registry +
  provenance-v1 `offline()` (k = 3), baselines lobe_majority / nearest_k1 /
  random_parent, pre-registered criteria, reports; parallel workers.
- `docs/offline_eval_prereg.md`, `docs/offline_eval_sources.json`,
  `docs/offline_eval_set.json` (414 roots), committed before any prediction.
- `data/fibo/` ignored by git (FIBO 20261001, repackaged without etc/).
- 7 new tests.

Small local models, pre-registered (tag models-local-v1)
- `src/models_local.py`: resumable orchestration of the frozen systems,
  verifiers and evaluator over five pinned Ollama models, three seeds and a
  q8_0 pilot sensitivity run; digest pinning, memory-fit check, runtime
  estimate, cross-model report.
- `docs/models_local_prereg.md`, `docs/models_local_plan.json`.
- 5 new tests.

Amendment 1 (tag models-local-v1.1)
- Not enough disk for all models at once: `--rotate` pulls, uses and removes
  one model at a time (never models installed before); model-by-model order;
  recorded in `docs/models_local_prereg_amendment1.md`. 1 new test.

Benchmark v2, pre-registered (tag benchmark-v2)
- `src/benchmark_v2.py`: candidates, hardness labels (frozen ANALOGICAL predictor),
  selection, build, entailment set, lobe scope names, natural-language definition gold,
  sanity checks, review export, report. 84 roots and 150 entailment questions over FIBO
  (FBC, SEC, DER, BE, IND, LOAN), SAREF and IOF; pilot 80 and held-out 572 questions per wording.
- `src/iof.py`: IOF versionIRI resolver, file-based lobes, en-US -> en retagging.
- `src/prompts_v2.py`, `src/models_local_v2.py`: prompts-v2 (ontology-parametrised prompt,
  scope-word stripping in text-RAG retrieval, generic abstention patterns) and its runner;
  H1-H3 checks. `src/run_check_v2.py`: automatic check of finished run folders.
- `src/provenance_v2.py`: provenance-v1 on benchmark-v2 held-out only, after the tag.
- `src/entailment_v2.py`, `src/analysis_v2.py`: entailment scoring, H4, sample-review kappa.
- `src/ui_v2/`: Review tab additions (root/pair decisions, wording edits, counterintuitive
  flag, sample navigation), served around the unchanged UI.
- `docs/benchmark_v2_prereg.md`, `docs/benchmark_v2_decisions.md`,
  `docs/prompts_v2_amendment.md`, `docs/provenance_v1_amendment1.md`, plans and data files.
- `data/iof/` ignored by git (IOF Release_202603, commit 0c5af08).
- 37 new tests (124 total).

benchmark-v2 operational amendment 1 (tag benchmark-v2-op1)
- `src/models_local_v2.py`: bounded registry caches in text RAG, entity check and claim check
  (verification stays one process), optional transport retries for claim extraction (off by
  default), resumption of a folder under this amendment, no download for finished models.
  Replay proof: verification outputs byte-identical on finished folders.
  `docs/benchmark_v2_amendment1_operational.md`. 4 new tests (128 total).

Benchmark v2 results (held-out run, seed 0)
- `src/report_v2.py`: the pre-registered report (H1–H4, per ontology, wording, stratum,
  guessable subset; per-model table; entailment with the FULL-only sensitivity analysis;
  failures). No model calls; graded provenance via the amendment gate on entailment questions only.
  Ambiguities in the pre-registration are stated with both readings.
- `results/report_v2/` (report, summary, graded labels); run metadata of all 20 folders
  (configs, metrics, verifier meta, logs) and `results/models_local_v2/MANIFEST.sha256` for the
  raw outputs (282 MB, not committed).

prompts-v2 bridge results (tag bridge-v1) and operational amendment 2 (tag benchmark-v2-op2)
- Bridge report and sha256 manifest of the bridge outputs; record of commits 77d83f2 and ed0d46f.
- `src/models_local_v2.py`: the dirty check ignores exactly the runner's own state files
  (progress.log, check.json, rotation.json in results/models_local_v2); `prepare` implemented with it.
  `docs/benchmark_v2_amendment2_operational.md`. 3 new tests.

GPT-5.1 run prepared (tag gpt51-prereg-v1)
- `src/models_api_v2.py`: OpenAI chat-completions client with the OllamaChat interface (same records,
  plus response id, returned model, usage, fingerprint, cost), strict structured output with the
  frozen schemas, transport-only retries (max 5 attempts), budget cap, synchronous and Batch API
  modes, one-call `check`, offline `estimate` (tiktoken o200k_base, no network), report on the
  GPT-5.1 folders alone. `docs/gpt51_plan.json`, `docs/gpt51_amendment.md`. openai 3.35.1 and
  tiktoken 0.14.0 pinned; tiktoken cache in data/tiktoken (git-ignored). 11 new tests.
