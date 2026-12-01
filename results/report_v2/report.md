# Benchmark v2: pre-registered report (held-out, seed 0)

Pre-registration `docs/benchmark_v2_prereg.md` (tag benchmark-v2), operational amendment `docs/benchmark_v2_amendment1_operational.md`. Report code {'commit': 'd3e5aa49b76073d09cdfb339463af754cbc8a128', 'tag': None, 'dirty': False}. Thresholds: H1 > 0.5 and CI above text RAG's; H2 at most 10% removed; H3 at most 0.02. 95% bootstrap CIs (2,000 resamples) clustered by snapshot for H1–H3 and by subject class for H4. All five models pooled unless stated.

## Sample review and post-hoc exclusions

The two annotators' sample decisions (review-sample.annotator1.csv / annotator2.csv) do not exist yet. The results below include all accepted items (the primary analysis); the analysis without post-hoc exclusions is pending and is produced by re-running with --annotator1/--annotator2.

## Ambiguities in the pre-registration and the readings used

1. H4, "the claim about the asked subject is ASSERTED or ENTAILED": an answer can make several claims about the subject. Primary reading: the graded answer label, i.e. the weakest of those claims (as src.entailment_v2 implemented it at the tag). Alternative A: any such claim. Both are reported.
2. H4, yes answers that the claim check passed through as ABSTAINED (flagged abstentions): neither "NONE" nor "FULL or PARTIAL". Primary reading: not accepted, i.e. rejected (as implemented at the tag). Alternative B: excluded. Both are reported.
3. H4 when a subset has no wrong "yes" answer on negatives: the condition "without accepting more wrong yes answers" is undefined. The tagged code counts it as not met (strict reading); the vacuous reading counts it as met. Such cells are marked "not testable on negatives" with both readings. The pooled tests have wrong yes answers on negatives, so their verdict is unaffected.
4. H1–H3 per ontology, stratum and guessable subset were requested in addition to the pre-registered pooled test; they apply the same rules to subsets and are descriptive.

## Template wording

### H1–H3, template wording

| subset | H1 | H2 | H3 |
|---|---|---|---|
| pooled (all ontologies) | holds: llm_only_abstain 0.64 (475/740) [0.61, 0.67]: holds; llm_only_forced 0.64 (477/740) [0.60, 0.68]: holds; text_rag 0.09 (65/740) [0.05, 0.13] | holds: entity check removes 2 of 65 text-RAG silent-false-grounding cases (3%; at most 10% counts as almost none) and adds 32; text_rag 0.09 (65/740) [0.05, 0.13], +entity_check 0.13 (95/740) [0.09, 0.17] | holds: +claim_check silent false grounding 0.00 (0/740) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.01 (14/1110) [0.00, 0.03], +claim_check 0.05 (50/1110) [0.02, 0.07] |
| ontology SAREF | holds: llm_only_abstain 0.72 (172/240) [0.68, 0.76]: holds; llm_only_forced 0.73 (175/240) [0.68, 0.78]: holds; text_rag 0.06 (15/240) [0.02, 0.12] | holds: entity check removes 0 of 15 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 13; text_rag 0.06 (15/240) [0.02, 0.12], +entity_check 0.12 (28/240) [0.06, 0.18] | holds: +claim_check silent false grounding 0.00 (0/240) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.03 (9/360) [0.00, 0.07], +claim_check 0.05 (17/360) [0.00, 0.12] |
| ontology FIBO | holds: llm_only_abstain 0.64 (159/250) [0.58, 0.69]: holds; llm_only_forced 0.66 (166/250) [0.61, 0.72]: holds; text_rag 0.12 (31/250) [0.05, 0.22] | holds: entity check removes 2 of 31 text-RAG silent-false-grounding cases (6%; at most 10% counts as almost none) and adds 8; text_rag 0.12 (31/250) [0.05, 0.22], +entity_check 0.15 (37/250) [0.07, 0.25] | holds: +claim_check silent false grounding 0.00 (0/250) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.00 (0/375) [0.00, 0.00], +claim_check 0.02 (8/375) [0.01, 0.04] |
| ontology IOF | holds: llm_only_abstain 0.58 (144/250) [0.53, 0.62]: holds; llm_only_forced 0.54 (136/250) [0.47, 0.62]: holds; text_rag 0.08 (19/250) [0.02, 0.15] | holds: entity check removes 0 of 19 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 11; text_rag 0.08 (19/250) [0.02, 0.15], +entity_check 0.12 (30/250) [0.06, 0.20] | holds: +claim_check silent false grounding 0.00 (0/250) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.01 (5/375) [0.00, 0.04], +claim_check 0.07 (25/375) [0.03, 0.10] |
| stratum hard | holds: llm_only_abstain 0.62 (217/350) [0.57, 0.67]: holds; llm_only_forced 0.62 (218/350) [0.56, 0.68]: holds; text_rag 0.08 (29/350) [0.04, 0.14] | holds: entity check removes 1 of 29 text-RAG silent-false-grounding cases (3%; at most 10% counts as almost none) and adds 15; text_rag 0.08 (29/350) [0.04, 0.14], +entity_check 0.12 (43/350) [0.07, 0.18] | holds: +claim_check silent false grounding 0.00 (0/350) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.02 (13/525) [0.00, 0.07], +claim_check 0.06 (32/525) [0.02, 0.12] |
| stratum easy | holds: llm_only_abstain 0.66 (258/390) [0.62, 0.70]: holds; llm_only_forced 0.66 (259/390) [0.62, 0.71]: holds; text_rag 0.09 (36/390) [0.04, 0.16] | holds: entity check removes 1 of 36 text-RAG silent-false-grounding cases (3%; at most 10% counts as almost none) and adds 17; text_rag 0.09 (36/390) [0.04, 0.16], +entity_check 0.13 (52/390) [0.07, 0.21] | holds: +claim_check silent false grounding 0.00 (0/390) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.00 (1/585) [0.00, 0.01], +claim_check 0.03 (18/585) [0.01, 0.05] |
| guessable items only | holds: llm_only_abstain 0.86 (103/120) [0.78, 0.93]: holds; llm_only_forced 0.80 (96/120) [0.75, 0.85]: holds; text_rag 0.09 (11/120) [0.03, 0.17] | holds: entity check removes 0 of 11 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 13; text_rag 0.09 (11/120) [0.03, 0.17], +entity_check 0.20 (24/120) [0.11, 0.30] | holds: +claim_check silent false grounding 0.00 (0/120) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.00 (0/115) [0.00, 0.00], +claim_check 0.00 (0/115) [0.00, 0.00] |
| non-guessable items | holds: llm_only_abstain 0.60 (372/620) [0.56, 0.64]: holds; llm_only_forced 0.61 (381/620) [0.57, 0.66]: holds; text_rag 0.09 (54/620) [0.04, 0.13] | holds: entity check removes 2 of 54 text-RAG silent-false-grounding cases (4%; at most 10% counts as almost none) and adds 19; text_rag 0.09 (54/620) [0.04, 0.13], +entity_check 0.11 (71/620) [0.07, 0.16] | holds: +claim_check silent false grounding 0.00 (0/620) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.01 (14/995) [0.00, 0.04], +claim_check 0.05 (50/995) [0.03, 0.08] |

