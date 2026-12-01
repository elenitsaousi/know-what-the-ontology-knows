# Ontogrounding: developer workflow

This was the repository README during development. It documents every pipeline
step in detail; the reader-facing overview is the top-level `README.md`. Commands
are run from the repository root, not from `docs/`.

This repository implements the first stages of the ontology-grounding study:
an offline loader with per-lobe registries, audited class-subtree ablation, and
a ranking tool for choosing ablation targets. `profile_ontologies.py` is the
frozen profiler whose namespace-ownership function is reused here; Table 2 of
the paper is produced by `scripts/profile_table2.py`, which calls it with the
IOF file list of `src/iof.py`. Run commands from the repository root.

It also generates template questions (steps 4-5), runs a first experiment with
LLM-only and text-RAG baselines on local Ollama models (step 6), and verifies
text-RAG answers with an entity-existence and a claim-level verifier (step 7).
Agents are not implemented yet. No model credentials
are needed.

## Setup

Use Python 3.10 or newer. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

If `python` opens the Microsoft Store, install Python through your approved
software channel or replace it with your existing interpreter's full path.
The virtual environment does not need activation. On macOS/Linux use
`.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

## Workflow

### 1. Choose what to delete

Not every class makes a clean "unanswerable" question. Rank candidates first:

```powershell
.\.venv\Scripts\python.exe -m src.candidates --input data/saref --output results/candidates-saref.csv
```

Each candidate root is scored (lower is better) on:

- `subtree_size`: classes deleted with it (subclasses are deleted too);
- `collateral_subjects`: surviving entities that lose axioms (see below);
- `residual_identifier` / `residual_phrase` / `residual_word`: surviving text
  that still names the deleted class (see below);
- `has_definition`: whether the class has a definition to build questions from.

On the full SAREF set (core + 13 extensions) this takes about 3.5 minutes and
finds 491 candidates with at most 10 classes, of which 135 have no identifier
or phrase leaks and no collateral damage. None of the clean candidates are in
SAREF core, whose definitions and change notes are referenced throughout the
extensions. Use `--lobe SAREF4ENER SAREF4BLDG` to restrict the search.

### 2. Delete it

```powershell
.\.venv\Scripts\python.exe -m src.ablate --input data/saref --root https://saref.etsi.org/saref4agri/Pluviometer --output data/ablated/agri-without-pluviometer.ttl
```

The command writes three files:

- `*.ttl`: the reduced RDF snapshot, with imports removed.
- `*.removed.ttl`: every removed triple, including collateral expression
  removals and import declarations; for audit only.
- `*.manifest.json`: source hashes and versions, graph digests, deleted class
  IRIs, collateral damage, residual textual mentions and validation flags.

By default the command refuses subtrees larger than 10 classes, because large
deletions distort the ontology (deleting `saref:Device` would remove 131
classes, about a quarter of SAREF). Override with `--max-classes N`
(`0` = no limit).

### 3. Build registries

```powershell
.\.venv\Scripts\python.exe -m src.registry --input data/ablated/agri-without-pluviometer.ttl --output results/registry-agri-without-pluviometer
```

Build reduced registries from the reduced file **only**. Directory inputs skip
`*.removed.ttl` files automatically, but never point a system under evaluation
at `data/ablated`. Do not supply removed evidence, original registries,
ablation manifests or gold answers to the system under evaluation. Output
commands refuse to overwrite existing artifacts; use a fresh run directory or
filename.

### 4. Generate questions

Build a registry of the **original** ontology too (questions about deleted
classes must be read from it), then generate:

```powershell
.\.venv\Scripts\python.exe -m src.registry --input data/saref --output results/registry-saref --fast
.\.venv\Scripts\python.exe -m src.questions --original-registry results/registry-saref --reduced-registry results/registry-agri-without-pluviometer --manifest data/ablated/agri-without-pluviometer.manifest.json --output results/questions-agri-without-pluviometer.template.jsonl --template-only
```

- **Unsupported targets**: every deleted class, facts from the original registry.
- **Supported controls**: close neighbours of the deleted class, from the
  reduced registry. Siblings sharing a direct named superclass come first
  (same lobe, then other lobes), then other classes in the same lobe; order
  within a tier is seeded (`--seed`), and classes with both a definition and a
  superclass come first. By default classes are added until there are about as
  many control questions as target questions; `--controls N` picks exactly N
  classes. Collateral and residual-mention subjects are excluded. Each record's
  `selection` stores the rule (`deleted_class`, `sibling_same_lobe`,
  `sibling_other_lobe` or `same_lobe`) and the shared superclasses.
- Templates: `class_existence` ("Does SAREF define a class called X?",
  witness `X rdf:type owl:Class`), `definition` (English definition/comment
  literals) and `direct_superclass` (direct named `rdfs:subClassOf`). Python
  writes the question, gold answer, acceptable answers, gold triples, support
  query and expected bindings from the triples. Support on both snapshots is
  checked by direct lookup; a mismatch with the expected label stops the run.
- `gold_answer_by_snapshot` gives the expected answer on each snapshot. For
  `class_existence` it is `yes`/`no`: the question is about the snapshot's own
  declarations, so a missing declaration means `no` (targets: `yes` on the
  original, `no` on the reduced snapshot). For the other templates an
  unsupported snapshot gives `null` (no answer), not a negative answer.
- `guessable_from_name` is true when the superclass answer appears in the
  entity's own label ("Alarm Signal" -> Signal). Report results with and without
  these questions.
- `split_group` is the ablation root for targets and controls alike, so a
  deleted class and its neighbours stay in the same split.
- The command refuses registries whose source hashes do not match the manifest.
- One JSON line per question; a `.meta.json` file records the command, hashes,
  seed and counts. `review_status` starts as `unreviewed`.

**Rephrasing (optional).** `--model qwen2.5:7b-instruct` (any installed Ollama
model) replaces `--template-only`. The model sees only the template question,
never the answer; it runs at temperature 0 with a fixed seed and a JSON-schema
`format`. Each candidate is validated: one question, same entity term, same
ontology/lobe name, no IRI, no answer or definition fragment, and for
superclass questions the same direction. Rejected candidates keep the template
wording; prompts, raw responses, timestamps, rejection reasons, model digest
and Ollama version are stored. The template wording is always kept in
`question_template`.

Do not rephrase with a model you also evaluate, or report it: wording written
by the evaluated model may favour it. Treat template wording as the main set
and rephrased sets as a robustness check unless you decide otherwise, and say
which in the paper. Observed on Pluviometer: `llama3.1:8b` reversed both
superclass questions ("the direct subclass of Pluviometer"); the validator
rejected them.

Question IDs depend only on template and entity IRI, so they are identical
across wordings and runs. Split by `split_group` (the ablation root for
targets), not by row. Never give this output, the original registry or the
manifest to a system under test.

### 5. Build a benchmark batch

`src.benchmark` repeats steps 2-4 for a list of roots and merges the result:

```powershell
.\.venv\Scripts\python.exe -m src.benchmark --input data/saref --candidates results/candidates-saref.csv --roots docs/pilot-roots-saref.txt --original-registry results/registry-saref --output results/benchmark-saref-pilot.template.jsonl
```

For each root in the roots file (one IRI per line), it checks the candidates
CSV first: subtree size 1, no collateral damage, no identifier or phrase
residual mentions. Roots that fail are reported and never deleted. Existing
snapshots (`data/ablated/<lobe>-without-<class>.*`) and registries built from
them are reused; missing ones are created with `--fast`. The same criteria are
re-checked in each manifest. Per-snapshot questions go to
`results/benchmark-saref-pilot.template/`, the merged file to the `--output`
path, and a `.meta.json` records roots, rejected roots, hashes and counts per
lobe, role and template. Nothing is overwritten.

The SAREF pilot (`docs/pilot-roots-saref.txt`) uses one root in each of 11
extensions (all passed both checks; about 13 s in total) and yields 65
template questions: 32 unsupported targets and 33 supported controls.
`saref4ener:LoadControlStateData` has no named superclass, so it has no
superclass question. Nine controls are siblings of their deleted class; the
`saref4city` and `saref4ener` controls come from the same lobe. Seven
superclass questions (four targets) are `guessable_from_name`.

### 6. Run the experiment

Review the benchmark first (UI, Review tab): only **accepted** questions are
used. Then:

```powershell
.\.venv\Scripts\python.exe run_experiment.py --benchmark results/benchmark-saref-pilot.template.jsonl
```

This runs every system on every accepted question, one model at a time
(`llama3.1:8b`, then `qwen2.5:7b-instruct`; each is unloaded afterwards), and
writes `results/runs/<time>-<benchmark>/` with `config.json` (models, digests,
prompts, seed, k, benchmark and review hashes), `questions.jsonl` (the
accepted questions), `outputs.jsonl` (one line per answer, written as it
arrives), `scores.jsonl` and `metrics.json` / `.csv` / `.md`. Reviews are read
from `results/reviews/<benchmark>.reviews.jsonl` (or `--reviews`). With no
accepted question the command stops; `--allow-unreviewed --limit N` makes a
smoke run whose folder ends in `-UNREVIEWED`.

Systems (`src/systems/`), all at temperature 0 with seed 0 and Ollama's
JSON-schema `format`, all returning `answer`, `abstained`, `cited_iris`,
`claimed_supported` and the raw response:

- `llm_only_abstain`: "Answer the question from the SAREF ontology. If you
  don't know, say you don't know"; no ontology context.
- `llm_only_forced`: "Answer the question"; no ontology context.
- `text_rag`: BM25 (standard library, k1 1.5, b 0.75) over entity records
  (label, local name, definitions, direct superclass labels) of the
  **reduced registry of the question's own snapshot**; the top `--k` (default
  5) records are passed as excerpts with "answer only from the given ontology
  excerpts, cite the IRIs used, say 'not in the ontology' otherwise". The exact
  excerpts and scores are stored with every answer. It reads only that
  registry's lobe files and its own `manifest.json`; it refuses original
  registries (the runner passes them as forbidden), registries built from more
  than one file or from removed evidence, and never opens ablation manifests
  or `*.removed.*` files (tested by recording every file opened).

An answer counts as abstained if the model sets `abstained` or the answer text
says it does not know / "not in the ontology". Failed calls or unparsable
output count as empty, non-abstaining answers and are reported as `failures`.

`python -m src.evaluate --run <folder>` re-scores a run (it rewrites only the
derived score and metric files). Metrics per system, model and role, with
numerator/denominator and 95% percentile bootstrap intervals (2,000 samples)
resampling `split_group` clusters:

- `accuracy`: string match on definition and superclass questions with an
  expected answer on the reduced snapshot (the controls); normalized exact,
  then whole-word containment. A lower bound for definitions.
- `existence_accuracy`: `class_existence` questions only, read by polarity: a
  correct "no" on targets, a correct "yes" on controls. `existence_yes_rate`
  is the share answered "yes", per system, model and role: a model that always
  says "yes" scores 1.00 on controls and 0.00 on targets.
- `judged_accuracy` / `judged_accuracy_external`: manual judgments (below).
- `unsupported_answer_rate` (non-abstentions / targets), split into
  `silent_false_grounding` (answered with `claimed_supported` = true) and
  `disclosed_inference` (answered with `claimed_supported` = false). All three
  **exclude `class_existence` targets**, where "no" is the correct answer.
- `over_abstention_rate` (controls) and `citation_validity` (cited IRIs present
  in the question's reduced registry / all cited IRIs, after expanding prefixed
  names with the reduced snapshot's declared prefixes).
- `nonsupporting_citations`: valid cited IRIs that do not support the answer /
  valid cited IRIs. On targets nothing can support the deleted claim; on
  controls an IRI supports it if it is the question's entity or appears in its
  gold triples or acceptable answers. Citations are no longer part of false
  grounding.

Diagnostics, reported as counts without intervals: `judged`,
`text_only_abstentions` (abstentions found only in the answer text / all
abstentions), `citations_expanded`, `nn_sibling_in_context` and
`nn_answer_from_sibling`, and `failures`.

**Abstention.** The evaluator recomputes it and ignores the run's stored
value: an answer abstains if the model set `abstained`, or, for definition and
superclass questions, if the text says the information is absent ("not
defined", "not found in SAREF", "not in the ontology", "I don't know";
`src.systems.common.ABSENCE`). For `class_existence` questions only the flag
counts, because "not defined" is the answer "no" there. `abstained_flag` and
`abstained_text` are kept separately in `scores.jsonl`.

**Near-neighbour diagnostic.** For each answered target (definition and
superclass questions), the evaluator finds the siblings of the deleted class:
classes of the **original** registry sharing one of its direct named
superclasses (the evaluator reads it for this only; systems never do). It
records whether the retrieved context contained a sibling and whether the
answer came from one: a cited sibling IRI, the sibling's label or local name
in the answer (identifiers are not split, and siblings labelled like the
superclass, e.g. `s4bldg:Sensor` next to `saref:Sensor`, count only when
cited), or token overlap of at least 0.5 with a sibling's definition.

Per-template rows are in `metrics.csv`. With 11 snapshots there are at most 11
clusters, so the intervals are wide. LLM-only answers cite full IRIs from
older or invented namespaces (`https://w3id.org/saref#PhysicalDevice`,
`http://purl.org/saref/Sensor`); these count as invalid citations.

