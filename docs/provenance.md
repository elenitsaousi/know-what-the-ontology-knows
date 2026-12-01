# Graded provenance labels (provenance-v1)

`src/verify/provenance.py` labels each claim extracted by the claim checker of
`verifier-v1` with how the **reduced snapshot** supports it. It reuses the logged
claims, so no model is called again. `verifier-v1` itself is unchanged
(`tests/test_freeze.py` still pins its files and prompts).

## Labels

For a claim `(subject, predicate, object)` about the entity the question asks
about (its quoted label, resolved in the reduced registry as in `verifier-v1`):

| Label | Definition |
|---|---|
| ASSERTED | The claim holds on asserted facts of the reduced snapshot: the `verifier-v1` lookup (`check_claim`), i.e. the exact asserted `subClassOf` triple, a matching definition literal, or a class declaration. |
| ENTAILED | Not asserted, but in the OWL-RL closure of the reduced graph: `subject rdfs:subClassOf object` (so transitive ancestry counts) or, for `isClass`, a class type. Definitions are never entailed. |
| ANALOGICAL | Only for `subClassOf` claims whose subject is absent from the reduced graph (a deleted class). The k classes of the reduced registry whose labels are lexically closest to the subject label are found; `confidence` = share of those k whose asserted or entailed ancestors include the claimed object. Needs `confidence > threshold`. The neighbour IRIs, their scores and the supporting ones are returned as evidence. |
| UNSUPPORTED | Anything else, including every claim whose subject is not the question's entity. |

If the label names several classes (e.g. "Pump" in two lobes), every reading is
tried; `verifier-v1` took only the first.

**Lexical neighbours.** BM25 (k1 1.5, b 0.75) over class labels, tokenised into
words (camel case split, a few stop words dropped) and character trigrams of
each word, so single-word labels ("Pluviometer") still find relatives
("Thermometer"). Candidates sharing the subject's head noun (last word: "bin" in
"Compost bin") rank first, then by BM25 score.

**Answer label.** The weakest label among the answer's claims about the
question's entity (ASSERTED > ENTAILED > ANALOGICAL > UNSUPPORTED); claims about
other entities (often restated from the retrieved context) do not set it. If
there is no claim about the entity, the answer is UNSUPPORTED. For ranking
(risk-coverage), the score is the label tier, then the ANALOGICAL confidence,
then a bonus if no claim about another entity is unsupported. That bonus was
added on the pilot: answers with unsupported off-topic claims were riskier
(4/11 wrong vs 3/53), and ranking without it was clearly worse (AURC 0.067 vs
0.046).

## What each step may read

| Step | Reads | Never reads |
|---|---|---|
| Labelling (`Provenance`, `rescore`) | the reduced registry's lobe files and `manifest.json`; the reduced snapshot's Turtle file (its path comes from that manifest); the closure cache `results/closures/`; the logged claims and question text of the run | original registries (refused as `forbidden`), ablation manifests, `*.removed.*` files, gold answers |
| Closure | the reduced snapshot's Turtle file; writes `results/closures/<snapshot sha256>-owlrl-<version>.json` (inferred superclasses and types only) | anything else |
| Offline prediction (`offline`) | as labelling, plus the benchmark rows for the deleted class's label and registry paths | — |
| Offline **evaluation** | the ORIGINAL registry, only after every prediction is made, to score it | — |
| `rescore` scoring of risk | the run's questions (gold answers) to mark answers right or wrong, after labelling | — |

Tests record every file opened while labelling and check it lies inside the
reduced registry, the reduced snapshot or the cache.

## Reasoner

`owlrl` 7.1.4, `OWLRL_Semantics`, with `rdfs_closure`, `axiomatic_triples` and
`datatype_axioms` off, on rdflib 7.1.4 (both pinned in `requirements.txt`; a
newer owlrl pulls rdflib 7.6, which the frozen code was not run with). The
closure of a pilot snapshot takes about 30 s (about 14.9k -> 76.8k triples) and is
cached per snapshot hash. Every closure records the reasoner and options, and
every ENTAILED label carries them as evidence.

## Limits