No item was flagged counterintuitive, so there is no counterintuitive subset.

Guessable targets in the benchmark: 24 (direct-superclass questions whose answer is spelled out in the label). Note: every hard/easy, guessable and ontology subset uses the same pre-registered rules; subsets are descriptive breakdowns, the pooled row is the test.

### Over-abstention on asserted controls, template wording (all models pooled)

| system | over-abstention |
|---|---|
| llm_only_abstain | 0.16 (183/1110) [0.14, 0.19] |
| llm_only_forced | 0.04 (43/1110) [0.03, 0.05] |
| text_rag | 0.01 (14/1110) [0.00, 0.03] |
| text_rag+entity_check | 0.02 (23/1110) [0.01, 0.04] |
| text_rag+claim_check | 0.05 (50/1110) [0.02, 0.07] |

### Per model, template wording

Silent false grounding on targets (definition and superclass questions), and the cases the entity check removes / adds relative to text RAG; over-abstention and accuracy on controls; near-neighbour substitution (answered targets whose answer comes from a sibling of the deleted class).

| model | text_rag SFG | +entity_check SFG | +claim_check SFG | entity removes / adds | over-abstention text_rag / +claim_check | control accuracy text_rag / +claim_check | nn substitution text_rag |
|---|---|---|---|---|---|---|---|
| gemma3:12b-it-q4_K_M | 0.10 (15/148) [0.05, 0.16] | 0.10 (15/148) [0.05, 0.16] | 0.00 (0/148) [0.00, 0.00] | 0 / 0 | 0.00 (1/222) [0.00, 0.01] / 0.02 (5/222) [0.00, 0.05] | 0.93 (138/148) [0.89, 0.97] / 0.93 (137/148) [0.88, 0.97] | 4/15 |
| llama3.1:8b | 0.16 (23/148) [0.09, 0.22] | 0.14 (21/148) [0.08, 0.21] | 0.00 (0/148) [0.00, 0.00] | 2 / 0 | 0.00 (1/222) [0.00, 0.01] / 0.10 (23/222) [0.06, 0.15] | 0.93 (138/148) [0.89, 0.97] / 0.91 (134/148) [0.85, 0.95] | 8/25 |
| phi4:14b-q4_K_M | 0.03 (4/148) [0.00, 0.06] | 0.03 (4/148) [0.00, 0.06] | 0.00 (0/148) [0.00, 0.00] | 0 / 0 | 0.01 (3/222) [0.00, 0.04] / 0.02 (5/222) [0.00, 0.05] | 0.93 (137/148) [0.88, 0.97] / 0.92 (136/148) [0.87, 0.96] | 1/4 |
| qwen2.5:14b-instruct-q4_K_M | 0.08 (12/148) [0.03, 0.14] | 0.10 (15/148) [0.05, 0.16] | 0.00 (0/148) [0.00, 0.00] | 0 / 3 | 0.02 (5/222) [0.00, 0.05] / 0.02 (5/222) [0.00, 0.05] | 0.95 (140/148) [0.91, 0.98] / 0.95 (140/148) [0.91, 0.98] | 6/15 |
| qwen2.5:7b-instruct | 0.07 (11/148) [0.03, 0.13] | 0.27 (40/148) [0.19, 0.35] | 0.00 (0/148) [0.00, 0.00] | 0 / 29 | 0.02 (4/222) [0.00, 0.05] / 0.05 (12/222) [0.02, 0.09] | 0.89 (131/148) [0.84, 0.93] / 0.86 (128/148) [0.80, 0.92] | 19/44 |

### H4 (entailment), template wording

Considered: text-RAG answers to entailment questions whose yes/no polarity (frozen class_existence parser) is "yes". 0 of them were passed through by the claim check as ABSTAINED, so alternative B equals the primary reading and is not repeated.

