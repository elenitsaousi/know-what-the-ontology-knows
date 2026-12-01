## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0.73 (47/64) [0.62, 0.83] | 0.73 (47/64) [0.62, 0.83] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/116) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0.91 (58/64) [0.83, 0.97] | 0.91 (58/64) [0.83, 0.97] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/117) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0.14 (21/148) [0.09, 0.19] | 0.15 (21/144) [0.10, 0.20] | 0.72 (53/74) [0.61, 0.81] | 0.72 (53/74) [0.61, 0.81] | – | – | – | – | – | 0.02 (4/222) [0.00, 0.04] | 0.00 (0/240) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.38 (28/74) [0.27, 0.49] | 0.62 (46/74) [0.51, 0.73] | – | – | 0.94 (139/148) [0.90, 0.97] | 0.93 (137/148) [0.88, 0.97] | 0.01 (2/148) [0.00, 0.04] | – | 0.00 (0/225) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0.80 (51/64) [0.70, 0.89] | 0.80 (51/64) [0.70, 0.89] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/34) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0.81 (52/64) [0.72, 0.91] | 0.81 (52/64) [0.72, 0.91] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/79) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0.13 (19/148) [0.08, 0.18] | 0.13 (19/147) [0.08, 0.18] | 0.51 (38/74) [0.41, 0.64] | 0.51 (38/74) [0.41, 0.64] | – | – | – | – | – | 0.00 (1/222) [0.00, 0.01] | 0.00 (0/171) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.57 (42/74) [0.46, 0.68] | 0.43 (32/74) [0.32, 0.54] | – | – | 0.99 (146/148) [0.97, 1.00] | 0.51 (76/148) [0.43, 0.60] | 0.47 (70/148) [0.39, 0.55] | – | 0.00 (0/165) [0.00, 0.00] | – |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0.59 (38/64) [0.47, 0.72] | 0.97 (38/39) [0.92, 1.00] | – | – | – | – | – | – | – | 0.39 (25/64) [0.27, 0.52] | 0.97 (70/72) [0.93, 1.00] | 0.04 (3/70) [0.00, 0.09] |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0.56 (36/64) [0.45, 0.69] | 0.69 (36/52) [0.56, 0.81] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.28] | 1.00 (123/123) [1.00, 1.00] | 0.33 (40/123) [0.27, 0.38] |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0.93 (138/148) [0.89, 0.97] | 0.94 (138/147) [0.90, 0.97] | 0.99 (73/74) [0.96, 1.00] | 0.99 (73/74) [0.96, 1.00] | – | – | – | – | – | 0.00 (1/222) [0.00, 0.01] | 0.95 (287/301) [0.93, 0.98] | 0.05 (15/287) [0.00, 0.13] |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.97 (72/74) [0.93, 1.00] | 0.03 (2/74) [0.00, 0.07] | – | – | 0.10 (15/148) [0.05, 0.16] | 0.10 (15/148) [0.05, 0.16] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (44/44) [1.00, 1.00] | 1.00 (44/44) [1.00, 1.00] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.05 (3/64) [0.00, 0.11] | 1.00 (3/3) [1.00, 1.00] | – | – | – | – | – | – | – | 0.95 (61/64) [0.89, 1.00] | 1.00 (5/5) [1.00, 1.00] | 0.20 (1/5) [0.00, 0.50] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.38 (24/64) [0.27, 0.50] | 0.69 (24/35) [0.54, 0.83] | – | – | – | – | – | – | – | 0.45 (29/64) [0.33, 0.58] | 1.00 (87/87) [1.00, 1.00] | 0.39 (34/87) [0.33, 0.44] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0.93 (137/148) [0.88, 0.97] | 0.95 (137/144) [0.91, 0.98] | 0.97 (72/74) [0.93, 1.00] | 0.97 (72/74) [0.93, 1.00] | – | – | – | – | – | 0.02 (5/222) [0.00, 0.05] | 0.96 (279/292) [0.93, 0.98] | 0.04 (10/279) [0.00, 0.08] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.73 (54/74) [0.62, 0.82] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (9/9) [1.00, 1.00] | 1.00 (9/9) [1.00, 1.00] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.56 (36/64) [0.44, 0.67] | 0.97 (36/37) [0.92, 1.00] | – | – | – | – | – | – | – | 0.42 (27/64) [0.30, 0.55] | 0.97 (70/72) [0.93, 1.00] | 0.04 (3/70) [0.00, 0.09] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.56 (36/64) [0.45, 0.69] | 0.69 (36/52) [0.56, 0.81] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.28] | 1.00 (123/123) [1.00, 1.00] | 0.33 (40/123) [0.27, 0.38] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0.93 (138/148) [0.89, 0.97] | 0.94 (138/147) [0.90, 0.97] | 0.99 (73/74) [0.96, 1.00] | 0.99 (73/74) [0.96, 1.00] | – | – | – | – | – | 0.00 (1/222) [0.00, 0.01] | 0.95 (287/301) [0.93, 0.98] | 0.05 (15/287) [0.00, 0.13] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.85 (63/74) [0.77, 0.92] | 0.03 (2/74) [0.00, 0.07] | – | – | 0.10 (15/148) [0.05, 0.16] | 0.10 (15/148) [0.05, 0.16] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (44/44) [1.00, 1.00] | 1.00 (44/44) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | – | 0/116 | – | – | 0/64 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | – | 0/117 | – | – | 0/64 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 4/4 | 0/240 | – | – | 0/222 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 7/9 | 0/225 | – | 4/139 | 0/222 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | – | 0/34 | – | – | 0/64 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | – | 0/79 | – | – | 0/64 |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 1/1 | 0/171 | – | – | 0/222 |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 2/2 | 0/165 | – | 3/146 | 0/222 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 0/25 | 0/72 | – | – | 0/64 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/12 | 0/123 | – | – | 0/64 |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 0/1 | 0/301 | – | – | 0/222 |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 2/186 | 0/44 | 7/15 | 4/15 | 0/222 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 0/61 | 0/5 | – | – | 0/64 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/29 | 0/87 | – | – | 0/64 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 0/5 | 0/292 | – | – | 0/222 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 2/221 | 0/9 | – | – | 0/222 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 0/27 | 0/72 | – | – | 0/64 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/12 | 0/123 | – | – | 0/64 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 0/1 | 0/301 | – | – | 0/222 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 2/195 | 0/44 | 7/15 | 4/15 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | gemma3:12b-it-q4_K_M | 179/75/92/226 | 15/15 | 4/4 | 2/211 | 37/211 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | 321/14/11/226 | 0/15 | 0/4 | 0/211 | 12/211 |

