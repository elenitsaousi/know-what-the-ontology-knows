# Benchmark v2: decisions to carry into the pre-registration

Recorded 2026-10-15, before root review and before any benchmark-v2 run. The
pre-registration (`docs/benchmark_v2_prereg.md`, hypotheses H1–H4) cites this file.

## Data

- **FIBO:** release 20261001, the same files as offline-eval-v1. One source per domain (FBC,
  SEC, DER, BE, IND, LOAN). Each source loads only that domain's production files (the files
  reachable from `AboutFIBOProd.rdf`), as offline-eval-v1 did for LOAN.
- **SAREF:** core v4.1.1 plus extensions (`data/saref`).
- **IOF:** Release_202603, <https://github.com/iofoundry/ontology>, commit `0c5af08`, shallow
  clone in `data/iof` (git-ignored).
  - The paper's Table 2 used snapshot `b5384d7`. Profiling Release_202603 with the tagged
    `profile_ontologies.profile` reproduces every Table 2 number: 5 lobes, 832 classes, 123 object
    properties, 3 datatype properties, 3 individuals, 1,279 subClassOf axioms, 56.5% cross-lobe
    edges.
  - The only difference is the file resolver; see below.

## IOF handling (new code; tagged code unchanged)

- **versionIRI resolver** (`src/iof.production_files`)
  - Release_202603 imports its modules by version IRI (`…/ontology/202603/core/Core/`), while each
    file declares an unversioned `owl:Ontology` IRI.
  - The tagged `profile_ontologies.production_files` indexes only the `owl:Ontology` IRI, so it
    finds no IOF file.
  - The resolver also indexes `owl:versionIRI`. Cached third-party copies (`cache/`, i.e. BFO)
    are not loaded, as before.
  - Result: 18 production files (biopharma 13, core 2, certification, maintenance,
    supplychain 1 each).
- **File-based lobes** (`src/iof.file_ownership`)
  - All IOF classes share one namespace (`…/ontology/construct/`), so namespace ownership puts
    834 of 835 classes in one lobe.
  - An IOF entity instead belongs to the module directory of the production file that defines it
    (declares a type and gives an `rdfs:label`), as `profile_ontologies.file_owner_map` does.
  - The owner function is swapped into the frozen modules at run time; the files are not edited.
- **en-US → en retagging** (`src/iof.retag_english`)
  - IOF tags English literals `en-US`. The frozen question generator (`src.questions.is_english`)
    accepts only `en` or no tag, so IOF would get no definition questions (204 of 251 clean IOF
    candidates).
  - Every `en-*` literal is retagged `en` in the loaded graph. Source files are unchanged, and
    the manifests keep their sha256.
  - Systems see the retagged text, which is otherwise identical.

## Root selection

The rule "not a sibling of a pilot or heldout-v1 root" was tried and dropped:

- It is not required. Excluding every pilot and heldout-v1 class and split group (targets and
  controls) already rules out overlap of roots, siblings (controls) and split groups. The
  sanity checks verify this.
- It removed 60 of 135 clean SAREF candidates, leaving 20 eligible (5 hard), too few for about
  28 roots at 50/50.
- Without it, SAREF has 73 eligible candidates (36 hard / 37 easy).

SAREF ends at 12 hard / 16 easy (target 14/14). 17 of its 36 hard candidates are in SAREF4AUTO
and mostly share a direct superclass, and two chosen roots may not share one. 12/16 is the
closest achievable split.

## Definition questions (revised 2026-10-16)

- **Gold definition:** the ontology's natural-language definition:
  - SAREF: `rdfs:comment` (as before);
  - FIBO: `skos:definition`;
  - IOF: `iof-av:naturalLanguageDefinition`.
- **Acceptable alternatives:** other natural-language definition literals, i.e. IOF
  `semiFormalNaturalLanguageDefinition` (15 questions).
- **Never used:** formal axioms (IOF `firstOrderLogicDefinition`) and formula-like text are
  never gold, never acceptable, and never in the witness triples or support query
  (`src.benchmark_v2.fix_definition`).
- **Why:** both IOF literals end in "definition", and the frozen generator took the
  alphabetically first one, so 15 of 56 IOF definition questions had the logic axiom as gold.
- **Fix applied in place** (`python -m src.benchmark_v2 fix-definitions`):
  - IDs unchanged; 2 pilot and 13 held-out questions per wording changed;
  - log in `results/benchmark_v2/definition-fix.json`;
  - existing reviews of changed questions were marked stale (re-review needed).
- **Other ontologies:** FIBO and SAREF gold definitions were already from the predicates above.
  4 SAREF comments carry a source citation or an extra explanatory paragraph (Country,
  Facility, House, Electric appliance); they are kept as the ontology's definition.