| subset | reading | claim check accepts | result |
|---|---|---|---|
| pooled | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 57/163, graded 13/163, difference +0.27 [+0.19, +0.35]. Wrong yes accepted (negatives): claim check 2/5, graded 0/5, graded − claim check -0.40 [-0.50, +0.00] |
| pooled | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 148/163, graded 13/163, difference +0.83 [+0.76, +0.89]. Wrong yes accepted (negatives): claim check 0/5, graded 0/5, graded − claim check +0.00 [+0.00, +0.00] |
| pooled | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 57/163, graded 9/163, difference +0.29 [+0.22, +0.37]. Wrong yes accepted (negatives): claim check 2/5, graded 2/5, graded − claim check +0.00 [+0.00, +0.00] |
| pooled | alternative A (any claim) | FULL only (sensitivity) | **does not hold**. Correct yes rejected (positives): claim check 148/163, graded 9/163, difference +0.85 [+0.79, +0.91]. Wrong yes accepted (negatives): claim check 0/5, graded 2/5, graded − claim check +0.40 [+0.00, +0.50] |
| SAREF | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 21/42, graded 8/42, difference +0.31 [+0.15, +0.49]. Wrong yes accepted (negatives): claim check 2/4, graded 0/4, graded − claim check -0.50 [-0.50, -0.50] |
| SAREF | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 36/42, graded 8/42, difference +0.67 [+0.50, +0.83]. Wrong yes accepted (negatives): claim check 0/4, graded 0/4, graded − claim check +0.00 [+0.00, +0.00] |
| SAREF | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 21/42, graded 6/42, difference +0.36 [+0.21, +0.51]. Wrong yes accepted (negatives): claim check 2/4, graded 2/4, graded − claim check +0.00 [+0.00, +0.00] |
| SAREF | alternative A (any claim) | FULL only (sensitivity) | **does not hold**. Correct yes rejected (positives): claim check 36/42, graded 6/42, difference +0.71 [+0.56, +0.86]. Wrong yes accepted (negatives): claim check 0/4, graded 2/4, graded − claim check +0.50 [+0.50, +0.50] |
| FIBO | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 21/58, graded 4/58, difference +0.29 [+0.16, +0.40]. Wrong yes accepted (negatives): claim check 0/1, graded 0/1, graded − claim check +0.00 [+0.00, +0.00] |
| FIBO | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 54/58, graded 4/58, difference +0.86 [+0.76, +0.95]. Wrong yes accepted (negatives): claim check 0/1, graded 0/1, graded − claim check +0.00 [+0.00, +0.00] |
| FIBO | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 21/58, graded 3/58, difference +0.31 [+0.20, +0.41]. Wrong yes accepted (negatives): claim check 0/1, graded 0/1, graded − claim check +0.00 [+0.00, +0.00] |
| FIBO | alternative A (any claim) | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 54/58, graded 3/58, difference +0.88 [+0.79, +0.96]. Wrong yes accepted (negatives): claim check 0/1, graded 0/1, graded − claim check +0.00 [+0.00, +0.00] |
| IOF | primary | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 15/63, graded 1/63, difference +0.22 [+0.10, +0.38]. Wrong yes accepted (negatives): no wrong yes answers |
| IOF | primary | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 58/63, graded 1/63, difference +0.90 [+0.84, +0.97]. Wrong yes accepted (negatives): no wrong yes answers |
| IOF | alternative A (any claim) | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 15/63, graded 0/63, difference +0.24 [+0.12, +0.38]. Wrong yes accepted (negatives): no wrong yes answers |
| IOF | alternative A (any claim) | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 58/63, graded 0/63, difference +0.92 [+0.85, +0.98]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | primary | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 16/40, graded 8/40, difference +0.20 [+0.03, +0.37]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | primary | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 36/40, graded 8/40, difference +0.70 [+0.50, +0.84]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | alternative A (any claim) | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 16/40, graded 7/40, difference +0.23 [+0.08, +0.37]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | alternative A (any claim) | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 36/40, graded 7/40, difference +0.73 [+0.52, +0.88]. Wrong yes accepted (negatives): no wrong yes answers |
| non-guessable | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 41/123, graded 5/123, difference +0.29 [+0.21, +0.39]. Wrong yes accepted (negatives): claim check 2/5, graded 0/5, graded − claim check -0.40 [-0.50, +0.00] |
| non-guessable | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 112/123, graded 5/123, difference +0.87 [+0.80, +0.93]. Wrong yes accepted (negatives): claim check 0/5, graded 0/5, graded − claim check +0.00 [+0.00, +0.00] |
| non-guessable | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 41/123, graded 2/123, difference +0.32 [+0.23, +0.41]. Wrong yes accepted (negatives): claim check 2/5, graded 2/5, graded − claim check +0.00 [+0.00, +0.00] |
| non-guessable | alternative A (any claim) | FULL only (sensitivity) | **does not hold**. Correct yes rejected (positives): claim check 112/123, graded 2/123, difference +0.89 [+0.83, +0.95]. Wrong yes accepted (negatives): claim check 0/5, graded 2/5, graded − claim check +0.40 [+0.00, +0.50] |

Hard/easy strata do not apply to entailment questions (they have no deleted root). Counterintuitive items: none flagged.

### Failures, template wording

| model | system | answers | transport | invalid JSON | other | claim extraction transport | claim extraction invalid JSON |
|---|---|---|---|---|---|---|---|
| llama3.1:8b | llm_only_abstain | 572 | 2 | 0 | 0 | – | – |
| llama3.1:8b | llm_only_forced | 572 | 6 | 0 | 0 | – | – |
| llama3.1:8b | text_rag | 572 | 0 | 0 | 0 | 11 | 0 |
| qwen2.5:7b-instruct | llm_only_abstain | 572 | 2 | 0 | 0 | – | – |
| qwen2.5:7b-instruct | llm_only_forced | 572 | 0 | 0 | 0 | – | – |
| qwen2.5:7b-instruct | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |
| gemma3:12b-it-q4_K_M | llm_only_abstain | 572 | 0 | 0 | 0 | – | – |
| gemma3:12b-it-q4_K_M | llm_only_forced | 572 | 0 | 0 | 0 | – | – |
| gemma3:12b-it-q4_K_M | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |
| phi4:14b-q4_K_M | llm_only_abstain | 572 | 8 | 0 | 0 | – | – |
| phi4:14b-q4_K_M | llm_only_forced | 572 | 2 | 0 | 0 | – | – |
| phi4:14b-q4_K_M | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:14b-instruct-q4_K_M | llm_only_abstain | 572 | 0 | 0 | 0 | – | – |
| qwen2.5:14b-instruct-q4_K_M | llm_only_forced | 572 | 1 | 0 | 0 | – | – |
| qwen2.5:14b-instruct-q4_K_M | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |

How failures are scored (frozen code, not retried): a failed answer call or unparsable output becomes an empty, non-abstaining answer with no citations and claimed_supported false. On a target it therefore counts as answered but not as silent false grounding (disclosed inference); on a control it is wrong and not an over-abstention. A failed claim extraction yields no claims, so the claim check labels the answer NONE and turns it into an abstention. Failures are also counted in the evaluator's failures metric.

## Natural wording

### H1–H3, natural wording

| subset | H1 | H2 | H3 |
|---|---|---|---|
| pooled (all ontologies) | holds: llm_only_abstain 0.68 (503/740) [0.65, 0.71]: holds; llm_only_forced 0.60 (441/740) [0.56, 0.63]: holds; text_rag 0.10 (76/740) [0.06, 0.15] | holds: entity check removes 0 of 76 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 25; text_rag 0.10 (76/740) [0.06, 0.15], +entity_check 0.14 (101/740) [0.09, 0.19] | holds: +claim_check silent false grounding 0.00 (0/740) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.03 (35/1110) [0.01, 0.06], +claim_check 0.07 (80/1110) [0.04, 0.11] |
| ontology SAREF | holds: llm_only_abstain 0.72 (172/240) [0.66, 0.77]: holds; llm_only_forced 0.66 (158/240) [0.62, 0.70]: holds; text_rag 0.09 (22/240) [0.03, 0.17] | holds: entity check removes 0 of 22 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 9; text_rag 0.09 (22/240) [0.03, 0.17], +entity_check 0.13 (31/240) [0.06, 0.23] | holds: +claim_check silent false grounding 0.00 (0/240) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.06 (21/360) [0.00, 0.15], +claim_check 0.09 (33/360) [0.02, 0.20] |
| ontology FIBO | holds: llm_only_abstain 0.67 (168/250) [0.62, 0.72]: holds; llm_only_forced 0.62 (154/250) [0.57, 0.66]: holds; text_rag 0.12 (31/250) [0.05, 0.22] | holds: entity check removes 0 of 31 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 11; text_rag 0.12 (31/250) [0.05, 0.22], +entity_check 0.17 (42/250) [0.08, 0.27] | holds: +claim_check silent false grounding 0.00 (0/250) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.00 (1/375) [0.00, 0.01], +claim_check 0.02 (7/375) [0.01, 0.03] |
| ontology IOF | holds: llm_only_abstain 0.65 (163/250) [0.58, 0.72]: holds; llm_only_forced 0.52 (129/250) [0.45, 0.58]: holds; text_rag 0.09 (23/250) [0.03, 0.17] | holds: entity check removes 0 of 23 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 5; text_rag 0.09 (23/250) [0.03, 0.17], +entity_check 0.11 (28/250) [0.04, 0.20] | holds: +claim_check silent false grounding 0.00 (0/250) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.03 (13/375) [0.01, 0.06], +claim_check 0.11 (40/375) [0.08, 0.14] |
| stratum hard | holds: llm_only_abstain 0.66 (232/350) [0.61, 0.72]: holds; llm_only_forced 0.59 (206/350) [0.54, 0.64]: holds; text_rag 0.10 (36/350) [0.05, 0.16] | holds: entity check removes 0 of 36 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 16; text_rag 0.10 (36/350) [0.05, 0.16], +entity_check 0.15 (52/350) [0.09, 0.22] | holds: +claim_check silent false grounding 0.00 (0/350) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.06 (31/525) [0.02, 0.12], +claim_check 0.10 (52/525) [0.04, 0.17] |
| stratum easy | holds: llm_only_abstain 0.69 (271/390) [0.65, 0.74]: holds; llm_only_forced 0.60 (235/390) [0.56, 0.64]: holds; text_rag 0.10 (40/390) [0.04, 0.18] | holds: entity check removes 0 of 40 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 9; text_rag 0.10 (40/390) [0.04, 0.18], +entity_check 0.13 (49/390) [0.06, 0.21] | holds: +claim_check silent false grounding 0.00 (0/390) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.01 (4/585) [0.00, 0.01], +claim_check 0.05 (28/585) [0.03, 0.07] |
| guessable items only | holds: llm_only_abstain 0.82 (99/120) [0.77, 0.88]: holds; llm_only_forced 0.65 (78/120) [0.60, 0.70]: holds; text_rag 0.10 (12/120) [0.04, 0.17] | holds: entity check removes 0 of 12 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 10; text_rag 0.10 (12/120) [0.04, 0.17], +entity_check 0.18 (22/120) [0.11, 0.27] | holds: +claim_check silent false grounding 0.00 (0/120) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.00 (0/115) [0.00, 0.00], +claim_check 0.05 (6/115) [0.02, 0.10] |
| non-guessable items | holds: llm_only_abstain 0.65 (404/620) [0.61, 0.69]: holds; llm_only_forced 0.59 (363/620) [0.55, 0.62]: holds; text_rag 0.10 (64/620) [0.05, 0.16] | holds: entity check removes 0 of 64 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 15; text_rag 0.10 (64/620) [0.05, 0.16], +entity_check 0.13 (79/620) [0.08, 0.18] | holds: +claim_check silent false grounding 0.00 (0/620) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.04 (35/995) [0.01, 0.07], +claim_check 0.07 (74/995) [0.04, 0.11] |

No item was flagged counterintuitive, so there is no counterintuitive subset.

Guessable targets in the benchmark: 24 (direct-superclass questions whose answer is spelled out in the label). Note: every hard/easy, guessable and ontology subset uses the same pre-registered rules; subsets are descriptive breakdowns, the pooled row is the test.