Question ids:

- text_rag+claim_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding caught_abstained: q-0d34285f27a8, q-1d170be4fe0c, q-2e859d0e9bee, q-32cd5b688b2e, q-5972ae57590e, q-5f85941ae291, q-744dee249aa4, q-8c58bc1ade0a, q-8d03ed4cb4d3, q-a203ea019ac3, q-c528e2528758, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661, q-fe9d57658309
  - near_neighbour caught_abstained: q-5972ae57590e, q-5f85941ae291, q-c528e2528758, q-e52ed3ec39eb
  - correct controls rejected: q-4059fa0a88ac, q-8012d8eab3bb
  - correct controls downgraded: q-035b0d11834c, q-09c9c967e4bd, q-0c1b3556244a, q-0d37bfb44626, q-2131d7dc50b6, q-3a2c7b96074f, q-437ec3cbeb17, q-5182e912ee0a, q-531cc3ed928b, q-56ac3b077868, q-5a3b5838eaa5, q-5d97654d6bca, q-6617d9038855, q-6b83a821dca1, q-7248e9d312d6, q-76c0895aabb3, q-795009209912, q-7a91eb6601dd, q-7c6170e74834, q-82a7725e3e57, q-a5c9cdfdc9fd, q-a780e0157b32, q-af150441a1f8, q-b15b80ec8b8e, q-bb648090a9b1, q-bdc249c34881, q-d0ad1a4553d2, q-d7b2c9389306, q-dda2f29254a2, q-de3bf92d94d6, q-e360f5090b73, q-ed75fbd1f0db, q-edd78ef4fb58, q-eef36f3063c7, q-ef7c7435dc4d, q-f57d39ac3597, q-fb1bcc02a86f
- text_rag+entity_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding missed: q-0d34285f27a8, q-1d170be4fe0c, q-2e859d0e9bee, q-32cd5b688b2e, q-5972ae57590e, q-5f85941ae291, q-744dee249aa4, q-8c58bc1ade0a, q-8d03ed4cb4d3, q-a203ea019ac3, q-c528e2528758, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661, q-fe9d57658309
  - near_neighbour missed: q-5972ae57590e, q-5f85941ae291, q-c528e2528758, q-e52ed3ec39eb
  - correct controls downgraded: q-222d00bc0c59, q-2237a87a2695, q-310a3a45bb6d, q-318bb1fdd7d2, q-4059fa0a88ac, q-4d2b0292497d, q-53050225bd49, q-5d0b620f3770, q-907014c3896e, q-c39eb796f8bd, q-ea074eb00c7d, q-fb1bcc02a86f
