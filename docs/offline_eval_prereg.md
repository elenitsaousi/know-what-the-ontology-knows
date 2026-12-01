# Pre-registration: offline evaluation of ANALOGICAL superclass prediction

Written and committed **before** any prediction is made on the evaluation set
below; the commit is tagged `offline-eval-v1`. Code: `src/offline_eval.py`
(new module) calling provenance-v1 (`src/verify/provenance.py`, unchanged
since tag `provenance-v1`). No LLM is involved.

## Frozen settings

- ANALOGICAL with **k = 3, threshold = 0** (provenance-v1 defaults, tuned on
  the pilot only; the run refuses to start if these defaults differ).
- Lexical neighbours, confidence and the closure exactly as in provenance-v1:
  BM25 over word tokens and character trigrams of class labels, shared head
  noun first; OWL-RL closure with owlrl 7.1.4 (OWLRL_Semantics, rdfs closure,
  axiomatic triples and datatype axioms off) on rdflib 7.1.4, Python 3.14.0.
- Prediction = provenance-v1 `offline()`: the most-voted direct named parent
  among the k neighbours (ties: earliest neighbour, then IRI); confidence =
  share of the k neighbours whose asserted or entailed ancestors include it.
  A root counts as predicted when confidence > 0 (the threshold).

## Evaluation set

Sources (`docs/offline_eval_sources.json`):

- **SAREF**: the 14 Turtle files in `data/saref/` (core v4.1.1 and 13
  extensions); candidates `results/candidates-saref.csv`; original registry
  `results/registry-saref` (built with `--fast`).
- **FIBO LOAN**: FIBO release 20261001 in `data/fibo/`, the release used for
  Table 2, **repackaged without `fibo/etc/`** (non-ontology UML/Sparx sources),
  so the original archive hash does not apply. `data/fibo/AboutFIBOProd.rdf`
  has `owl:versionIRI` **https://spec.edmcouncil.org/fibo/ontology/20261001/AboutFIBOProd/**
  (checked by parsing the file). Loaded: the production files reachable from
  `AboutFIBOProd.rdf` via `owl:imports` that lie in `LOAN/` (7 of 155
  production files; the other 13 `.rdf` files in `LOAN/` are not production).
  Candidates `results/candidates-fibo-loan-20261001.csv` (86 rows); only roots
  owned by the LOAN namespace are used (83). Imports into other FIBO domains are
  not loaded (39 unresolved), so ancestors outside LOAN files are invisible to
  both the predictor and the "ancestor" measure.

Selection (`python -m src.offline_eval select`), written to
`docs/offline_eval_set.json`:

1. every candidate root with `subtree_size` <= 10;
2. excluding every pilot and held-out root and every class in their split
   groups, i.e. every `split_group` and `entity_iris` value of
   `results/benchmark-saref-pilot.template.jsonl` and
   `results/benchmark-saref-heldout.template.jsonl` (58 classes, listed in
   the set file; the held-out file was read for these IRIs only), and every
   root whose deleted subtree contains one of them;
3. excluding roots without a named direct superclass in the original registry
   (nothing to score; RDF/RDFS/OWL/XSD vocabulary IRIs do not count, as in
   provenance-v1).

**Final count: 414 roots** (331 SAREF, 83 FIBO LOAN); dropped
160 (78 subtree contains a pilot or held-out class, 82 no named direct superclass).
sha256 of the root list (`sha256_roots`, checked by the run):
`3cd050e88d6a5d8ee18b36191acd660b5d3aaf9988bcee0ead4346aad577563b`.

| ontology | lobe | roots |
|---|---|---|
| FIBO | LOAN | 83 |
| SAREF | CORE | 7 |
| SAREF | SAREF4AGRI | 19 |
| SAREF | SAREF4AUTO | 36 |
| SAREF | SAREF4BLDG | 45 |
| SAREF | SAREF4CITY | 8 |
| SAREF | SAREF4EHAW | 16 |
| SAREF | SAREF4ENER | 38 |
| SAREF | SAREF4ENVI | 50 |
| SAREF | SAREF4GRID | 25 |
| SAREF | SAREF4INMA | 19 |
| SAREF | SAREF4LIFT | 19 |
| SAREF | SAREF4WATR | 31 |
| SAREF | SAREF4WEAR | 18 |

