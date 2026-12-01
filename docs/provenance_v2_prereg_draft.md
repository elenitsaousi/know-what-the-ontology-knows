> **Not run (decision of 2026-10-20):** the confirmatory provenance-v2 study described below was not carried out. Its recommended rule R2 would grade the polarity-implied asked claim against the same OWL-RL closure that defines the gold labels, so the test would be circular. provenance-v2 is reported only as an exploratory, post-hoc diagnosis (`results/report_v2/report.md`, tag `exploratory-provenance-v2`).

# DRAFT: confirmatory test of provenance-v2 on fresh entailment questions

Status: **draft, 2026-10-20; not committed, not tagged, not frozen.** Written after the exploratory,
post-hoc re-scoring in `results/report_v2/report.md` (section "EXPLORATORY … provenance-v2").
Decisions marked **DECIDE** must be fixed before this becomes a pre-registration.

## 1. Why

Under the benchmark-v2 primary reading, provenance-v1 labels an answer by its weakest claim about the
subject. GPT-5.1 adds claims beyond the asked one, so provenance-v1 rejected 26/45 (template) and
27/43 (natural) of its correct "yes" answers.

provenance-v2 (`src/asked_claim.py`) grades only the asked claim. Re-scored post hoc, it did not fix
this:

| correct "yes" rejected | provenance-v1 | provenance-v2 | claim check |
|---|---|---|---|
| GPT-5.1 | 0.58 / 0.63 | 0.51 / 0.49 | 0.09 / 0.05 |
| local models, pooled | 0.08 / 0.09 | **0.58 / 0.58** | 0.35 / 0.27 |

(template / natural wording)

**Diagnosis.** In 228 of 231 v2 rejections the extracted claims never contain the asked triple
X subClassOf Y:
- the extractor writes the reasoning chain instead (X subClassOf A, A subClassOf Y), where only the
  first link is about X;
- or it writes an object that does not resolve to Y (an invented IRI, or an IRI with the label
  appended).

The test therefore hinges on how the asked claim is obtained. That is the first decision.

## 2. DECIDE: the asked-claim rule (one primary, the others secondary)

- **R1, extracted triple** (the rule as specified, `src/asked_claim.py`): the asked claim must be
  among the extracted claims.
  - Subject: X by verifier-v1 resolution.
  - Predicate: subClassOf.
  - Object: resolves to Y.
  - No match → UNSUPPORTED.
- **R2, polarity-implied asked claim:**
  - For an entailment question answered "yes" (frozen class_existence polarity parser), the
    asked claim is the question's own triple, "X" subClassOf "Y", taken from the two quoted labels.
  - It is graded by provenance-v1 `label_claim` on the reduced snapshot: ASSERTED, ENTAILED,
    ANALOGICAL or UNSUPPORTED.
  - Extracted claims are reported but never change the verdict.
  - Independent of extraction quality.
  - Definition and superclass questions keep R1.
- **R3, chain:** the asked claim holds if the extracted subClassOf claims form a chain
  X ⊑ A1 ⊑ … ⊑ Y (each link resolved by verifier-v1 resolution); the verdict is the weakest link.
  Otherwise as R1.

Recommendation: **R2 primary**, R1 and R3 secondary. R2 tests whether what the answer asserts is
grounded, which is what a trust signal for yes/no entailment questions should do. R1 measures the
extractor as much as the verifier. Choosing R2 after seeing R1 fail is itself post hoc; the
pre-registration must say so.

## 3. Fresh entailment questions

### No class used before

- **The used set U:** the union of every IRI that occurs in any earlier split:
  - files: `results/benchmark-saref-pilot.template.jsonl`, `results/benchmark-saref-heldout.{template,natural}.jsonl`, `results/benchmark-v2-{pilot,heldout}.{template,natural}.jsonl`;
  - fields: entity IRIs, split groups, acceptable-answer IRIs, gold-triple subjects and objects;
  - the deleted subtrees of all 84 benchmark-v2 roots (`docs/benchmark_v2_roots.json`);
  - every X and Y of `docs/benchmark_v2_entailment.json`.
  - Today |U| = 544. The build script records U, its sha256 and the hashes of the files it was
    computed from.
- **Rule:** no new question's X (and, under the strict rule, no Y) is in U. A sanity check fails
  loudly otherwise, and also on any overlap between new questions.
- **DECIDE: strict or X-fresh.** Usable subject classes X, with at least one positive and one
  sibling-of-ancestor negative, at the benchmark-v2 sources:

  | rule | SAREF | FIBO | IOF | total |
  |---|---|---|---|---|
  | strict: X and Y not in U | 0 | 345 | 85 | 430 |
  | X-fresh: only X not in U; Y may have occurred as an answer before | 80 | 722 | 312 | 1,114 |

  SAREF yields none under the strict rule: its ancestors at distance ≥ 2 are almost all core
  classes that earlier questions used as answers. Recommendation: **X-fresh**, with Y's earlier
  use recorded per question and a sensitivity analysis on the items whose Y is also fresh.

### Questions per subject class X

Each X gets one positive and two negatives, all asked on the original ontology with gold from its
OWL-RL closure:
- **positive:** Y⁺ an asserted ancestor at distance ≥ 2, not directly asserted, preferably not
  guessable from the label (as in benchmark v2);
- **N1, structural:** a sibling of an ancestor of X at the same depth as Y⁺, not an ancestor of X
  in the closure (as in benchmark v2);