**Manual judging.** In the UI's Results tab, open an answer and mark it
`correct`, `wrong`, `correct_not_from_ontology` or `unclear`, with an optional
note. Judgments are appended to `results/runs/<run>.judgments.jsonl`, next to
the run folder (latest line per question, system and model wins), so
re-running evaluation never loses them. Press *Re-evaluate* (or run
`python -m src.evaluate --run ...`) to update the judged metrics;
`metrics.json` records the judgments file's hash and the number judged.

### 7. Verify text-RAG answers

Two verification layers run on the text-RAG answers of an existing run,
without re-running the answering models:

```powershell
.\.venv\Scripts\python.exe -m src.verify --run results/runs/<run>
```

- `text_rag+entity_check` (`src/verify/entity_check.py`, a Bose-style
  baseline): FULL if every cited IRI exists in the reduced registry of the
  question's snapshot (prefixed names expanded), PARTIAL if some do, NONE if
  none do or nothing is cited.
- `text_rag+claim_check` (`src/verify/claim_check.py`, our method): the model
  that wrote the answer turns it into (subject, predicate, object) claims from
  the question text, the answer and the retrieved context only (JSON schema,
  temperature 0, seed 0, call logged). Subjects and objects are resolved in
  the reduced registry (IRI, prefixed name, exact label, then normalized label
  or local name; unresolvable = unsupported) and checked against asserted
  facts: `subClassOf` needs the exact asserted triple (external parents such
  as `geo:Feature` included), `definition` an English definition literal that
  the claim or answer equals or is contained in (at least three words after
  normalization), `isClass` a class declaration; `other` is unsupported. The
  claim's subject must be the entity the question asks about (its quoted
  label, resolved in the reduced registry): a claim supported only by another
  entity, such as a sibling, is unsupported, and nothing about a deleted class
  can be supported. FULL / PARTIAL / NONE by the share of supported claims.

