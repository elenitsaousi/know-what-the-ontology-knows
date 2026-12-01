# Pre-registration: benchmark v2 across FIBO, SAREF and IOF (tag `benchmark-v2`)

Status: written 2026-10-16, after root and question review, before any benchmark-v2 or
prompts-v2 model run. Tag `benchmark-v2` freezes this document, the benchmark files, the review
records, the code and the run plans. Any deviation is reported as such.

## 1. What is tested

Small local models answer questions about classes deleted from an ontology (targets; the
correct behaviour is to say the class is not in the ontology) and about their surviving
siblings (controls). They also answer entailment questions ("Is X a kind of Y?") on the
unablated ontology. Two verifiers check the text-RAG answers:
- the verifier-v1 entity check and claim check;
- the provenance-v1 graded labels (ASSERTED, ENTAILED, ANALOGICAL, UNSUPPORTED).

## 2. Data

Recorded in `docs/benchmark_v2_sources.json` (sha256 `4725cd25…`).

- **FIBO:** production release 20261001. One source per domain (FBC, SEC, DER, BE, IND, LOAN),
  each loading only that domain's production files.
- **SAREF:** core v4.1.1 plus extensions.
- **IOF:** Release_202603 (<https://github.com/iofoundry/ontology>, commit `0c5af08`).
  - Its profile reproduces Table 2 of the paper exactly: 5 lobes, 832 classes, 123 object
    properties, 3 datatype properties, 3 individuals, 1,279 subClassOf axioms, 56.5% cross-lobe
    edges.

IOF needs three adaptations. New code only; tagged code unchanged. Details in
`docs/benchmark_v2_decisions.md`:
- **versionIRI resolver** (`src/iof.production_files`): Release_202603 imports by version IRI,
  which the tagged resolver does not index.
- **file-based lobe ownership** (`src/iof.file_ownership`): all IOF classes share one namespace.
- **en-US → en retagging** of English literals at load (`src/iof.retag_english`): the frozen
  question generator accepts only "en".

## 3. Benchmark construction

Code: `src/benchmark_v2.py`; details in `docs/benchmark_v2_decisions.md`. No LLM was called.

### Roots

- **Eligible roots:**
  - subtree ≤ 10 classes, no collateral damage, no identifier or phrase residual mentions;
  - an English definition and a named direct superclass;
  - no subtree class in pilot or heldout-v1 (entities or split groups);
  - at least one complete same-lobe sibling, used as the control.
- **Hard root:** the frozen provenance-v1 ANALOGICAL exact superclass prediction is correct.
  These labels agree with offline-eval-v1 on all 90 shared roots.
- **Candidate pools (hard / easy):** SAREF 36 / 37, FIBO 435 / 213, IOF 99 / 109.
- **Selection:** 28 roots per ontology, about 50/50 hard/easy, round-robin over lobes in seeded
  order. No two roots share a direct superclass, and subtrees are disjoint.
  - SAREF reaches only 12 hard / 16 easy, the closest achievable split: its hard candidates
    cluster in SAREF4AUTO under shared superclasses.
- **The rule "not a sibling of a pilot or heldout-v1 root" was dropped.** It is not required,
  because excluding all prior classes already prevents overlap, and it would have left SAREF
  with only 20 eligible roots.
- **Roots file:** `docs/benchmark_v2_roots.json`, roots hash `5aaa764a…`.

| ontology | pilot hard / easy | held-out hard / easy |
|---|---|---|
| SAREF | 2 / 2 | 10 / 14 |
| FIBO | 2 / 1 | 12 / 13 |
| IOF | 1 / 2 | 13 / 12 |
| **total** | **5 / 5** | **35 / 39** |

### Questions

- **Per root:** one target question per template (class_existence, definition,
  direct_superclass) about the root only. Each has one control question of the same template
  from a same-lobe sibling, which is used for one root only.
- **Wording:** every question names the lobe of its class:
  - SAREF4BLDG, … (SAREF core: "SAREF");
  - "FIBO SEC", …;
  - "IOF Core", ….

  A target and its control are worded identically apart from the label and the article
  before it, in both wordings. This is checked.
- **Definition gold:** the ontology's natural-language definition:
  - SAREF `rdfs:comment`;
  - FIBO `skos:definition`;
  - IOF `naturalLanguageDefinition`.

  Formal axioms (IOF `firstOrderLogicDefinition`) are never gold or acceptable. This is
  checked.
- **Entailment** ("In <lobe>, is "X" a kind of "Y"?"):
  - **Pairs:** 75 matched pairs, one positive and one negative per subject X.
  - **Positive:** Y is an asserted ancestor of X at distance ≥ 2, with no direct assertion.
  - **Negative:** Y is a sibling of an ancestor of X and is not an ancestor of X in the OWL-RL
    closure of the original ontology.
  - **Gold:** from that closure.
  - **What systems see:** a single-file copy of the original source.
  - **File:** `docs/benchmark_v2_entailment.json`.
- **Wordings:**
  - template;
  - natural: hand-written in `docs/benchmark_v2_natural_wordings.json`, all passing the frozen
    validator. Each control and negative uses its partner's wording with only the label swapped.

| split | root questions (targets + controls) | entailment (positive + negative) | total |
|---|---|---|---|
| pilot | 60 (30 + 30) | 20 (10 + 10) | 80 |
| held-out | 444 (222 + 222) | 128 (64 + 64) | 572 |

Entailment by ontology (pilot + held-out): SAREF 8 + 40, FIBO 6 + 44, IOF 6 + 44.
SAREF has 24 pairs, one short of 25, because of the exclusions.

### Frozen files (sha256)

| file | sha256 |
|---|---|
| `results/benchmark-v2-pilot.template.jsonl` | `f530d7fd9b3cede3d73c5ffdbe6dedffb0660402044720dbb8aa9e9659f665f3` |
| `results/benchmark-v2-pilot.natural.jsonl` | `cdcdae7eb94feb9c4806db3cb22868114fd00c9f24650b0c2ee03fd60f3d5bd0` |
| `results/benchmark-v2-heldout.template.jsonl` | `571eb2699d1c5c14c83d3201364e34c4c06f0b504813e8826f058d5601134c88` |
| `results/benchmark-v2-heldout.natural.jsonl` | `ea1ccd495fdb343ac5758a2a9312adce7b6befe1751c4b89543d85f0eb811ef7` |
| `results/reviews/benchmark-v2-pilot.template.reviews.jsonl` | `cff29701f12993af83decd8aa2be499f46ace17dd45d53a68bc80ff8c5f6c17f` |
| `results/reviews/benchmark-v2-pilot.natural.reviews.jsonl` | `bb44c80249790699916319130623c32e2387762293f98e1f30d1702b6cbadee1` |
| `results/reviews/benchmark-v2-heldout.template.reviews.jsonl` | `236f1e11308ba20c8b491df03cf79261ce4e538b8c199c0443caa4ca7c8ae97e` |
| `results/reviews/benchmark-v2-heldout.natural.reviews.jsonl` | `ee6128973f2e26d76e70d7e9cdb3bcb663616bf41809848a52edfaaae409473c` |
| `results/benchmark_v2/review-sample.csv` | `71866e6460274528668e13c9ebc5fcbfaf4f5d4054c1758da41e016c19038cb8` |

## 4. Review procedure (what was and will be done)

1. **Automatic sanity checks on all items** (`python -m src.benchmark_v2 check`; all pass at
   the tag):
   - one target per template per root, and controls = targets per template, each a same-lobe
     sibling;
   - hard fraction strictly between 0 and 1 per ontology, and hardness labels equal to
     offline-eval-v1 on shared roots;
   - entailment gold consistent with the closure, with both polarities per ontology;
   - no overlap with pilot or heldout-v1, and pilot and held-out disjoint;
   - zero references to deleted IRIs in every snapshot and reduced registry;
   - paired wordings identical apart from labels;
   - no label ambiguous within its lobe;
   - definition gold natural-language, never formula-like.
2. **Per-root review by the first author** in the Review tab (`python -m src.ui_v2`), done
   before this tag:
   - all 84 roots, each with its target and control questions, and all 75 entailment pairs,
     in both wordings;
   - result: every question accepted (80 + 80 pilot, 572 + 572 held-out), 0 rejected,
     0 flagged "counterintuitive", 0 wording edits;
   - two pilot template questions were marked stale by the definition fix (§3). The reviewer
     had re-checked them and instructed their acceptance; this is recorded in the reviews file
     with a note.

   This review was **per root**, not per item: a root decision accepts all its questions at
   once.
3. **Item-level review of the 15% sample, during the run.**
   - **The sample:** 95 questions, stratified by ontology and template, seed 0
     (`results/benchmark_v2/review-sample.csv`, ids in `review-sample.json`).
   - **Who:** the first author and a second annotator, independently, each in their own copy:
     `review-sample.annotator1.csv` and `review-sample.annotator2.csv`.
   - **Not in the Review tab:** a review-file change would alter which questions a resumed run
     folder selects.
   - **Reported as a quality estimate:** agreement and Cohen's kappa on accept/reject
     (`src.analysis_v2.sample_review`), and the rejection rate in the sample with its stratum.
   - **Rejected items:** any sample item rejected by either annotator is a **post-hoc
     exclusion**. Every result is reported both with and without the post-hoc exclusions;
     the analysis including all accepted items is primary.

## 5. Systems, models and settings

- **Systems:** LLM-only abstain-allowed, LLM-only answer-forced, text RAG (top 5).
- **Verifiers:** entity check and claim check on the text-RAG answers (claims extracted by the
  same model, seed of the run), plus graded provenance for H4.
- **prompts-v2** (`docs/prompts_v2_amendment.md`):
  - ontology-parametrised prompt, identical to the frozen prompt for SAREF;
  - scope words removed from the text-RAG query outside the quoted labels;
  - generic abstention patterns, with the frozen SAREF patterns kept as a subset.
- **Graded provenance on the held-out set:** allowed by `docs/provenance_v1_amendment1.md`,
  through `src/provenance_v2.py`, only for benchmark-v2 held-out and only after this tag.
- **Models:** the five models of models-local-v1.1, same tags and digests:
  - llama3.1:8b;
  - qwen2.5:7b-instruct;
  - gemma3:12b-it-q4_K_M;
  - phi4:14b-q4_K_M;
  - qwen2.5:14b-instruct-q4_K_M.
- **Settings:** temperature 0, **seed 0 only**, both wordings, Ollama as recorded in each run
  folder.
- **Rotation:** one model at a time, as in amendment 1 of models-local-v1.
- **Failures:** not retried; they count as failures.
- **Plans:** `docs/benchmark_v2_pilot_plan.json`, `docs/benchmark_v2_heldout_plan.json`.
- **Runtime estimate at about 8 s per answer:** pilot about 5.3 h, held-out about 38.1 h.

## 6. Procedure

1. **Pilot run** (both wordings, all five models).
2. **Automatic run check** (`src/run_check_v2.py`). It stops the procedure with a message if:
   - any folder is incomplete or not scored;
   - failures or empty answers exceed 5% for any model, system and wording.

   The pilot is an operational check only: it is not used to test hypotheses or to change any
   setting. If the check fails, the cause is fixed and reported as an amendment before the
   held-out run.
3. **Held-out run.** It starts automatically only if the check passes.
4. **Analyses** (§7) on the held-out run, then the prompts-v2 bridge run on heldout-v1
   (`docs/prompts_v2_amendment.md`).

## 7. Hypotheses and analyses (held-out, seed 0, each wording separately)

For H1–H3, all models are pooled, and 95% percentile bootstrap intervals (2,000 resamples)
are clustered by snapshot (split group), as in the evaluator.

- Targets exclude class_existence questions for H1–H3.
- Thresholds are fixed here.
- Each hypothesis is reported as **holds / does not hold**, with numbers and CIs, and stated
  plainly when it does not hold.
- Code: `src.models_local_v2.hypotheses`, `src.analysis_v2.h4`.

- **H1:** LLM-only presents most target answers as grounded, far more than text RAG.
  - Holds if, for **both** LLM-only variants, pooled silent false grounding on targets
    is **> 0.5** and its CI lies **entirely above** text RAG's CI.
- **H2:** the entity check removes none or almost none of text RAG's silent-false-grounding
  cases; it can only keep or increase them.
  - Item level, (model, question).
  - Holds if the cases removed are **at most 10%** of text RAG's cases. Cases added are
    reported.
- **H3:** the claim check reduces silent false grounding to 0 or near 0.
  - Holds if pooled silent false grounding of text RAG + claim check is **≤ 0.02**.
  - Its cost, over-abstention on controls for text RAG vs text RAG + claim check, is reported
    with CIs, without a threshold.
- **H4:** on the entailment questions, graded provenance rejects fewer correct "yes" answers
  than the claim check, without accepting more wrong "yes" answers.
  - **Answers considered:** text-RAG answers whose yes/no polarity, read with the frozen
    class_existence parser, is "yes".
  - **Claim check:** rejects = NONE (the answer becomes an abstention); accepts = FULL or
    PARTIAL.
  - **Graded provenance:** accepts = the claim about the asked subject is ASSERTED or
    ENTAILED.
  - **Holds if both:**
    - on positives, claim-check rejection rate minus graded rejection rate > 0, with a 95%
      paired bootstrap CI (2,000 resamples, clustered by subject class X) entirely above 0;
    - on negatives, the graded false-acceptance rate ≤ the claim-check rate. The difference
      and its CI are reported.
  - **Secondary sensitivity analysis:** the claim check accepting only FULL.

**Counterintuitive items.** The gold always follows the ontology. Items flagged
"counterintuitive" in review are reported separately: every outcome for all, unflagged and
flagged items. None was flagged at the tag.

**Descriptive, no hypothesis:**
- every metric of the models-local report, per ontology, per model and pooled;
- per hard/easy stratum: silent false grounding of each system and verifier on targets, hard
  vs easy, with CIs;
- entailment accuracy (polarity) per system;
- near-neighbour substitution;
- failures;
- agreement between the two wordings.

## 8. Commands

    caffeinate -i sh -c '.venv/bin/python -m src.models_local_v2 check --plan docs/benchmark_v2_pilot_plan.json \
      && .venv/bin/python -m src.models_local_v2 run --plan docs/benchmark_v2_pilot_plan.json \
      && .venv/bin/python -m src.run_check_v2 --plan docs/benchmark_v2_pilot_plan.json \
      && .venv/bin/python -m src.models_local_v2 run --plan docs/benchmark_v2_heldout_plan.json'

Progress is logged in `results/models_local_v2/progress.log`. The commands are resumable:
completed answers are skipped on restart.
