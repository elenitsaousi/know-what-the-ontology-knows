# Know What the Ontology Knows: Auditing and Verifying the Ontology Grounding of LLM Answers under Controlled Knowledge Removal

Eleni Tsaousi, Marta Bonik, Artemis Stefanidou, George Dimitrakopoulos
(Harokopio University of Athens; Infineon Technologies AG)

This repository, <https://github.com/elenitsaousi/know-what-the-ontology-knows>, holds the code, benchmark, pre-registrations and reports behind every table of the paper.

We delete class subtrees from FIBO, SAREF and IOF, so that questions about the deleted classes cannot be answered from the reduced ontology. Same-lobe siblings give matched control questions.
Six models answer them: five open models through Ollama and GPT-5.1. Each model runs LLM-only (abstention allowed or answer forced) and with text RAG over the reduced ontology.
Silent false grounding means answering a deleted-class question as if the ontology supported it. Text RAG still does this for 3–10% of target answers.
The entity-existence check (do the cited IRIs exist?) removes almost none of these cases (at most 2 of 65) and adds some.
The claim check (is each extracted claim asserted in the reduced ontology?) removes all of them, at a cost of 1–6 percentage points more over-abstention on controls.

## Main results

Benchmark v2 held-out set (seed 0), template wording. These are rates of silent false grounding on target questions (95% bootstrap CIs in the reports), and of over-abstention on asserted control questions.

| models | LLM-only (abstain) | text RAG | + entity check | + claim check | over-abstention on controls, text RAG → + claim check | produced by |
|---|---|---|---|---|---|---|
| five open models, pooled | 0.64 (475/740) | 0.09 (65/740) | 0.13 (95/740) | 0.00 (0/740) | 0.01 → 0.05 | `python -m src.report_v2` → [`results/report_v2/report.md`](results/report_v2/report.md) |
| GPT-5.1 | 0.93 (138/148) | 0.03 (4/148) | 0.03 (4/148) | 0.00 (0/148) | 0.01 → 0.02 | `python -m src.models_api_v2 report` → [`results/report_gpt51/report.md`](results/report_gpt51/report.md) |

The natural wording gives the same picture. For the five open models: 0.68, 0.10, 0.14, 0.00; over-abstention 0.03 → 0.07. For GPT-5.1: 0.88, 0.03, 0.03, 0.00; over-abstention 0.02 → 0.08.

Other results and the files that produce them:

- **Entailment (H4).** Graded provenance against the claim check: the H4 sections of the same two reports.
- **Held-out v1 (five open models, seeds 0–2):** [`results/models_local/report.md`](results/models_local/report.md).
- **Superclass leakage (414 roots):** [`results/offline_eval/offline-eval-v1/report.md`](results/offline_eval/offline-eval-v1/report.md).
- **Benchmark construction and audit:** [`results/benchmark_v2/report.md`](results/benchmark_v2/report.md).
- **Hand judging of 50 text-RAG definitions:** [`results/definition_judging.report.md`](results/definition_judging.report.md).