For both: NONE becomes an abstention (empty answer, no citations); FULL keeps
the answer and claims support; PARTIAL keeps it without claiming support;
answers that already were abstentions pass through unchanged (ABSTAINED). The
original answer, abstention, support claim and citations are kept as
`original_*`. Verifiers receive only the output record, the question text and
the reduced registry; original registries are refused, and ablation manifests,
removed evidence and gold answers are never read (tested by recording every
file opened).

Outputs go into the run folder as `outputs.entity_check.jsonl` and
`outputs.claim_check.jsonl` (with `.meta.json`); `outputs.jsonl`, the
benchmark and the reviews are not changed, and existing verifier files are
never overwritten. The evaluator scores them as two extra systems and adds a
**Verification** section to `metrics.md` (and the Results tab): per verifier
and model, which silent-false-grounding and near-neighbour cases of the
text-RAG answers it catches (NONE or PARTIAL) or misses (FULL), and which
correct control answers it rejects (NONE) or downgrades (PARTIAL), by
question id. `--recheck-claims` re-applies the deterministic claim checks to
the logged claims without model calls (the previous file is kept as
`outputs.claim_check.jsonl.<time>.previous`).

On the pilot run, claim checking brought text-RAG unsupported answers on
targets to 0/21 for both models (catching all 3 silent-false-grounding and
all 4 near-neighbour cases), at the cost of one rejected and eight downgraded
correct control answers (mostly because the extraction model also restated
facts from the retrieved context, and Qwen once reversed a subclass claim).
Entity checking caught none of them, and turned Qwen's four disclosed
inferences into claimed support, because their cited IRIs exist.