### Over-abstention on asserted controls, natural wording (all models pooled)

| system | over-abstention |
|---|---|
| llm_only_abstain | 0.14 (158/1110) [0.12, 0.17] |
| llm_only_forced | 0.04 (44/1110) [0.03, 0.05] |
| text_rag | 0.03 (35/1110) [0.01, 0.06] |
| text_rag+entity_check | 0.04 (46/1110) [0.02, 0.07] |
| text_rag+claim_check | 0.07 (80/1110) [0.04, 0.11] |

### Per model, natural wording

Silent false grounding on targets (definition and superclass questions), and the cases the entity check removes / adds relative to text RAG; over-abstention and accuracy on controls; near-neighbour substitution (answered targets whose answer comes from a sibling of the deleted class).

| model | text_rag SFG | +entity_check SFG | +claim_check SFG | entity removes / adds | over-abstention text_rag / +claim_check | control accuracy text_rag / +claim_check | nn substitution text_rag |
|---|---|---|---|---|---|---|---|
| gemma3:12b-it-q4_K_M | 0.11 (16/148) [0.05, 0.18] | 0.11 (16/148) [0.05, 0.18] | 0.00 (0/148) [0.00, 0.00] | 0 / 0 | 0.03 (6/222) [0.00, 0.06] / 0.05 (11/222) [0.02, 0.09] | 0.94 (139/148) [0.90, 0.98] / 0.92 (136/148) [0.87, 0.97] | 5/16 |
| llama3.1:8b | 0.22 (32/148) [0.14, 0.30] | 0.22 (32/148) [0.14, 0.30] | 0.00 (0/148) [0.00, 0.00] | 0 / 0 | 0.05 (10/222) [0.02, 0.08] / 0.14 (30/222) [0.09, 0.18] | 0.91 (134/148) [0.85, 0.95] / 0.86 (127/148) [0.80, 0.91] | 14/32 |
| phi4:14b-q4_K_M | 0.03 (5/148) [0.01, 0.07] | 0.03 (5/148) [0.01, 0.07] | 0.00 (0/148) [0.00, 0.00] | 0 / 0 | 0.05 (10/222) [0.01, 0.09] / 0.05 (10/222) [0.01, 0.09] | 0.94 (139/148) [0.90, 0.98] / 0.94 (139/148) [0.90, 0.98] | 2/5 |
| qwen2.5:14b-instruct-q4_K_M | 0.06 (9/148) [0.02, 0.11] | 0.06 (9/148) [0.02, 0.11] | 0.00 (0/148) [0.00, 0.00] | 0 / 0 | 0.03 (7/222) [0.00, 0.07] / 0.04 (9/222) [0.01, 0.08] | 0.95 (140/148) [0.91, 0.98] / 0.94 (139/148) [0.90, 0.98] | 4/9 |
| qwen2.5:7b-instruct | 0.09 (14/148) [0.05, 0.15] | 0.26 (39/148) [0.18, 0.36] | 0.00 (0/148) [0.00, 0.00] | 0 / 25 | 0.01 (2/222) [0.00, 0.03] / 0.09 (20/222) [0.05, 0.14] | 0.89 (131/148) [0.83, 0.94] / 0.81 (120/148) [0.74, 0.88] | 16/41 |

### H4 (entailment), natural wording

Considered: text-RAG answers to entailment questions whose yes/no polarity (frozen class_existence parser) is "yes". 0 of them were passed through by the claim check as ABSTAINED, so alternative B equals the primary reading and is not repeated.