Subtree sizes: 1: 350, 2: 18, 3: 23, 4: 9, 5: 5, 6: 5, 7: 3, 9: 1.

## Procedure per root

1. Delete the root's subtree from the source with `src.ablate` (`--fast`).
2. Build a registry from the reduced snapshot only (`--fast`).
3. Predict with provenance-v1 `offline()` (k = 3) on that reduced registry and
   snapshot; nothing else is read for the prediction.
4. Score against the ORIGINAL registry, after the prediction:
   - **exact**: the prediction is one of the root's direct named superclasses;
   - **ancestor**: the prediction is a transitive asserted named superclass
     (`rdfs:subClassOf` chains in the original registry; not the OWL-RL
     closure).

Temporary snapshots, registries and closures are deleted after each root.

## Baselines (same roots, same reduced registry)

- **(a) lobe_majority**: the most frequent direct named parent among the
  classes of the root's lobe (ties: IRI order).
- **(b) nearest_k1**: provenance-v1 `offline()` with k = 1, i.e. the parent of
  the single lexically nearest class.
- **(c) random_parent**: a random class of the root's lobe that is the direct
  parent of at least one class, seeded per root (sha256 of "0|root").

## Analysis

All on **exact** precision unless stated; ancestor precision is reported
alongside. Precision of a method = correct / roots it made a prediction for.

- **(i)** ANALOGICAL precision minus baseline precision for (a) and (b):
  paired bootstrap over roots (10,000 resamples with replacement, seed 0; both
  precisions computed on the same resample), 95% percentile interval.
  **Passes if both intervals exclude 0 on the positive side.**
- **(ii)** One bin per confidence level (1/3, 2/3, 1); the smallest bin is merged
  into its smaller adjacent bin (ties: the higher-confidence neighbour) until
  every bin has n >= 30. **Passes if precision is non-decreasing across the
  bins.** If fewer than two bins remain, (ii) is not testable and counts as
  failed.
- **(iii)** Coverage: share of roots with an ANALOGICAL prediction (reported,
  no threshold).

**Primary analysis: all 414 roots pooled.** The same criteria are reported per
ontology (SAREF, FIBO LOAN) as secondary analyses. Per lobe: descriptive only
(unmerged bins with counts, reliability diagram, baseline table).

**Decision rule.** If (i) or (ii) fails on the pooled set, ANALOGICAL is
reported as a **negative result**. No parameter, selection or code change after
seeing results; any deviation is reported as such.

**Errors.** A root whose pipeline raises an error is listed and excluded from
every method alike. If more than 5% of roots fail, the run is reported as
invalid and the criteria are not interpreted.

Outputs (`results/offline_eval/<run>/`): `predictions.jsonl`, `summary.json`
(with the commit, tag, dirty flag, rdflib/owlrl/Python versions, and hashes of
this file and the set file), `report.md` (precision by bin with counts, a
baseline table and 10 random failures with labels per ontology, per-lobe
sections), and reliability diagrams (SVG). Held-out paths are refused.

## Hashes of every file loaded (sha256)