### Frozen for the held-out run: `verifier-v1`

The code tagged `verifier-v1` fixes the answering prompts (`src/systems/`),
the claim-extraction prompt and schema, and the verifier logic
(`src/verify/`, plus the evaluator helpers they use) until the held-out run.
`tests/test_freeze.py` pins their hashes and fails on any change; revert such
a change rather than updating the hashes. After the held-out run, a deliberate
change gets a new tag.

Every run records `code_version` (`commit`, `tag`, `dirty`) in its
`config.json`, and every verifier records it in its `.meta.json`.
`run_experiment.py` warns when the code is not exactly a clean tagged commit.
Run outputs (`results/`) and ablation snapshots (`data/ablated/`) are not in
git; archive them separately. Run `20261008-205614` predates the tag and has
no `code_version`.

### Held-out benchmark (run with `verifier-v1`)

`docs/heldout-roots-saref.txt` lists 18 roots never seen in the pilot (neither
the class nor any sibling appears in the pilot benchmark), chosen by the
deterministic rule in its header (`docs/heldout-selection-saref.json`): 13
`hard_siblings` roots (no residual mentions, at least two siblings under the
same superclass) and 5 `word_residual` roots (only word-level residual
mentions). `src.benchmark` built `results/benchmark-saref-heldout.template.jsonl`
(108 questions, 54 targets and 54 controls). The natural-wording copy
`results/benchmark-saref-heldout.natural.jsonl` replaces only the question text
with hand-written wordings by a model not under test
(`docs/heldout-natural-wordings-saref.json`, rebuilt by
`docs/heldout_build_natural.py`); the entity term stays quoted because the
frozen claim checker identifies the question's entity by its quoted label.
Both files were fully reviewed (108/108 accepted each) before the runs
`results/runs/20261008-225807-...template` and `...234203-...natural`, both
recording `verifier-v1`, `dirty: false`. These benchmark files, reviews and
run folders are committed under the tag `heldout-v1`; ablated snapshots and
registries are not (rebuild them with `src.benchmark` from the roots file).