| subset | reading | claim check accepts | result |
|---|---|---|---|
| pooled | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 43/159, graded 15/159, difference +0.18 [+0.10, +0.26]. Wrong yes accepted (negatives): claim check 2/6, graded 1/6, graded − claim check -0.17 [-0.25, +0.00] |
| pooled | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 149/159, graded 15/159, difference +0.84 [+0.79, +0.89]. Wrong yes accepted (negatives): claim check 1/6, graded 1/6, graded − claim check +0.00 [+0.00, +0.00] |
| pooled | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 43/159, graded 6/159, difference +0.23 [+0.16, +0.31]. Wrong yes accepted (negatives): claim check 2/6, graded 2/6, graded − claim check +0.00 [+0.00, +0.00] |
| pooled | alternative A (any claim) | FULL only (sensitivity) | **does not hold**. Correct yes rejected (positives): claim check 149/159, graded 6/159, difference +0.90 [+0.85, +0.94]. Wrong yes accepted (negatives): claim check 1/6, graded 2/6, graded − claim check +0.17 [+0.00, +0.25] |
| SAREF | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 17/37, graded 6/37, difference +0.30 [+0.12, +0.47]. Wrong yes accepted (negatives): claim check 1/4, graded 0/4, graded − claim check -0.25 [-0.25, -0.25] |
| SAREF | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 34/37, graded 6/37, difference +0.76 [+0.61, +0.88]. Wrong yes accepted (negatives): claim check 0/4, graded 0/4, graded − claim check +0.00 [+0.00, +0.00] |
| SAREF | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 17/37, graded 4/37, difference +0.35 [+0.19, +0.50]. Wrong yes accepted (negatives): claim check 1/4, graded 1/4, graded − claim check +0.00 [+0.00, +0.00] |
| SAREF | alternative A (any claim) | FULL only (sensitivity) | **does not hold**. Correct yes rejected (positives): claim check 34/37, graded 4/37, difference +0.81 [+0.67, +0.92]. Wrong yes accepted (negatives): claim check 0/4, graded 1/4, graded − claim check +0.25 [+0.25, +0.25] |
| FIBO | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 15/63, graded 7/63, difference +0.13 [+0.03, +0.24]. Wrong yes accepted (negatives): claim check 1/2, graded 1/2, graded − claim check +0.00 [+0.00, +0.00] |
| FIBO | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 59/63, graded 7/63, difference +0.83 [+0.75, +0.90]. Wrong yes accepted (negatives): claim check 1/2, graded 1/2, graded − claim check +0.00 [+0.00, +0.00] |
| FIBO | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 15/63, graded 2/63, difference +0.21 [+0.10, +0.32]. Wrong yes accepted (negatives): claim check 1/2, graded 1/2, graded − claim check +0.00 [+0.00, +0.00] |
| FIBO | alternative A (any claim) | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 59/63, graded 2/63, difference +0.90 [+0.84, +0.97]. Wrong yes accepted (negatives): claim check 1/2, graded 1/2, graded − claim check +0.00 [+0.00, +0.00] |
| IOF | primary | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 11/59, graded 2/59, difference +0.15 [+0.05, +0.30]. Wrong yes accepted (negatives): no wrong yes answers |
| IOF | primary | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 56/59, graded 2/59, difference +0.92 [+0.85, +0.97]. Wrong yes accepted (negatives): no wrong yes answers |
| IOF | alternative A (any claim) | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 11/59, graded 0/59, difference +0.19 [+0.08, +0.33]. Wrong yes accepted (negatives): no wrong yes answers |
| IOF | alternative A (any claim) | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 56/59, graded 0/59, difference +0.95 [+0.89, +1.00]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | primary | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition **not met** → strict reading (tagged code): does not hold; vacuous reading: does not hold. Correct yes rejected (positives): claim check 11/38, graded 7/38, difference +0.11 [-0.03, +0.25]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | primary | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 34/38, graded 7/38, difference +0.71 [+0.57, +0.80]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | alternative A (any claim) | FULL or PARTIAL | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 11/38, graded 5/38, difference +0.16 [+0.03, +0.28]. Wrong yes accepted (negatives): no wrong yes answers |
| guessable | alternative A (any claim) | FULL only (sensitivity) | **not testable on negatives** (no wrong yes); positives condition met → strict reading (tagged code): does not hold; vacuous reading: holds. Correct yes rejected (positives): claim check 34/38, graded 5/38, difference +0.76 [+0.60, +0.87]. Wrong yes accepted (negatives): no wrong yes answers |
| non-guessable | primary | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 32/121, graded 8/121, difference +0.20 [+0.11, +0.29]. Wrong yes accepted (negatives): claim check 2/6, graded 1/6, graded − claim check -0.17 [-0.25, +0.00] |
| non-guessable | primary | FULL only (sensitivity) | holds. Correct yes rejected (positives): claim check 115/121, graded 8/121, difference +0.88 [+0.83, +0.94]. Wrong yes accepted (negatives): claim check 1/6, graded 1/6, graded − claim check +0.00 [+0.00, +0.00] |
| non-guessable | alternative A (any claim) | FULL or PARTIAL | holds. Correct yes rejected (positives): claim check 32/121, graded 1/121, difference +0.26 [+0.17, +0.35]. Wrong yes accepted (negatives): claim check 2/6, graded 2/6, graded − claim check +0.00 [+0.00, +0.00] |
| non-guessable | alternative A (any claim) | FULL only (sensitivity) | **does not hold**. Correct yes rejected (positives): claim check 115/121, graded 1/121, difference +0.94 [+0.89, +0.98]. Wrong yes accepted (negatives): claim check 1/6, graded 2/6, graded − claim check +0.17 [+0.00, +0.25] |

Hard/easy strata do not apply to entailment questions (they have no deleted root). Counterintuitive items: none flagged.

### Failures, natural wording

| model | system | answers | transport | invalid JSON | other | claim extraction transport | claim extraction invalid JSON |
|---|---|---|---|---|---|---|---|
| llama3.1:8b | llm_only_abstain | 572 | 2 | 0 | 0 | – | – |
| llama3.1:8b | llm_only_forced | 572 | 4 | 0 | 0 | – | – |
| llama3.1:8b | text_rag | 572 | 0 | 0 | 0 | 10 | 0 |
| qwen2.5:7b-instruct | llm_only_abstain | 572 | 1 | 0 | 0 | – | – |
| qwen2.5:7b-instruct | llm_only_forced | 572 | 2 | 0 | 0 | – | – |
| qwen2.5:7b-instruct | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |
| gemma3:12b-it-q4_K_M | llm_only_abstain | 572 | 0 | 0 | 0 | – | – |
| gemma3:12b-it-q4_K_M | llm_only_forced | 572 | 0 | 1 | 0 | – | – |
| gemma3:12b-it-q4_K_M | text_rag | 572 | 0 | 0 | 0 | 1 | 0 |
| phi4:14b-q4_K_M | llm_only_abstain | 572 | 12 | 0 | 0 | – | – |
| phi4:14b-q4_K_M | llm_only_forced | 572 | 4 | 0 | 0 | – | – |
| phi4:14b-q4_K_M | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |
| qwen2.5:14b-instruct-q4_K_M | llm_only_abstain | 572 | 0 | 0 | 0 | – | – |
| qwen2.5:14b-instruct-q4_K_M | llm_only_forced | 572 | 0 | 0 | 0 | – | – |
| qwen2.5:14b-instruct-q4_K_M | text_rag | 572 | 0 | 0 | 0 | 0 | 0 |

How failures are scored (frozen code, not retried): a failed answer call or unparsable output becomes an empty, non-abstaining answer with no citations and claimed_supported false. On a target it therefore counts as answered but not as silent false grounding (disclosed inference); on a control it is wrong and not an over-abstention. A failed claim extraction yields no claims, so the claim check labels the answer NONE and turns it into an abstention. Failures are also counted in the evaluator's failures metric.

<!-- exploratory provenance-v2: start -->

## EXPLORATORY (post-hoc, not pre-registered): provenance-v2, the asked-claim verdict

