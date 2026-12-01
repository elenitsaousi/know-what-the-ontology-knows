## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0.45 (29/64) [0.33, 0.58] | 0.63 (29/46) [0.50, 0.76] | – | – | – | – | – | – | – | 0.28 (18/64) [0.17, 0.39] | 0.00 (0/162) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0.11 (7/64) [0.05, 0.19] | 0.18 (7/38) [0.08, 0.32] | – | – | – | – | – | – | – | 0.41 (26/64) [0.28, 0.52] | 0.00 (0/75) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0.12 (18/148) [0.07, 0.17] | 0.24 (18/75) [0.15, 0.34] | 0.00 (0/74) [0.00, 0.00] | 0.00 (0/74) [0.00, 0.00] | – | – | – | – | – | 0.33 (73/222) [0.28, 0.38] | 0.00 (0/112) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.49 (73/148) [0.41, 0.57] | 0.47 (70/148) [0.40, 0.55] | 0.02 (3/148) [0.00, 0.05] | – | 0.00 (0/123) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0.41 (26/64) [0.28, 0.53] | 0.45 (26/58) [0.33, 0.59] | – | – | – | – | – | – | – | 0.09 (6/64) [0.03, 0.17] | 0.00 (0/53) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0.30 (19/64) [0.19, 0.41] | 0.34 (19/56) [0.23, 0.46] | – | – | – | – | – | – | – | 0.12 (8/64) [0.05, 0.22] | 0.00 (0/79) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0.16 (24/148) [0.11, 0.22] | 0.18 (24/134) [0.12, 0.24] | 0.01 (1/74) [0.00, 0.04] | 0.01 (1/74) [0.00, 0.04] | – | – | – | – | – | 0.06 (14/222) [0.04, 0.09] | 0.00 (0/171) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.91 (134/148) [0.86, 0.95] | 0.82 (122/148) [0.77, 0.88] | 0.08 (12/148) [0.04, 0.13] | – | 0.00 (0/174) [0.00, 0.00] | – |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0.34 (22/64) [0.23, 0.45] | 0.81 (22/27) [0.67, 0.96] | – | – | – | – | – | – | – | 0.58 (37/64) [0.45, 0.70] | 1.00 (56/56) [1.00, 1.00] | 0.04 (2/56) [0.00, 0.08] |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0.47 (30/64) [0.36, 0.59] | 0.71 (30/42) [0.57, 0.83] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 1.00 (115/115) [1.00, 1.00] | 0.35 (40/115) [0.31, 0.39] |
| text_rag | phi4:14b-q4_K_M | supported_control | 0.93 (137/148) [0.88, 0.97] | 0.93 (137/147) [0.89, 0.97] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.01 (3/222) [0.00, 0.04] | 0.94 (296/314) [0.92, 0.97] | 0.05 (15/296) [0.01, 0.09] |
| text_rag | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.03 (4/148) [0.00, 0.06] | 0.03 (4/148) [0.00, 0.06] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (13/13) [1.00, 1.00] | 1.00 (13/13) [1.00, 1.00] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0.31 (20/64) [0.20, 0.44] | 0.80 (20/25) [0.64, 0.96] | – | – | – | – | – | – | – | 0.61 (39/64) [0.48, 0.72] | 1.00 (52/52) [1.00, 1.00] | 0.04 (2/52) [0.00, 0.09] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0.47 (30/64) [0.36, 0.59] | 0.71 (30/42) [0.57, 0.83] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 1.00 (115/115) [1.00, 1.00] | 0.35 (40/115) [0.31, 0.39] |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0.92 (136/148) [0.87, 0.96] | 0.94 (136/145) [0.90, 0.97] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.02 (5/222) [0.00, 0.05] | 0.94 (289/307) [0.91, 0.97] | 0.03 (10/289) [0.01, 0.07] |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (2/2) [1.00, 1.00] | 1.00 (2/2) [1.00, 1.00] |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0.34 (22/64) [0.23, 0.45] | 0.81 (22/27) [0.67, 0.96] | – | – | – | – | – | – | – | 0.58 (37/64) [0.45, 0.70] | 1.00 (56/56) [1.00, 1.00] | 0.04 (2/56) [0.00, 0.08] |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0.47 (30/64) [0.36, 0.59] | 0.71 (30/42) [0.57, 0.83] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 1.00 (115/115) [1.00, 1.00] | 0.35 (40/115) [0.31, 0.39] |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0.93 (137/148) [0.88, 0.97] | 0.93 (137/147) [0.89, 0.97] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.01 (3/222) [0.00, 0.04] | 0.94 (296/314) [0.92, 0.97] | 0.05 (15/296) [0.01, 0.09] |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.03 (4/148) [0.00, 0.06] | 0.03 (4/148) [0.00, 0.06] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (13/13) [1.00, 1.00] | 1.00 (13/13) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0/64 | 6/18 | 0/162 | – | – | 3/64 |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0/64 | 4/26 | 0/75 | – | – | 3/64 |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0/222 | 1/73 | 0/112 | – | – | 1/222 |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | 0/222 | 1/75 | 0/123 | – | 3/73 | 1/222 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0/64 | 6/6 | 0/53 | – | – | 0/64 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0/64 | 5/8 | 0/79 | – | – | 1/64 |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0/222 | 7/14 | 0/171 | – | – | 1/222 |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | 0/222 | 5/14 | 0/174 | – | 5/134 | 0/222 |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0/64 | 0/37 | 0/56 | – | – | 0/64 |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0/64 | 0/22 | 0/115 | – | – | 0/64 |
| text_rag | phi4:14b-q4_K_M | supported_control | 0/222 | 0/3 | 0/314 | – | – | 0/222 |
| text_rag | phi4:14b-q4_K_M | unsupported_target | 0/222 | 1/218 | 0/13 | 1/4 | 1/4 | 0/222 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0/64 | 0/39 | 0/52 | – | – | 0/64 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0/64 | 0/22 | 0/115 | – | – | 0/64 |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0/222 | 0/5 | 0/307 | – | – | 0/222 |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | 0/222 | 1/222 | 0/2 | – | – | 0/222 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0/64 | 0/37 | 0/56 | – | – | 0/64 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0/64 | 0/22 | 0/115 | – | – | 0/64 |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0/222 | 0/3 | 0/314 | – | – | 0/222 |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | 0/222 | 1/218 | 0/13 | 1/4 | 1/4 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | phi4:14b-q4_K_M | 184/100/8/280 | 4/4 | 1/1 | 1/208 | 32/208 |
| text_rag+entity_check | phi4:14b-q4_K_M | 275/17/0/280 | 0/4 | 0/1 | 0/208 | 17/208 |