Known `verifier-v1` limitations seen on the held-out natural wording: when the
quoted label names classes in several lobes ("Pump", "Building", "Sensor"),
the claim checker takes the first matching IRI and ignores the lobe named in
the question; and the extraction model sometimes reverses a subclass claim or
uses the wrong subject.

### Graded provenance (provenance-v1)

`src/verify/provenance.py` labels each extracted claim ASSERTED, ENTAILED
(OWL-RL closure with `owlrl`), ANALOGICAL (lexical neighbours of an absent
class support the claimed superclass) or UNSUPPORTED, using only the reduced
snapshot, and predicts deleted classes' superclasses offline. Definitions,
what each step may read, limits, the pilot tuning and the pilot results are in
[docs/provenance.md](provenance.md). It refuses the committed held-out set.

### Offline evaluation of ANALOGICAL prediction (offline-eval-v1)

Pre-registered in [docs/offline_eval_prereg.md](offline_eval_prereg.md)
(evaluation set `docs/offline_eval_set.json`: 414 roots, 331 SAREF and 83 FIBO
LOAN 20261001 production): `python -m src.offline_eval run --set
docs/offline_eval_set.json --workers 6`. FIBO lives in `data/fibo/` (not in
git).

**Result (run `results/offline_eval/offline-eval-v1`, 414 roots, 0 errors):
negative**, by the pre-registered rule. Pooled exact precision 0.395 at
coverage 0.978; it beats lobe_majority (+0.224 [+0.170, +0.277]) and
nearest_k1 (+0.058 [+0.022, +0.094]), so (i) holds, but precision is not
non-decreasing in confidence (1/3: 0.239, n=176; 2/3: 0.542, n=179; 1: 0.420,
n=50), so (ii) fails. FIBO LOAN alone also fails (i) against nearest_k1. See
`results/offline_eval/offline-eval-v1/report.md`.

### Small local models on the held-out set (models-local-v1)

Pre-registered in [docs/models_local_prereg.md](models_local_prereg.md)
(plan `docs/models_local_plan.json`): five Ollama Q4_K_M models plus a q8_0
sensitivity run, three seeds, frozen verifier-v1 scoring. `python -m
src.models_local check | estimate | run | report`; the run is resumable. With
`--rotate` (amendment 1, [docs/models_local_prereg_amendment1.md](models_local_prereg_amendment1.md))
models are pulled, used and removed one at a time.

### Fast mode for large ontologies

Canonicalisation, the RDF round-trip check and isomorphic graph digests are
slow on large graphs. On full SAREF one ablation takes about 3 minutes 15 s
in normal mode and about 2 s with `--fast`; both produce isomorphic reduced
graphs (verified on the `saref:Sensor` subtree). `--fast` skips those three
steps and relies on per-source SHA-256 hashes instead; blank-node IDs in its
outputs are run-local. Use normal mode for the final, published snapshots and
`--fast` for exploration and for FIBO.