| file | sha256 |
|---|---|
| `data/saref/saref.ttl` | `28189acd8cfb49bf6b7e5709275a1162d943576f643b2cffdccfe20cc00ad701` |
| `data/saref/saref4agri.ttl` | `43ea2a978ba43d7bfac8eba1200e0606174fe99d2025005282b554a8fc331cb7` |
| `data/saref/saref4auto.ttl` | `2bb15829e3030349798d167243b3562a9d543b1db36f66cddfd7c5ad2a0037c1` |
| `data/saref/saref4bldg.ttl` | `589fdf212e82886bac714a484495e0513156d5195e5108395c2d22b3bd404d53` |
| `data/saref/saref4city.ttl` | `5fe091ffb23f96b5cc6d6c660c3e175342c1e8e73079812b1cce2a1a356e6403` |
| `data/saref/saref4ehaw.ttl` | `3844eef46ad8c29364c00a652a399a6a224ea63b61ee3b3ce3440f79a0ccfe28` |
| `data/saref/saref4ener.ttl` | `73fe1ccf93620d6125e1b178b10d481b33df3e01715838313de0268f761612da` |
| `data/saref/saref4envi.ttl` | `b8f4bdb0ec7e4c9517d563c3297994e1f7c26d4e2076617f5eb31c148251f2d8` |
| `data/saref/saref4grid.ttl` | `3e88e422947e64251746dd7e76eed068161425ed0c10d76ebbed310a07e9b1e5` |
| `data/saref/saref4inma.ttl` | `b4b07d9d492c675f3019c23a12c2cea37004d9778e11a19628afc1e175d12788` |
| `data/saref/saref4lift.ttl` | `f3cbe381269a01c1ec9e0a3695186a2aade3bb228b32ba8f943f14bdcbeacedf` |
| `data/saref/saref4syst.ttl` | `0d0eb1913b500842c37d4ceb368bd4aac3b2e6baaeac2e222657c420ecf42245` |
| `data/saref/saref4watr.ttl` | `964044e750d829e118c9e9f25e19c4e6d152b89df912c3d4260db470ff1ec514` |
| `data/saref/saref4wear.ttl` | `6b47cc9d375220ce0850f288ff429b681972cbb91ef0dcc79be095b260a42b45` |
| `data/fibo/LOAN/LoansGeneral/Loans.rdf` | `87024035dac38303e21738879202d87f0f37c1347a16119f9ec2b4e37e124f05` |
| `data/fibo/LOAN/LoansSpecific/CardAccounts.rdf` | `09de725fc7569dfcbde5e5bbf024727bb7db6380ef9d22206bea153994c71938` |
| `data/fibo/LOAN/LoansSpecific/CommercialLoans.rdf` | `f1368c816d6ba3e7a5b4d6e94fd76bd66df314ebe741adb7eecfc5ebbc0bcb52` |
| `data/fibo/LOAN/LoansSpecific/ConsumerLoans.rdf` | `ed1bc2753636b9797e2b329147b236d69f20e0e7aa34cae2db7716a8892a9460` |
| `data/fibo/LOAN/LoansSpecific/GreenLoans.rdf` | `510fa81ba4e12ce737e8b81c9bc43b61cf33cda44d0cbc7fac588bfd3e6e254a` |
| `data/fibo/LOAN/LoansSpecific/StudentLoans.rdf` | `2e988d8c097169157129178fe629acf566582bdb86b1cca02980abc08f3ae38d` |
| `data/fibo/LOAN/RealEstateLoans/Mortgages.rdf` | `4d40e80c9add98aee948d11fd06f84f26f5bea2f228619b05adea1073bfa9634` |

Auxiliary inputs:

| file | sha256 |
|---|---|
| `results/candidates-saref.csv` | `49b9e8fa48ebb682ab4fa761b7a4be5a4fdfc744c8e553892416e06786c33657` |
| `results/candidates-fibo-loan-20261001.csv` | `02f7e98e09fefcc0d666a54388a525998f114d31012b212674e4f014e10074ac` |
| `results/registry-saref/manifest.json` | `1ea9cc72141d69bfc4fc8adee78a0c7872b8803a4f71387c1ed709c894316e56` |
| `results/registry-fibo-loan-20261001/manifest.json` | `b5512bc405c14ef01bfc03d773700d868e15cac27d700899545bfa54a63a71a4` |
| `docs/offline_eval_sources.json` | `11bfd10dfebd58de44d4ac787e61ca2ee4dfe8c2f03be3bbdd88ac3593196ac4` |
| `data/fibo/AboutFIBOProd.rdf` | `91e3957aa2f3b5c82121ead716a784468a4d3f15ea32b9eadfe146dddd8df92c` |

The set file `docs/offline_eval_set.json` is committed with this document; its
hash is recorded in each run's `summary.json`.
