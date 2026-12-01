## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0.66 (42/64) [0.55, 0.77] | 0.72 (42/58) [0.60, 0.83] | – | – | – | – | – | – | – | 0.09 (6/64) [0.03, 0.17] | 0.00 (0/96) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0.80 (51/64) [0.69, 0.89] | 0.82 (51/62) [0.73, 0.92] | – | – | – | – | – | – | – | 0.03 (2/64) [0.00, 0.08] | 0.00 (0/111) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0.08 (12/148) [0.04, 0.12] | 0.08 (12/146) [0.04, 0.12] | 0.72 (53/74) [0.61, 0.82] | 0.72 (53/74) [0.61, 0.82] | – | – | – | – | – | 0.01 (2/222) [0.00, 0.02] | 0.00 (0/229) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.35 (26/74) [0.24, 0.46] | 0.65 (48/74) [0.54, 0.76] | – | – | 0.99 (146/148) [0.97, 1.00] | 0.89 (132/148) [0.84, 0.94] | 0.09 (14/148) [0.05, 0.14] | – | 0.00 (0/219) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0.72 (46/64) [0.61, 0.83] | 0.75 (46/61) [0.64, 0.85] | – | – | – | – | – | – | – | 0.05 (3/64) [0.00, 0.11] | 0.00 (0/44) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0.83 (53/64) [0.73, 0.92] | 0.84 (53/63) [0.75, 0.92] | – | – | – | – | – | – | – | 0.02 (1/64) [0.00, 0.05] | 0.00 (0/77) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0.09 (14/148) [0.05, 0.14] | 0.09 (14/148) [0.05, 0.14] | 0.59 (44/74) [0.49, 0.70] | 0.59 (44/74) [0.49, 0.70] | – | – | – | – | – | 0.00 (0/222) [0.00, 0.00] | 0.00 (0/172) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.50 (37/74) [0.39, 0.62] | 0.50 (37/74) [0.38, 0.61] | – | – | 0.99 (147/148) [0.98, 1.00] | 0.33 (49/148) [0.26, 0.41] | 0.66 (98/148) [0.59, 0.73] | – | 0.00 (0/163) [0.00, 0.00] | – |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0.53 (34/64) [0.41, 0.64] | 0.97 (34/35) [0.91, 1.00] | – | – | – | – | – | – | – | 0.45 (29/64) [0.34, 0.58] | 0.97 (63/65) [0.92, 1.00] | 0.10 (6/63) [0.02, 0.18] |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0.55 (35/64) [0.42, 0.67] | 0.67 (35/52) [0.54, 0.81] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.28] | 1.00 (116/116) [1.00, 1.00] | 0.31 (36/116) [0.24, 0.37] |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.98] | 0.96 (139/145) [0.92, 0.99] | 0.95 (70/74) [0.89, 0.99] | 0.95 (70/74) [0.89, 0.99] | – | – | – | – | – | 0.03 (6/222) [0.00, 0.06] | 0.96 (263/274) [0.93, 0.98] | 0.03 (7/263) [0.00, 0.07] |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.04 (3/74) [0.00, 0.09] | – | – | 0.11 (16/148) [0.05, 0.18] | 0.11 (16/148) [0.05, 0.18] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (34/34) [1.00, 1.00] | 1.00 (34/34) [1.00, 1.00] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.09 (6/64) [0.03, 0.17] | 1.00 (6/6) [1.00, 1.00] | – | – | – | – | – | – | – | 0.91 (58/64) [0.83, 0.97] | 1.00 (11/11) [1.00, 1.00] | 0.18 (2/11) [0.00, 0.29] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.42 (27/64) [0.30, 0.55] | 0.68 (27/40) [0.53, 0.82] | – | – | – | – | – | – | – | 0.38 (24/64) [0.27, 0.48] | 1.00 (95/95) [1.00, 1.00] | 0.37 (35/95) [0.31, 0.42] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0.92 (136/148) [0.87, 0.97] | 0.96 (136/142) [0.92, 0.99] | 0.93 (69/74) [0.88, 0.99] | 0.93 (69/74) [0.88, 0.99] | – | – | – | – | – | 0.05 (11/222) [0.02, 0.09] | 0.96 (254/264) [0.93, 0.98] | 0.01 (2/254) [0.00, 0.02] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.84 (62/74) [0.74, 0.92] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (5/5) [1.00, 1.00] | 1.00 (5/5) [1.00, 1.00] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.48 (31/64) [0.36, 0.59] | 0.97 (31/32) [0.91, 1.00] | – | – | – | – | – | – | – | 0.50 (32/64) [0.39, 0.62] | 0.97 (63/65) [0.92, 1.00] | 0.10 (6/63) [0.02, 0.18] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.55 (35/64) [0.42, 0.67] | 0.67 (35/52) [0.54, 0.81] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.28] | 1.00 (116/116) [1.00, 1.00] | 0.31 (36/116) [0.24, 0.37] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.98] | 0.96 (139/145) [0.92, 0.99] | 0.95 (70/74) [0.89, 0.99] | 0.95 (70/74) [0.89, 0.99] | – | – | – | – | – | 0.03 (6/222) [0.00, 0.06] | 0.96 (263/274) [0.93, 0.98] | 0.03 (7/263) [0.00, 0.07] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.91 (67/74) [0.84, 0.96] | 0.04 (3/74) [0.00, 0.09] | – | – | 0.11 (16/148) [0.05, 0.18] | 0.11 (16/148) [0.05, 0.18] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (34/34) [1.00, 1.00] | 1.00 (34/34) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 1/6 | 0/96 | – | – | 0/64 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/2 | 0/111 | – | – | 0/64 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 2/2 | 0/229 | – | – | 0/222 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 2/2 | 0/219 | – | 4/146 | 0/222 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 3/3 | 0/44 | – | – | 0/64 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 1/1 | 0/77 | – | – | 0/64 |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0/222 | – | 0/172 | – | – | 0/222 |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 1/1 | 0/163 | – | 4/147 | 1/222 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 0/29 | 0/65 | – | – | 0/64 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/12 | 0/116 | – | – | 0/64 |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 0/6 | 0/274 | – | – | 0/222 |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 1/192 | 0/34 | 7/16 | 5/16 | 0/222 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 0/58 | 0/11 | – | – | 0/64 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/24 | 0/95 | – | – | 0/64 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 0/11 | 0/264 | – | – | 0/222 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 1/220 | 0/5 | – | – | 0/222 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/64 | 0/32 | 0/65 | – | – | 0/64 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/64 | 0/12 | 0/116 | – | – | 0/64 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0/222 | 0/6 | 0/274 | – | – | 0/222 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/222 | 1/196 | 0/34 | 7/16 | 5/16 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | gemma3:12b-it-q4_K_M | 148/109/74/241 | 16/16 | 5/5 | 4/209 | 64/209 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | 313/11/7/241 | 0/16 | 0/5 | 0/209 | 9/209 |