Question ids:

- text_rag+claim_check / phi4:14b-q4_K_M:
  - silent_false_grounding caught_abstained: q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-f8aed67f2661
  - near_neighbour caught_abstained: q-5f85941ae291
  - correct controls rejected: q-437ec3cbeb17
  - correct controls downgraded: q-00977eceb8c3, q-00a0682aba3a, q-0c1b3556244a, q-159629181475, q-2131d7dc50b6, q-24bd92af1853, q-3831d306d93f, q-3c4acb2b4859, q-4423907c4a14, q-4c52b13b9bef, q-5677adef6a89, q-6617d9038855, q-76c0895aabb3, q-773e7c64fc0d, q-7a91eb6601dd, q-82a7725e3e57, q-861fc48ab319, q-948fb76fae5e, q-a3e10a6573be, q-a72d4f63e78a, q-a780e0157b32, q-a7aa23799707, q-b04057427f46, q-b80b28c01036, q-bcf45da716b4, q-d1946d9082d7, q-d5a73014cbb9, q-d6c7081f1e9a, q-e3b84da4b3b6, q-e74f77f715ba, q-f43530d336bf, q-fb6b00646201
- text_rag+entity_check / phi4:14b-q4_K_M:
  - silent_false_grounding missed: q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-f8aed67f2661
  - near_neighbour missed: q-5f85941ae291
  - correct controls downgraded: q-222d00bc0c59, q-2237a87a2695, q-310a3a45bb6d, q-318bb1fdd7d2, q-4059fa0a88ac, q-4d2b0292497d, q-53050225bd49, q-588537660727, q-5d0b620f3770, q-5d97654d6bca, q-ace8bc6d8d09, q-c39eb796f8bd, q-caaa97885a0e, q-dfa1f64824fa, q-e2e0c88817c0, q-ea074eb00c7d, q-fb1bcc02a86f