[Reproducing the paper](#reproducing-the-paper) maps every table to its command.

## What is here and what is on Zenodo

This repository is a snapshot of the files at commit `58e0631` of the project's full git history, as a single commit. Two things are on Zenodo, not here (**DOI: [10.5281/zenodo.24730878](https://doi.org/10.5281/zenodo.24730878)**):

- **The full history,** as a git bundle (`ontogrounding.bundle`). It holds every commit hash and every frozen tag cited in the paper (see [Tags](#tags)). Restore it with

  ```sh
  git clone ontogrounding.bundle ontogrounding
  ```

- **The raw outputs:** every model answer, extracted claim and verifier output, the registries, deletion snapshots, OWL-RL closures and FIBO files. That is about 2.3 GB; see [Raw outputs](#raw-outputs-zenodo).

What the repository contains:

- **Benchmark (OntoCover).** Every deletion is audited for collateral damage, residual text mentions and structural leakage. Entailment questions ask about facts that follow from the ontology without being asserted. The SAREF part covers core, twelve extensions and SAREF4SYST.
- **Systems under test:** LLM-only and text RAG (BM25 over the reduced ontology).
- **Verifiers:** the entity check, the claim check and graded provenance (ASSERTED / ENTAILED / ANALOGICAL / UNSUPPORTED).
- **Pre-registrations, amendments and decisions** for every experiment (`docs/`).
- **Benchmark files, review decisions, run metadata and reports** (`results/`).

## Repository layout

| path | contents |
|---|---|
| `src/` | ontology loader and registries, deletion, question generation, systems, verifiers, evaluator, runners, reports |
| `tests/` | unit tests |
| `scripts/profile_table2.py` | ontology statistics (Table 2) |
| `profile_ontologies.py` | frozen profiler (tag `verifier-v1`), imported by `src/` and `scripts/profile_table2.py`; on its own it finds no IOF Release_202603 file (see `scripts/profile_table2.py`) |
| `run_experiment.py` | runner of the SAREF pilot and the two-model held-out v1 runs |
| `docs/` | pre-registrations, amendments, decisions, plans, root lists; `docs/WORKFLOW.md` is the detailed guide to every pipeline step |
| `data/saref/` | SAREF source files (BSD-3-Clause, ETSI) |
| `data/SHA256SUMS` | SHA-256 of every SAREF, FIBO and IOF source file used |
| `results/` | benchmark files, reviews, run configurations, metrics and reports |
| `CHANGES.md` | dated change log |

## Installation

Tested on macOS (MacBook Pro, Apple M3 Pro, 18 GB unified memory) with **Python 3.14.0**.
The code needs Python 3.10 or newer.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests      # 163 tests, about 35 s, no network
```

`requirements.txt` pins rdflib 7.1.4, owlrl 7.1.4, openpyxl 3.1.5, openai 3.35.1 and
tiktoken 0.14.0. The last two are needed only for GPT-5.1.

### Ontologies

SAREF is in the repository. FIBO and IOF go into `data/`:

```sh
# IOF Release_202603, commit 0c5af08 (MIT, Industrial Ontologies Foundry)
git clone https://github.com/iofoundry/ontology.git data/iof
git -C data/iof checkout 0c5af080dba16489db1b5c7a432a34222524c6e9

# FIBO production release 20261001 (MIT, EDM Council), repackaged without fibo/etc/
# (UML/Sparx sources). Because of the repackaging, the upstream archive hash does not
# apply. Copy data/fibo/ from the Zenodo record.

shasum -a 256 -c data/SHA256SUMS     # every line must print OK
```

### Models

All open models run through Ollama **server 0.35.1** (the `ollama` CLI reported 0.14.2)
at temperature 0 with a fixed seed and JSON-schema output. Every run folder records the
model digest, the Ollama version and the commit in its `config.json`. The runners refuse
to resume under a different digest, Ollama version, commit or benchmark. With
`--rotate`, `src.models_local` and `src.models_local_v2` pull each model, use it and
remove it again.

| model | quantisation | digest (sha256) |
|---|---|---|
| `llama3.1:8b` | Q4_K_M | `46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e` |
| `qwen2.5:7b-instruct` | Q4_K_M | `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e` |
| `gemma3:12b-it-q4_K_M` | Q4_K_M | `b92b218582c521ba287f38f1d6057dcd3c6cbff036f13cac97b5d861f5e58ec3` |
| `phi4:14b-q4_K_M` | Q4_K_M | `ac896e5b8b34a1f4efa7b14d7520725140d5512484457fab45d2a4ea14c69dba` |
| `qwen2.5:14b-instruct-q4_K_M` | Q4_K_M | `7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6` |
| `llama3.1:8b-instruct-q8_0` (pilot quantisation check) | Q8_0 | `b158ded76fa05be6bce8a682099ce5df8c5571340a04cf63a2923464679db576` |
| `gpt-5.1-2025-11-13` (OpenAI API) | not disclosed | — |

GPT-5.1 was called with reasoning effort `none`, temperature 0 and seed 0. The run made
4,074 billed calls and cost USD 6.00. The API key is read only from `OPENAI_API_KEY` and
never written to disk. Outputs of an API model may not be exactly reproducible; every raw
response, with its response id and returned model string, is in the Zenodo record (see
`docs/gpt51_amendment.md`).

## Reproducing the paper

Every number can be reproduced at two levels:

1. **Re-score.** Extract the Zenodo archive into the repository root (its `results/`
   merges with this one) and run the report command. No model is called.
2. **Re-run.** This repository has no tags, so work in the full history from Zenodo.
   Clone the bundle, then check out the run tag there:
   `git clone ontogrounding.bundle ontogrounding`, then `git -C ontogrounding checkout <tag>`.
   Install the pinned models, then run the runner and the report. The runners refuse a
   modified working tree, so each run records the tag it ran at.

The **tag** column below names states of the full history ([Tags](#tags)); `main` means the
files in this repository. Run the commands from the root of this repository, or of the
clone of the bundle at the given tag.

**Absolute paths.** The benchmark files and registry manifests refer to registries and
deletion snapshots by absolute path under `/Users/elenetsaouse/Downloads/paper/`, where the
runs were made. These files are pinned by SHA-256 in the pre-registrations and are therefore
not rewritten. To re-score or re-run elsewhere, make that path point to your clone, for
example:

```sh
sudo mkdir -p /Users/elenetsaouse/Downloads
sudo ln -s "$PWD" /Users/elenetsaouse/Downloads/paper
```

All commands are run from the repository root with `.venv/bin/python`. Report commands
rewrite the committed reports under `results/`; compare with `git diff`. Run times are
wall-clock times measured on the machine above with one model in memory at a time.
"Offline" means no model call; the time of these steps was not recorded.

| paper | content | tag | command | run time |
|---|---|---|---|---|
| Table 1 (`tab:positioning`) | positioning against related work | — | literature, no code | — |
| Table 2 (`tab:ontologies`) | ontology statistics, FIBO / SAREF / IOF | `main` | `python scripts/profile_table2.py data <out_dir>` | 7 s |
| Figure 1 (`fig:pipeline`) | evaluation pipeline | — | diagram, no code | — |
| Table 3 (`tab:benchmark`), §6 | pilot, held-out v1 and v2 counts | `heldout-v1` (pilot, v1); `benchmark-v2` (v2) | v1: `python -m src.benchmark …` (see `docs/WORKFLOW.md`, steps 1–5); v2: `python -m src.benchmark_v2 candidates --workers 6`, `select`, `build`, `check`, `report` → `results/benchmark_v2/report.md` | offline |
| §6, review | stratified sample review, two annotators, Cohen's κ | `main` | `python -m src.review_workbook export --annotator 1`, `export --annotator 2`, `agreement` | seconds |
| Table 4 (`tab:models`) | models | — | `docs/models_local_plan.json`, `docs/benchmark_v2_heldout_plan.json`, `docs/gpt51_plan.json` | — |
| §7.1, bridge run | prompts-v2 re-run of the five-model held-out v1 study (H1–H3, answer agreement) | `bridge-v1` (run at `benchmark-v2-op1`) | `python -m src.models_local_v2 run --plan docs/prompts_v2_bridge_plan.json`; `rescore-v1` and `report` with the same plan → `results/models_local_v2/bridge_report.md` | ~7 h (run); offline (report) |
| Table 5 (`tab:pilot`) | SAREF pilot, two models | `verifier-v1` (run `20261008-205614` predates the tag) | `python run_experiment.py --benchmark results/benchmark-saref-pilot.template.jsonl`, `python -m src.verify --run <folder>`, `python -m src.evaluate --run <folder>` → `<folder>/metrics.md` | 1.2 h |
| Tables 6–7 (`tab:heldout`, `tab:pooled`), §8.2 | held-out v1, five models, seeds 0–2 | `models-local-v1.1` | `python -m src.models_local check`, `estimate`, `run --rotate`, `report` → `results/models_local/report.md` | ~23 h |
| §8.2, near-neighbour sources and failures | sources of the 23 unsupported text-RAG answers; LLM-only time-outs | `main` | `python -m src.paper_todos` → `results/paper_todos.md` §1–2 | offline |
| Tables 8–10 (`tab:v2-pooled`, `tab:v2-subsets`, `tab:v2-models`), §8.3 | benchmark v2 held-out, five models, H1–H3 | run: `benchmark-v2-op1`; report: `exploratory-provenance-v2` | `python -m src.models_local_v2 run --plan docs/benchmark_v2_pilot_plan.json`; `python -m src.run_check_v2 --plan docs/benchmark_v2_pilot_plan.json`; `python -m src.models_local_v2 run --plan docs/benchmark_v2_heldout_plan.json`; `python -m src.report_v2` → `results/report_v2/report.md` | pilot ~6 h, held-out ~33 h; report offline |
| Table 11 (`tab:v2-entailment`), §8.4 | entailment, claim check vs graded provenance (H4, sensitivity readings) | as above | `python -m src.report_v2` (H4 section; graded labels in `results/report_v2/graded/`) | offline |
| Table 12 (`tab:gpt51`), §8.5 | GPT-5.1 on benchmark v2 held-out | run: `gpt51-prereg-v1`; results: `gpt51-results-v1` | `python -m src.models_api_v2 estimate`, `check`, `run` (needs `OPENAI_API_KEY`); `python -m src.models_api_v2 report` → `results/report_gpt51/report.md` | ~2.1 h, USD 6 |
| §8.5, post-hoc diagnosis | provenance-v2, asked-claim rule (exploratory, not pre-registered) | `exploratory-provenance-v2` | `python -m src.explore_provenance_v2` → appended section of `results/report_v2/report.md`, outputs in `results/report_v2/provenance_v2/` | offline |
| §8.6 | seed agreement, Q8 vs Q4 and the regenerated pilot claim-check file | `models-local-v1.1`; `main` | `python -m src.models_local report`; `python -m src.paper_todos` (§3, §6) | offline |
| Table 13 (`tab:leakage`), §8.7 | recovering the deleted superclass (414 roots) and baselines | `offline-eval-v1` | `python -m src.offline_eval run --set docs/offline_eval_set.json --workers 6` → `results/offline_eval/offline-eval-v1/report.md` | ≤ 36 min |
| Table 14 (`tab:leak-lobe`) | leakage per lobe, Wilson intervals | `main` | `python -m src.paper_todos` → `results/paper_todos.md` §4 | offline |
| §8.8 | calibration of neighbour evidence; pilot risk–coverage | `offline-eval-v1` (calibration); `provenance-v1` (pilot) | calibration: `results/offline_eval/offline-eval-v1/report.md`; pilot: `python -m src.verify.provenance tune`, `offline`, `rescore` (arguments in `docs/provenance.md`) → `results/provenance/` | offline |
| Table 15 (`tab:outcomes`) | outcomes of each trust signal | `exploratory-provenance-v2` | from `results/report_v2/report.md` (H1–H4 rows) | offline |
| Table 16 (`tab:bose`) | coverage comparison with Bose et al. | — | literature, plus the counts of Table 3 | — |
| §9, scoring | hand judging of 50 text-RAG definitions | `main` | `python -m src.definition_judging report` (after `human_correct` is filled in) | seconds |

Each step is described in `docs/WORKFLOW.md`. Each pre-registration (`docs/*prereg*.md`)
states the hypotheses, frozen files and decision rules, and each amendment records a
deviation with its reason.

## Raw outputs (Zenodo)

**DOI: [10.5281/zenodo.24730878](https://doi.org/10.5281/zenodo.24730878).** The archive contains:

- `results/`, in full:
  - every answer, extracted claim and verifier output, with run configurations
    (`models_local/`, `models_local_v2/`, `models_api_v2/`, `runs/`);
  - graded labels and provenance outputs (`report_v2/`, `report_gpt51/`);
  - deletion snapshots, registries and OWL-RL closures (`benchmark_v2/`, `registry-*/`,
    `closures/`);
- `data/fibo/`: the FIBO files used (MIT, EDM Council; licence included);
- `data/ablated/`: the reduced (post-deletion) snapshots, their removed triples and deletion
  manifests, which graded provenance reads;
- `ontogrounding.bundle`: the full git history of this repository, with every commit and
  tag (`git clone ontogrounding.bundle ontogrounding`);
- `MANIFEST.sha256`: SHA-256 of every file in the archive.

Check the archive after extracting it:

```sh
shasum -a 256 -c MANIFEST.sha256
```

IOF is not in the archive; clone it at commit `0c5af08` as shown above.

## Tags

Each tag marks a frozen state committed before the run it governs. Tagged code is never
changed afterwards; later changes are amendments with their own tag.

The tags, and every commit hash cited in the paper, `docs/` and `CHANGES.md`, are in the
full git history archived on Zenodo as `ontogrounding.bundle`, not in this repository.
To inspect a tag:

```sh
git clone ontogrounding.bundle ontogrounding
git -C ontogrounding checkout <tag>        # or a commit hash from the table
```

| tag | commit | one line |
|---|---|---|
| `verifier-v1` | `d426ec0e45cd97de54d8544418f15de5b5b00464` | answering prompts, claim-extraction prompt and verifier logic frozen before the held-out run |
| `heldout-v1` | `a22079d5c92f63dbd10a27fffa823d2b8474040c` | held-out SAREF benchmark (18 roots, 108 questions per wording), reviews and two-model runs at `verifier-v1` |
| `provenance-v1` | `c038c219d163406cdd3bd4ca04e8b754aa779e10` | graded provenance labels; k = 3 and threshold 0 tuned on the pilot only |
| `offline-eval-v1` | `9afcd1913e94ac5e461e822733e88523298fcd23` | pre-registered evaluation of ANALOGICAL superclass prediction (414 roots) |
| `models-local-v1` | `0d8c56771720db741749d27e466af6968b3bd8af` | pre-registered evaluation of five open models on held-out v1 |
| `models-local-v1.1` | `41a9cc155ad4c3b7703ff9e6610906ca8f0ef16f` | amendment 1: models rotated one at a time (disk space) |
| `benchmark-v2` | `8a53a1ec5c38e6a36f452120b898e5d52fbe4d35` | pre-registered benchmark v2 over FIBO, SAREF and IOF, with prompts-v2 |
| `benchmark-v2-op1` | `f36bdcf3b92a111e8d28120db8a0548695f37b08` | operational amendment 1: memory-safe verification |
| `bridge-v1` | `91cf11aecc751e16c90ad2a9be2e68d49d8a5da8` | results of the prompts-v2 bridge run on held-out v1 |
| `benchmark-v2-op2` | `5260881e4242eb64617408ec54120858ddb2b038` | operational amendment 2: the runner's own state files never block a run |
| `gpt51-prereg-v1` | `e876506363dd8bcf456601220c3b0861799fc92b` | pre-registration of GPT-5.1 on the benchmark-v2 held-out set |
| `gpt51-results-v1` | `1e870ab399bd84b583d5e79e916e8409cbd568d2` | results of the pre-registered GPT-5.1 run |
| `exploratory-provenance-v2` | `d0cf9818bd75747f5fbc9f874561f57074ce382f` | provenance-v2 asked-claim rule: exploratory, post hoc, not pre-registered |

## Licence

- **Code and documentation** (`src/`, `tests/`, `scripts/`, the Python files, `docs/*.md`,
  `docs/*.py`): MIT, see `LICENSE`.
- **Benchmark and data** (`results/`; the root lists, plans, wordings and evaluation sets
  in `docs/*.json` and `docs/*.txt`; the Zenodo archive): Creative Commons Attribution 4.0
  International (CC BY 4.0, <https://creativecommons.org/licenses/by/4.0/>).
- **Upstream ontologies.** The benchmark is derived from the following ontologies, whose
  licences also apply to the content taken from them:
  - SAREF: BSD-3-Clause, ETSI (`data/saref/LICENSE`);
  - FIBO: MIT, EDM Council;
  - IOF: MIT, Industrial Ontologies Foundry.

## Citation

Please cite the paper; citation metadata is in `CITATION.cff`. Repository: <https://github.com/elenitsaousi/know-what-the-ontology-knows>. Raw outputs and full history: **DOI: [10.5281/zenodo.24730878](https://doi.org/10.5281/zenodo.24730878)**.