Question ids:

- text_rag+claim_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding caught_abstained: q-0d34285f27a8, q-1d170be4fe0c, q-32cd5b688b2e, q-359623bfab23, q-41d388eda1f4, q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-8d03ed4cb4d3, q-a203ea019ac3, q-be6a6a9a088a, q-c528e2528758, q-cfc1130541b7, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661
  - near_neighbour caught_abstained: q-5a22db251437, q-5f85941ae291, q-be6a6a9a088a, q-c528e2528758, q-e52ed3ec39eb
  - correct controls rejected: q-3c4acb2b4859, q-3ff54795f102, q-437ec3cbeb17, q-5d0b620f3770
  - correct controls downgraded: q-00977eceb8c3, q-035b0d11834c, q-09c9c967e4bd, q-0c1b3556244a, q-0fc4e1ee1a69, q-168dfe878671, q-1baf75bbcee0, q-2237a87a2695, q-24bd92af1853, q-318bb1fdd7d2, q-3831d306d93f, q-3a1c946b933e, q-3a2c7b96074f, q-4423907c4a14, q-4a8426659b38, q-553415cc1bb0, q-5677adef6a89, q-56ac3b077868, q-5a3b5838eaa5, q-5e51bff0ec1f, q-64c88b5b1a4c, q-665d5e591aa9, q-6b83a821dca1, q-7248e9d312d6, q-76c0895aabb3, q-773e7c64fc0d, q-8012d8eab3bb, q-82a7725e3e57, q-8e3282da3c79, q-a22ff78c8e26, q-a2a4abb046b6, q-a3e10a6573be, q-a56d2a673b30, q-a5c9cdfdc9fd, q-a72d4f63e78a, q-a780e0157b32, q-af150441a1f8, q-b15b80ec8b8e, q-b80b28c01036, q-bb648090a9b1, q-bdc249c34881, q-c5a584e84414, q-c9b39248ca9d, q-ca0ce10ba94c, q-d0ad1a4553d2, q-d5a73014cbb9, q-d62ab62a7cd3, q-d6c7081f1e9a, q-dda2f29254a2, q-e360f5090b73, q-e74f77f715ba, q-ea074eb00c7d, q-ed26bc62823f, q-ed75fbd1f0db, q-ed760645d5e0, q-edd78ef4fb58, q-eef36f3063c7, q-f138d45077b6, q-f3f04f4ddcb7, q-f43530d336bf, q-f57d39ac3597, q-f8c458b8c511, q-fb1bcc02a86f, q-fd8e9e71262b
- text_rag+entity_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding missed: q-0d34285f27a8, q-1d170be4fe0c, q-32cd5b688b2e, q-359623bfab23, q-41d388eda1f4, q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-8d03ed4cb4d3, q-a203ea019ac3, q-be6a6a9a088a, q-c528e2528758, q-cfc1130541b7, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661
  - near_neighbour missed: q-5a22db251437, q-5f85941ae291, q-be6a6a9a088a, q-c528e2528758, q-e52ed3ec39eb
  - correct controls downgraded: q-222d00bc0c59, q-310a3a45bb6d, q-318bb1fdd7d2, q-4d2b0292497d, q-53050225bd49, q-5d0b620f3770, q-5d97654d6bca, q-907014c3896e, q-fb1bcc02a86f