- **N2, lexical near-miss (new, harder):** a class of the same ontology, in any lobe, whose label
  shares the head noun with Y⁺ (e.g. "… security", "… loan"), not an ancestor of X in the closure,
  not X itself and not equivalent to X. If several qualify, the one with the highest BM25 label
  similarity to Y⁺ is taken (seeded tie-break).
  - 1,052 of the 1,114 X-fresh subjects have one.

Wordings are the benchmark-v2 entailment template plus a natural wording from a fixed list of
hand-written frames shared within each X's triple. Every wording is checked by the frozen
validator and the paired-wording check.

## 4. Size and power

Observed wrong "yes" answers on benchmark-v2 negatives were few: local models pooled 5/320
(template) and 6/320 (natural), about 1.7%; GPT-5.1 none. The negatives hypothesis needs wrong
"yes" answers, not negatives.

- **Planning assumption:** a 3% wrong-yes rate on the harder negative mix (N2 is meant to raise it;
  the true rate is unknown).
- **Target:** at least 100 wrong "yes" answers in the pooled negatives analysis (3 models × 2
  wordings). That gives a standard error of about 0.045 on a paired difference in false acceptance
  with about 20% discordance, enough for a non-inferiority margin of 0.10.
  - 100 / (0.03 × 6) ≈ 556 negatives are needed.
  - Plan: **300 subject classes → 300 positives + 600 negatives = 900 questions per wording.**
- **Positives:** about 300 × 3 × 2 × (observed yes rate ≈ 0.6) ≈ 1,080 correct "yes" answers, ample
  for H-P1 and H-P2.
- **Pre-specified rule:** if fewer than 50 wrong "yes" answers occur, H-N is reported as **not
  testable**, not as holding or failing.

## 5. Models, systems, settings

- **GPT-5.1:** `gpt-5.1-2025-11-13`, reasoning effort none, temperature 0, seed 0 (as accepted at
  `check`), strict structured output, prompts-v2, `src/models_api_v2.py`. Synchronous or batch
  (**DECIDE**).
- **Two local models (DECIDE).** Proposal:
  - qwen2.5:14b-instruct-q4_K_M: most "yes" answers on entailment positives (51 and 48) and most
    wrong "yes" answers on negatives (2 and 2);
  - qwen2.5:7b-instruct: the largest entity-check inflation and 1 + 2 wrong "yes" answers.

  Gemma3 and phi4 also gave one wrong "yes" in each wording, so the choice rests on the yes rate
  and on keeping two model sizes.

  Same tags and digests as models-local-v1.1, seed 0, prompts-v2.
- **System:** text RAG only (top 5), on a single-file copy of the original source, with claim
  extraction by the answering model. The verdicts of the claim check, provenance-v1 (primary
  reading) and provenance-v2 (rule from section 2) are computed offline.
- **Scope:** entailment questions only; deletion targets and controls are not part of this study.

## 6. Hypotheses (per wording; GPT-5.1 alone, and the two local models pooled; never pooled together)

These use 95% paired bootstrap CIs (2,000 resamples) clustered by subject class X, over text-RAG
answers whose polarity is "yes":
- **H-P1:** provenance-v2 rejects fewer correct "yes" answers than provenance-v1. Holds if the
  difference (v1 − v2) has its CI entirely above 0.
- **H-P2:** provenance-v2 rejects no more correct "yes" answers than the claim check, within a
  non-inferiority margin of 0.05. Holds if the CI upper bound of (v2 − claim check) is < 0.05.
  The claim check accepts FULL or PARTIAL; "FULL only" is a sensitivity analysis.
- **H-N:** provenance-v2 accepts no more wrong "yes" answers than the claim check, within a margin
  of 0.10. Holds if the CI upper bound of (v2 − claim check) is < 0.10. Not testable with fewer
  than 50 wrong "yes" answers.
- **Descriptive:**
  - false acceptance by negative type (N1 vs N2);
  - all three verdicts by ontology;
  - extraction diagnostics: share of yes answers whose claims contain the asked triple;
  - the strict-Y sensitivity analysis.

## 7. Cost and runtime (offline estimate, no network; method of `python -m src.models_api_v2 estimate`)

- **Input tokens:** counted with tiktoken o200k_base on the text-RAG prompts built by the run code
  for the 256 benchmark-v2 entailment prompts: mean **794** tokens (GPT-5.1 was billed 738 for
  them, so the estimate is slightly high).
- **Output tokens:** from the GPT-5.1 run: 110 per entailment answer, 0 reasoning tokens, plus a 50%
  margin.
- **Claim extraction:** 71% of answers, at 824 input and 199 × 1.5 output tokens each.
- **GPT-5.1 for 1,800 questions** (900 × 2 wordings): 1,800 answer calls + about 1,280 extraction
  calls; about 2.48 M input and 0.68 M output tokens.

| mode | estimated cost |
|---|---|
| standard | **$9.89** |
| batch | **$4.95** |

- **Cap:** MAX_USD 20.
- **Local models:** no API cost. Runtime at about 8 s per answer including extraction:
  1,800 × 2 models ≈ 8 h.
- The real estimate is recomputed with `estimate` on the built question set before the
  pre-registration is frozen.

## 8. Before freezing

1. Decide the items marked DECIDE: rule (section 2), strict or X-fresh (section 3), mode and local
   models (section 5).
2. Build the questions; run the sanity checks, including the U check; review per subject class in
   the Review tab plus a 15% sample with a second annotator, as before.
3. Recompute the cost; commit and tag (`provenance-v2-prereg-v1`) before any model call.