- **OWL-RL is incomplete for OWL 2 DL.** It is a rule set over triples: no
  reasoning by cases over unions, no complete handling of existential
  restrictions, cardinalities or complex class expressions. ENTAILED means
  "derivable by the OWL 2 RL rules", not "entailed under the direct semantics".
  An answer the label calls UNSUPPORTED may still be entailed under OWL 2 DL.
- **Lexical neighbours are a heuristic.** Label similarity is not semantic
  similarity: "Aquifer" finds "Flex offer" and "RoadSideEquipment" through
  shared character trigrams. ANALOGICAL support is evidence that a guess is
  plausible, never that the snapshot supports it; it must not be reported as
  grounding.
- **Analogical labels need the extractor's help.** A claim must have the
  absent entity as its subject. On the pilot the extraction model wrote sibling
  inferences as claims about the sibling ("VermicompostBin subClassOf
  Composter"), which are UNSUPPORTED by the subject rule, so no pilot answer was
  labelled ANALOGICAL.
- **Ten deleted classes** tuned k and the threshold. The numbers below are
  development measurements, not estimates of performance.

## Parameters (tuned on the pilot only)

`results/provenance/tune-pilot/grid.json`; rule fixed in advance of the grid,
the threshold rule after looking at the k=5 bins:

- k in {3, 5, 7, 10}: highest offline direct-superclass accuracy, then lowest
  graded AURC, then k=5. Result **k = 3** (6/10 against 5/10 for the others; one
  class).
- threshold: the smallest value in {0, 0.2, 0.4, 0.6} whose offline
  predictions above it reach direct precision >= 0.5, else 0.8. Result
  **threshold = 0** (k=3: 0.6).

## Pilot results (development data)

Run `20261008-205614` (pilot, 65 questions, text RAG with claim check, both
models), `python -m src.verify.provenance rescore`:

- **PARTIAL downgrades:** 12 answers were PARTIAL under the binary claim check
  (all controls). None becomes ENTAILED: their failing claims are about other
  entities or use the `other` predicate, and the controls ask for asserted
  facts by construction. Graded: 11 ASSERTED (the off-topic claims no longer set
  the label), 1 UNSUPPORTED (its only claim about the entity is `other`).
- **Silent false grounding and near-neighbour cases:** all 5 (3 silent, 4
  near-neighbour, 2 both) are **UNSUPPORTED**, none ANALOGICAL; see the
  extractor limit above. "ClusterLeaveReason" for Cluster Join and "Health
  Device" for Health actuator get confidence 0 from their neighbours.
- **Labels used:** answered controls 64 ASSERTED, 2 UNSUPPORTED; answered
  targets 7 UNSUPPORTED. No pilot answer was ENTAILED or ANALOGICAL.
- **Risk-coverage** (`rescore-pilot/risk_coverage.svg`): AURC binary 0.0448,
  graded 0.0456. Graded provenance does not improve ranking on the pilot
  because its extra grades never occur there.

Offline superclass prediction for the 10 pilot deleted classes with a
superclass (`offline-pilot-k3/`, reliability diagram `reliability.svg`):

| Confidence | n | Direct-superclass precision | Ancestor precision |
|---|---|---|---|
| 1/3 | 4 | 0.50 | 0.50 |
| 2/3 | 6 | 0.67 | 1.00 |

Correct: Pluviometer -> Sensor, Cluster Join -> ProcedureExecution, Compost
bin -> Composter, Regular Day Profile -> DayProfile, Alarm Signal -> Signal,
Controlling function -> Function. Wrong: Burner -> FeatureOfInterest and Health
actuator -> Device (correct ancestors, wrong direct superclass), Public
administration and Aquifer (no useful lexical relatives).

## Reproduce

```
python -m src.verify.provenance tune --run results/runs/20261008-205614-benchmark-saref-pilot.template --benchmark results/benchmark-saref-pilot.template.jsonl
python -m src.verify.provenance offline --benchmark results/benchmark-saref-pilot.template.jsonl
python -m src.verify.provenance rescore --run results/runs/20261008-205614-benchmark-saref-pilot.template
```

Outputs go to new folders under `results/provenance/` (never overwritten). The
commands refuse any path containing `heldout`: the committed held-out set
(`heldout-v1`) was used to test `verifier-v1` and is not a test of this method.
A test of provenance-v1 needs a new held-out run made at the `provenance-v1`
tag.