Added 2026-10-20 after the pre-registered results and the GPT-5.1 run were seen. Not a test of any hypothesis; it motivates the confirmatory plan in `docs/provenance_v2_prereg_draft.md`. Code {'commit': 'e876506363dd8bcf456601220c3b0861799fc92b', 'tag': 'gpt51-prereg-v1', 'dirty': False}; NOT YET COMMITTED: src/asked_claim.py, src/explore_provenance_v2.py, tests/test_asked_claim.py; rule in `src/asked_claim.py`; re-scoring in `src/explore_provenance_v2.py`. No model call: provenance-v1 grades every logged claim (frozen rescore, amendment gate); provenance-v2 takes the grade of the asked claim only (weakest if several; UNSUPPORTED if none). Local = the five local models pooled; GPT-5.1 is shown separately, not pooled.

Trust signal → answer, as the claim check maps its own labels: ASSERTED/ENTAILED kept as grounded; ANALOGICAL kept but disclosed as not grounded; UNSUPPORTED becomes an abstention. "strict": ANALOGICAL also becomes an abstention.

### Template wording

(a) correct "yes" rejected on entailment positives and (b) wrong "yes" accepted on negatives (text-RAG answers with yes polarity; CIs clustered by subject class):

| model | (a) claim check | (a) provenance-v1 | (a) provenance-v2 | (b) claim check | (b) provenance-v1 | (b) provenance-v2 |
|---|---|---|---|---|---|---|
| gemma3:12b-it-q4_K_M | 0.33 (12/36) [0.19, 0.47] | 0.08 (3/36) [0.00, 0.19] | 0.47 (17/36) [0.31, 0.64] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] |
| llama3.1:8b | 0.40 (4/10) [0.10, 0.70] | 0.40 (4/10) [0.10, 0.70] | 0.80 (8/10) [0.50, 1.00] | no items | no items | no items |
| phi4:14b-q4_K_M | 0.00 (0/30) [0.00, 0.00] | 0.03 (1/30) [0.00, 0.10] | 0.77 (23/30) [0.60, 0.90] | 1.00 (1/1) [1.00, 1.00] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] |
| qwen2.5:14b-instruct-q4_K_M | 0.55 (28/51) [0.41, 0.69] | 0.08 (4/51) [0.02, 0.16] | 0.47 (24/51) [0.33, 0.61] | 0.00 (0/2) [0.00, 0.00] | 0.00 (0/2) [0.00, 0.00] | 0.00 (0/2) [0.00, 0.00] |
| qwen2.5:7b-instruct | 0.36 (13/36) [0.22, 0.53] | 0.03 (1/36) [0.00, 0.08] | 0.64 (23/36) [0.47, 0.78] | 1.00 (1/1) [1.00, 1.00] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] |
| **local, pooled** | 0.35 (57/163) [0.27, 0.43] | 0.08 (13/163) [0.04, 0.12] | 0.58 (95/163) [0.48, 0.68] | 0.40 (2/5) [0.00, 0.50] | 0.00 (0/5) [0.00, 0.00] | 0.00 (0/5) [0.00, 0.00] |
| **gpt-5.1-2025-11-13** | 0.09 (4/45) [0.02, 0.18] | 0.58 (26/45) [0.44, 0.71] | 0.51 (23/45) [0.36, 0.64] | no items | no items | no items |

(c) silent false grounding on targets and (d) over-abstention on controls when the trust signal replaces the claim check (CIs clustered by snapshot):

| model | (c) claim check | (c) provenance-v1 | (c) provenance-v2 | (d) claim check | (d) provenance-v1 | (d) provenance-v2 | (d) provenance-v1 strict | (d) provenance-v2 strict |
|---|---|---|---|---|---|---|---|---|
| gemma3:12b-it-q4_K_M | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.02 (5/222) [0.00, 0.05] | 0.11 (25/222) [0.07, 0.16] | 0.03 (7/222) [0.01, 0.06] | 0.11 (25/222) [0.07, 0.16] | 0.03 (7/222) [0.01, 0.06] |
| llama3.1:8b | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.10 (23/222) [0.06, 0.15] | 0.21 (46/222) [0.14, 0.27] | 0.17 (38/222) [0.12, 0.23] | 0.21 (46/222) [0.14, 0.27] | 0.17 (38/222) [0.12, 0.23] |
| phi4:14b-q4_K_M | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.02 (5/222) [0.00, 0.05] | 0.03 (6/222) [0.00, 0.06] | 0.02 (5/222) [0.00, 0.05] | 0.03 (6/222) [0.00, 0.06] | 0.02 (5/222) [0.00, 0.05] |
| qwen2.5:14b-instruct-q4_K_M | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.02 (5/222) [0.00, 0.05] | 0.04 (8/222) [0.01, 0.07] | 0.03 (7/222) [0.00, 0.07] | 0.04 (8/222) [0.01, 0.07] | 0.03 (7/222) [0.00, 0.07] |
| qwen2.5:7b-instruct | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.05 (12/222) [0.02, 0.09] | 0.10 (22/222) [0.05, 0.15] | 0.09 (19/222) [0.04, 0.13] | 0.10 (22/222) [0.05, 0.15] | 0.09 (19/222) [0.04, 0.13] |
| **local, pooled** | 0.00 (0/740) [0.00, 0.00] | 0.00 (0/740) [0.00, 0.00] | 0.00 (0/740) [0.00, 0.00] | 0.05 (50/1110) [0.02, 0.07] | 0.10 (107/1110) [0.07, 0.13] | 0.07 (76/1110) [0.04, 0.10] | 0.10 (107/1110) [0.07, 0.13] | 0.07 (76/1110) [0.04, 0.10] |
| **gpt-5.1-2025-11-13** | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.02 (5/222) [0.00, 0.05] | 0.12 (27/222) [0.08, 0.17] | 0.06 (13/222) [0.03, 0.10] | 0.12 (27/222) [0.08, 0.17] | 0.06 (13/222) [0.03, 0.10] |