- **What systems see:** text RAG still sees all IOF definition literals (axiom, natural
  language, semi-formal). That is the ontology's own content.
- **Sanity check:** no gold or acceptable definition is formula-like (logic symbols or
  predicate-call notation), and the gold comes from the predicate above.

## Entailment questions

- **What the system sees:** questions are asked on the ORIGINAL (unablated) ontology, as a
  single-file copy of the source.
- **Gold:** the OWL-RL closure of that copy (provenance-v1 closure, frozen options).
- **Answer scoring:** yes/no polarity, read with the frozen class_existence parser
  (`src.evaluate.existence_polarity`); `src/entailment_v2.py`.
- **Acceptance rules** (confirmed 2026-10-16, consistent with the earlier held-out analysis):
  - claim check (verifier-v1): rejects = label NONE (the answer becomes an abstention);
    accepts = FULL or PARTIAL;
  - claim check, secondary sensitivity analysis: accepts = FULL only;
  - graded provenance (provenance-v1): accepts = the claim about the asked subject is ASSERTED
    or ENTAILED (the graded answer label, i.e. the weakest claim about the question's entity;
    no such claim means UNSUPPORTED).
- **Outcomes**, on text_rag answers whose polarity is "yes":
  - positives (gold yes): the rate at which a correct "yes" is rejected;
  - negatives (gold no): the rate of false acceptance of "yes".
- **Counterintuitive items:**
  - Gold always follows the ontology, even where it contradicts domain intuition (e.g. IOF
    "site recipe" is not a kind of "directive information content entity", because in IOF
    `plan specification` sits directly under `information content entity`).
  - The reviewer can flag such questions "counterintuitive" in the Review tab. Flags are per
    question id, shared by both wordings, append-only in
    `results/reviews/benchmark-v2-<split>.flags.jsonl`.
  - Every outcome is reported for all items, for unflagged items and for flagged items
    (`src/entailment_v2.outcomes`).
- **Provenance on the held-out set:** allowed by `docs/provenance_v1_amendment1.md`.
- **Who extracts the claim:** the claim check reads the first quoted term as the question's
  entity, so every wording keeps X as the first quoted term.

## Wordings

- **Scope name (revised 2026-10-16):**
  - Every question names the lobe of its class (`src.benchmark_v2.scope_name`):
    - SAREF extensions by name (SAREF4BLDG), SAREF core as "SAREF";
    - FIBO by domain ("FIBO SEC");
    - IOF by module ("IOF Core", "IOF Biopharma", "IOF Supply Chain", "IOF Maintenance",
      "IOF Certification").
  - Entailment questions name the lobe of the subject X, so both questions of a pair share it.
  - Why: the frozen generator names the ontology unless a label is ambiguous, then the lobe, so a
    target and its control could be scoped differently. heldout-v1 has this in 4 of 18 held-out
    roots and 1 of 11 pilot roots; v2 had it in 4 of 84.
  - heldout-v1 and the frozen prompts offer no form for FIBO or IOF: heldout-v1 is SAREF-only,
    and the prompts mention only SAREF.
- **Paired wordings:**
  - A target and its control (an entailment positive and its negative) are worded identically
    apart from the label(s) and the article before a label, in both wordings.
  - In the natural wording, each control (negative) uses its target's (positive's) hand-written
    wording with only the label swapped.
  - Checked by `python -m src.benchmark_v2 check`.

- **Template wording:** `results/benchmark-v2-{pilot,heldout}.template.jsonl`.
- **Natural wording:**
  - Hand-written in `docs/benchmark_v2_natural_wordings.json` (652 questions, same procedure
    and author note as heldout-v1).
  - Built by `docs/benchmark_v2_build_natural.py` into
    `results/benchmark-v2-{pilot,heldout}.natural.jsonl`.
  - Every wording passes the frozen `validate_paraphrase`, keeps the label(s) quoted exactly,
    and, for entailment, keeps X as the first quoted term and does not mention yes/no.

## Review

- **Annotator 1** (Review tab, `python -m src.ui_v2`): all 84 roots (targets and controls
  together) and all entailment pairs, plus the 95-question sample.
  - Group decisions are mirrored to the other wording.
  - Wording edits are validated and logged in `results/reviews/*.edits.jsonl`. An edit makes
    the earlier review of that question stale.
- **Annotator 2:** the same 95 questions from `results/benchmark_v2/review-sample.csv`.
  Agreement is Cohen's kappa on accept/reject.
- **What gets run:** only accepted questions (`run_experiment.select_questions`).