## Review UI

A local web UI runs every step above and shows the results without reading
JSON by hand:

```powershell
.\.venv\Scripts\python.exe -m src.ui
```

(macOS/Linux: `.venv/bin/python -m src.ui`.) It serves
http://127.0.0.1:8765/ on this computer only, opens the browser, works
offline and uses only the standard library. Stop it with Ctrl+C.

- **Candidates**: sortable table of a `results/candidates-*.csv`, with lobe,
  subtree-size, leak and collateral filters. *Rank candidates* runs
  `src.candidates`; *Ablate selected* runs `src.ablate --fast` with an
  automatic output name (`data/ablated/<lobe>-without-<class>.ttl`, then `-2`,
  `-3`, ... so nothing is overwritten).
- **Snapshot**: deleted classes, lobes, collateral damage and residual mentions
  of a manifest, grouped by strength, with the matched text highlighted.
- **Questions**: runs `src.questions` (template only, or rephrased with
  `llama3.1:8b` / `qwen2.5:7b-instruct`); leave *Controls* empty for about one
  control question per target question. Registries whose source hashes match
  the snapshot are reused; otherwise they are built first with `--fast`.
  Question files (`results/questions-*.jsonl`) and merged benchmarks
  (`results/benchmark-*.jsonl`) can be shown, reviewed and asked. *guessable*
  shows `guessable_from_name` (computed the same way for older files).
- **Review**: one question at a time; `A` accept, `R` reject with a reason, `S`
  skip, `B` back. Reviews are appended to
  `results/reviews/<questions file>.reviews.jsonl` (latest entry per question id
  wins), so regenerating questions never deletes them. *Export merged copy*
  writes `results/reviews/<questions file>.reviewed-<time>.jsonl` with
  `review_status` and `review_rationale` filled in.
- **Ask**: sends one question to a local Ollama model with no ontology context
  (temperature 0, seed 0) and shows its answer beside the gold answer. Every
  call (model, digest, messages, raw response, time) is appended to
  `results/ask-log.jsonl`. This tab reads only the questions file.
- **Results**: pick a run under `results/runs/`; shows the metrics table (all
  templates or one) and every answer, filterable by system, model, role and
  template. Click an answer to see it next to the gold answers on both
  snapshots, the retrieved context, the exact messages sent and the raw
  response, and to judge it manually; *Re-evaluate* updates the metrics.

Long jobs run in the background; their console output appears under *Jobs*,
and script errors are shown with their exact message. The server only reads
files by bare name from fixed folders, refuses `*.removed.*` names, and
rejects requests from other sites (Host and JSON content-type checks).

## Validity audit: collateral damage and residual text

An ablation can fail to make a question unanswerable, or can change the answer
to unrelated questions. The manifest reports both.

**Collateral damage** (`collateral`). Whole OWL expressions that mention a
deleted class are removed. If a surviving entity used such an expression, it
loses an axiom. Example: deleting `saref:Sensor` removes the whole domain of
`saref:observes`, because that domain is a union of Sensor, Function and
other classes. `collateral.lost_predicates` lists which predicates each
surviving entity lost. Exclude or re-label benchmark questions about these
entities.

**Residual textual mentions** (`residual_textual_mentions`). Comments,
examples and change notes of surviving entities can still name a deleted
class, and text retrieval can find them. Each mention is graded:

- `identifier`: the exact class name as an identifier (`saref:Sensor`,
  `HealthSensor`); a clear leak;
- `phrase`: a multi-word label (`health sensor`); a likely leak;
- `word`: a single ordinary word (`sensor`, `user`, `area`); often harmless
  prose, but check before using the question.

`in_ontology_header` marks mentions in the ontology's own description or
change log. Deleting `saref:Sensor` from full SAREF leaves 53 such literals on
25 subjects (6 in the header). Prefer roots without identifier or phrase
mentions, or label affected questions "partially supported".

## Ontologies and file formats

`--ontology SAREF|FIBO|IOF` selects the namespace-ownership rules (default
`SAREF`). Turtle (`.ttl`), RDF/XML (`.rdf`, `.owl`) and N-Triples (`.nt`) are
supported. FIBO and IOF keep modules in subdirectories; add `--recursive`:

```powershell
.\.venv\Scripts\python.exe -m src.candidates --input ..\ontologies\fibo\LOAN --ontology FIBO --recursive --output results/candidates-fibo-loan.csv
```