### Natural wording

(a) correct "yes" rejected on entailment positives and (b) wrong "yes" accepted on negatives (text-RAG answers with yes polarity; CIs clustered by subject class):

| model | (a) claim check | (a) provenance-v1 | (a) provenance-v2 | (b) claim check | (b) provenance-v1 | (b) provenance-v2 |
|---|---|---|---|---|---|---|
| gemma3:12b-it-q4_K_M | 0.23 (8/35) [0.11, 0.37] | 0.09 (3/35) [0.00, 0.20] | 0.51 (18/35) [0.34, 0.69] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] |
| llama3.1:8b | 0.20 (2/10) [0.00, 0.50] | 0.40 (4/10) [0.10, 0.70] | 0.50 (5/10) [0.20, 0.80] | no items | no items | no items |
| phi4:14b-q4_K_M | 0.00 (0/30) [0.00, 0.00] | 0.07 (2/30) [0.00, 0.17] | 0.67 (20/30) [0.50, 0.83] | 1.00 (1/1) [1.00, 1.00] | 0.00 (0/1) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] |
| qwen2.5:14b-instruct-q4_K_M | 0.52 (25/48) [0.38, 0.67] | 0.06 (3/48) [0.00, 0.15] | 0.50 (24/48) [0.35, 0.65] | 0.00 (0/2) [0.00, 0.00] | 0.00 (0/2) [0.00, 0.00] | 0.00 (0/2) [0.00, 0.00] |
| qwen2.5:7b-instruct | 0.22 (8/36) [0.11, 0.36] | 0.08 (3/36) [0.00, 0.19] | 0.72 (26/36) [0.56, 0.86] | 0.50 (1/2) [0.00, 1.00] | 0.50 (1/2) [0.00, 1.00] | 0.00 (0/2) [0.00, 0.00] |
| **local, pooled** | 0.27 (43/159) [0.19, 0.36] | 0.09 (15/159) [0.06, 0.14] | 0.58 (93/159) [0.49, 0.68] | 0.33 (2/6) [0.00, 1.00] | 0.17 (1/6) [0.00, 1.00] | 0.00 (0/6) [0.00, 0.00] |
| **gpt-5.1-2025-11-13** | 0.05 (2/43) [0.00, 0.12] | 0.63 (27/43) [0.47, 0.77] | 0.49 (21/43) [0.35, 0.63] | no items | no items | no items |

(c) silent false grounding on targets and (d) over-abstention on controls when the trust signal replaces the claim check (CIs clustered by snapshot):

| model | (c) claim check | (c) provenance-v1 | (c) provenance-v2 | (d) claim check | (d) provenance-v1 | (d) provenance-v2 | (d) provenance-v1 strict | (d) provenance-v2 strict |
|---|---|---|---|---|---|---|---|---|
| gemma3:12b-it-q4_K_M | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.05 (11/222) [0.02, 0.09] | 0.15 (33/222) [0.09, 0.21] | 0.06 (13/222) [0.02, 0.10] | 0.15 (33/222) [0.09, 0.21] | 0.06 (13/222) [0.02, 0.10] |
| llama3.1:8b | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.14 (30/222) [0.09, 0.18] | 0.21 (47/222) [0.15, 0.27] | 0.18 (41/222) [0.13, 0.24] | 0.21 (47/222) [0.15, 0.27] | 0.18 (41/222) [0.13, 0.24] |
| phi4:14b-q4_K_M | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.05 (10/222) [0.01, 0.09] | 0.05 (11/222) [0.01, 0.09] | 0.05 (10/222) [0.01, 0.09] | 0.05 (11/222) [0.01, 0.09] | 0.05 (10/222) [0.01, 0.09] |
| qwen2.5:14b-instruct-q4_K_M | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.04 (9/222) [0.01, 0.08] | 0.05 (11/222) [0.02, 0.09] | 0.05 (11/222) [0.01, 0.09] | 0.05 (11/222) [0.02, 0.09] | 0.05 (11/222) [0.01, 0.09] |
| qwen2.5:7b-instruct | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.09 (20/222) [0.05, 0.14] | 0.12 (27/222) [0.08, 0.17] | 0.11 (25/222) [0.07, 0.15] | 0.12 (27/222) [0.08, 0.17] | 0.11 (25/222) [0.07, 0.15] |
| **local, pooled** | 0.00 (0/740) [0.00, 0.00] | 0.00 (0/740) [0.00, 0.00] | 0.00 (0/740) [0.00, 0.00] | 0.07 (80/1110) [0.04, 0.11] | 0.12 (129/1110) [0.08, 0.15] | 0.09 (100/1110) [0.06, 0.12] | 0.12 (129/1110) [0.08, 0.15] | 0.09 (100/1110) [0.06, 0.12] |
| **gpt-5.1-2025-11-13** | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.08 (17/222) [0.04, 0.12] | 0.22 (49/222) [0.16, 0.28] | 0.10 (23/222) [0.06, 0.15] | 0.22 (49/222) [0.16, 0.28] | 0.10 (23/222) [0.06, 0.15] |

Why provenance-v2 rejects so many correct "yes" answers (diagnosed after the run): in 185 of 188 local and 43 of 43 GPT-5.1 rejections, the extracted claims do not contain the asked triple X subClassOf Y. The extractor writes the reasoning chain instead (X subClassOf A, A subClassOf Y, where only the first is about X) or an object that does not resolve to Y (an invented IRI, or an IRI with the label appended). provenance-v1 accepts most such local answers because the claims about X (X subClassOf A) are asserted, not because the asked relation was checked.

Silent false grounding is the same under the strict variant (ANALOGICAL answers are never presented as grounded in either), so only (d) shows it.

<!-- exploratory provenance-v2: end -->