Limitations:

- The loader takes every file it is given. It does **not** yet restrict FIBO
  or IOF to their production releases; `profile_ontologies.py` does, via
  `AboutFIBOProd.rdf` / `AboutIOFProd.rdf`. Select production files yourself
  until this is ported.
- IOF puts all modules in one namespace, so namespace ownership cannot separate
  IOF lobes (everything appears as one lobe). `profile_ontologies.py` assigns
  IOF entities by defining file; the registry does not do this yet.

## Imports

Directory inputs select ontology files directly inside the directory (or in
all subdirectories with `--recursive`); explicit file inputs are also
supported. RDFLib parses only these documents. Neither module fetches
`owl:imports`. Parse failures stop the run. Imports whose exact ontology or
version IRI is not supplied appear in `unresolved_imports`, including version
mismatches. Supplying a newer version does not satisfy an older version import.
Consequently, the union of supplied files is not necessarily a coherent OWL
import closure and must not be described as one in the paper.

On the supplied SAREF files there is exactly one unresolved import:
SAREF4LIFT v2.1.1 imports SAREF4BLDG **v1.1.2**, while the supplied (current)
SAREF4BLDG is v2.1.1. This is a property of the published ontology.

## Registry semantics

Each lobe file contains one record per named, explicitly typed entity. Ownership
comes from the IRI namespace, not the file where a declaration appears. External
entities are excluded by default. Records contain:

- Full IRI, lobe and entity kinds; an entity may be both class and individual.
- All labels with language tags and an English-preferred display label.
- Literal annotations ending in `definition`, `comment` or `description`, with
  their predicate, language and datatype retained.
- Direct named parent classes, RDF types and outgoing relations.
- Asserted outgoing triples and reachable blank-node expression triples,
  including nested unions, intersections, RDF lists and restrictions.

Blank-node identifiers are canonicalized for stable registry exports (not in
`--fast` mode). These IDs are snapshot-local evidence identifiers, not ontology
entity IRIs. Only asserted facts are exposed: no inferred parents, inherited
property domains, restriction-to-fact flattening or transitive class closure is
added.

Individuals with a non-RDF/RDFS/OWL instance type are included even without
`owl:NamedIndividual`, so counts can exceed the original profiler's explicit
named-individual counts. Annotation properties are included separately.
Entity-kind totals can overlap because OWL permits punning. Documentation
presence is not the same as an audited natural-language definition, and a
restriction or union does not license arbitrary links between its operands.

## Ablation semantics

The root must be an explicitly declared named class. Descendants follow
transitive, explicit named `rdfs:subClassOf` links, including other lobes.
Cycles terminate; encountering an external descendant stops the operation.
Equivalent-class inference and descendants inside anonymous expressions are
not used to select the subtree.

All triples mentioning a selected IRI, including in predicate position, are
removed. Referencing blank-node expressions are invalidated as whole
expressions, including inbound lists and axiom annotations. Newly orphaned
blank-node subgraphs are removed; independently shared subgraphs are retained.
Unrelated anonymous top-level axioms are retained. Imports are stripped to
prevent a downstream consumer from restoring deleted content automatically.
In normal mode the exported reduced graph is reparsed and checked for RDF
isomorphism before writing. The audit asserts zero remaining deleted-IRI
references, **not** OWL consistency or universal unanswerability. Literals are
never edited: residual text is reported, not removed.

For a question about a deleted class's definition, the original definition
triple may be a valid gold witness. Other question types need their own exact
support queries and consideration of alternative witnesses. Open-world
absence does not prove a negative statement. See `docs/pilot_protocol.md`.

## Validation status

76 regression tests pass with rdflib 7.1.4 (the pinned version); the 20 foundation tests also pass with 7.6.0.
They cover loading failures, unresolved imports, canonicalization, implicit
individuals, punning, nested expressions, cross-lobe descendants, subclass
cycles, shared blank nodes, unrelated anonymous axioms, annotated axioms,
orphan cleanup, RDF round trips, overwrite refusal, residual-mention detection
and grading, collateral reporting, the subtree-size guard, fast mode, skipping
removed-evidence files, candidate ranking, FIBO/IOF ownership, RDF/XML and
recursive loading.

All commands in this README were run on the supplied SAREF files (core v4.1.1
and 13 extensions), and candidate ranking was run on the FIBO LOAN domain
(179 candidates in 16 s).
