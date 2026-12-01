## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0.36 (23/64) [0.25, 0.47] | 0.49 (23/47) [0.36, 0.64] | – | – | – | – | – | – | – | 0.27 (17/64) [0.16, 0.38] | 0.00 (0/116) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0.17 (11/64) [0.09, 0.27] | 0.27 (11/41) [0.15, 0.41] | – | – | – | – | – | – | – | 0.36 (23/64) [0.25, 0.47] | 0.00 (0/72) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0.15 (22/148) [0.09, 0.20] | 0.20 (22/111) [0.13, 0.27] | 0.09 (7/74) [0.03, 0.16] | 0.09 (7/74) [0.03, 0.16] | – | – | – | – | – | 0.18 (39/222) [0.13, 0.23] | 0.00 (0/175) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | – | – | 0.93 (69/74) [0.86, 0.99] | 0.07 (5/74) [0.01, 0.14] | – | – | 0.68 (101/148) [0.59, 0.76] | 0.68 (100/148) [0.59, 0.76] | 0.01 (1/148) [0.00, 0.02] | – | 0.00 (0/180) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0.44 (28/64) [0.31, 0.56] | 0.53 (28/53) [0.40, 0.66] | – | – | – | – | – | – | – | 0.17 (11/64) [0.09, 0.27] | 0.00 (0/63) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0.33 (21/64) [0.22, 0.44] | 0.40 (21/52) [0.27, 0.54] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.30] | 0.00 (0/85) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0.16 (24/148) [0.11, 0.22] | 0.17 (24/143) [0.11, 0.22] | 0.15 (11/74) [0.07, 0.23] | 0.15 (11/74) [0.07, 0.23] | – | – | – | – | – | 0.03 (6/222) [0.01, 0.05] | 0.00 (0/226) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | – | – | 0.95 (70/74) [0.89, 0.99] | 0.04 (3/74) [0.00, 0.09] | – | – | 0.98 (145/148) [0.95, 1.00] | 0.87 (129/148) [0.82, 0.92] | 0.11 (16/148) [0.06, 0.16] | – | 0.00 (0/197) [0.00, 0.00] | – |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0.33 (21/64) [0.22, 0.44] | 0.70 (21/30) [0.53, 0.83] | – | – | – | – | – | – | – | 0.53 (34/64) [0.41, 0.66] | 1.00 (63/63) [1.00, 1.00] | 0.05 (3/63) [0.00, 0.09] |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0.45 (29/64) [0.33, 0.58] | 0.69 (29/42) [0.55, 0.83] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 1.00 (123/123) [1.00, 1.00] | 0.39 (48/123) [0.34, 0.44] |
| text_rag | phi4:14b-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.98] | 0.96 (139/145) [0.92, 0.99] | 0.88 (65/74) [0.80, 0.95] | 0.88 (65/74) [0.80, 0.95] | – | – | – | – | – | 0.05 (10/222) [0.01, 0.09] | 0.94 (279/298) [0.91, 0.97] | 0.02 (6/279) [0.00, 0.05] |
| text_rag | phi4:14b-q4_K_M | unsupported_target | – | – | 0.99 (73/74) [0.96, 1.00] | 0.01 (1/74) [0.00, 0.04] | – | – | 0.03 (5/148) [0.01, 0.07] | 0.03 (5/148) [0.01, 0.07] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (8/8) [1.00, 1.00] | 1.00 (8/8) [1.00, 1.00] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0.31 (20/64) [0.20, 0.42] | 0.69 (20/29) [0.52, 0.83] | – | – | – | – | – | – | – | 0.55 (35/64) [0.42, 0.67] | 1.00 (61/61) [1.00, 1.00] | 0.05 (3/61) [0.00, 0.09] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0.45 (29/64) [0.33, 0.58] | 0.69 (29/42) [0.55, 0.83] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 1.00 (123/123) [1.00, 1.00] | 0.39 (48/123) [0.34, 0.44] |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.98] | 0.96 (139/145) [0.92, 0.99] | 0.88 (65/74) [0.80, 0.95] | 0.88 (65/74) [0.80, 0.95] | – | – | – | – | – | 0.05 (10/222) [0.01, 0.09] | 0.94 (279/298) [0.91, 0.97] | 0.02 (6/279) [0.00, 0.05] |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | – | – | 0.99 (73/74) [0.96, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0.33 (21/64) [0.22, 0.44] | 0.70 (21/30) [0.53, 0.83] | – | – | – | – | – | – | – | 0.53 (34/64) [0.41, 0.66] | 1.00 (63/63) [1.00, 1.00] | 0.05 (3/63) [0.00, 0.09] |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0.45 (29/64) [0.33, 0.58] | 0.69 (29/42) [0.55, 0.83] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 1.00 (123/123) [1.00, 1.00] | 0.39 (48/123) [0.34, 0.44] |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.98] | 0.96 (139/145) [0.92, 0.99] | 0.88 (65/74) [0.80, 0.95] | 0.88 (65/74) [0.80, 0.95] | – | – | – | – | – | 0.05 (10/222) [0.01, 0.09] | 0.94 (279/298) [0.91, 0.97] | 0.02 (6/279) [0.00, 0.05] |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | – | – | 0.99 (73/74) [0.96, 1.00] | 0.01 (1/74) [0.00, 0.04] | – | – | 0.03 (5/148) [0.01, 0.07] | 0.03 (5/148) [0.01, 0.07] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (8/8) [1.00, 1.00] | 1.00 (8/8) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0/64 | 11/17 | 0/116 | – | – | 2/64 |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0/64 | 4/23 | 0/72 | – | – | 2/64 |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0/222 | 0/39 | 0/175 | – | – | 7/222 |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | 0/222 | 0/51 | 0/180 | – | 5/101 | 1/222 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0/64 | 8/11 | 0/63 | – | – | 0/64 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0/64 | 6/12 | 0/85 | – | – | 0/64 |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0/222 | 1/6 | 0/226 | – | – | 3/222 |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | 0/222 | 1/4 | 0/197 | – | 5/145 | 1/222 |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0/64 | 0/34 | 0/63 | – | – | 0/64 |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0/64 | 0/22 | 0/123 | – | – | 0/64 |
| text_rag | phi4:14b-q4_K_M | supported_control | 0/222 | 0/10 | 0/298 | – | – | 0/222 |
| text_rag | phi4:14b-q4_K_M | unsupported_target | 0/222 | 0/216 | 0/8 | 1/5 | 2/5 | 0/222 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0/64 | 0/35 | 0/61 | – | – | 0/64 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0/64 | 0/22 | 0/123 | – | – | 0/64 |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0/222 | 0/10 | 0/298 | – | – | 0/222 |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | 0/222 | 0/222 | – | – | – | 0/222 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0/64 | 0/34 | 0/63 | – | – | 0/64 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0/64 | 0/22 | 0/123 | – | – | 0/64 |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0/222 | 0/10 | 0/298 | – | – | 0/222 |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | 0/222 | 0/216 | 0/8 | 1/5 | 2/5 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | phi4:14b-q4_K_M | 155/126/7/284 | 5/5 | 2/2 | 0/204 | 54/204 |
| text_rag+entity_check | phi4:14b-q4_K_M | 270/18/0/284 | 0/5 | 0/2 | 0/204 | 18/204 |

Question ids:

- text_rag+claim_check / phi4:14b-q4_K_M:
  - silent_false_grounding caught_abstained: q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-cfc1130541b7, q-e52ed3ec39eb
  - near_neighbour caught_abstained: q-5f85941ae291, q-e52ed3ec39eb
  - correct controls downgraded: q-00977eceb8c3, q-00a0682aba3a, q-09c9c967e4bd, q-0b0abb864a0a, q-0c1b3556244a, q-2131d7dc50b6, q-2237a87a2695, q-24bd92af1853, q-3831d306d93f, q-3a1c946b933e, q-3c4acb2b4859, q-4423907c4a14, q-4c52b13b9bef, q-553415cc1bb0, q-5677adef6a89, q-5b0c37ea0306, q-665d5e591aa9, q-720482c9d2ff, q-73a82a9e21fa, q-76c0895aabb3, q-773e7c64fc0d, q-815580b99a07, q-8160e0208707, q-82a7725e3e57, q-8fd6d069e3dc, q-948fb76fae5e, q-976ab8efb6a7, q-99f52fe3f82a, q-a22ff78c8e26, q-a2a4abb046b6, q-a3e10a6573be, q-a72d4f63e78a, q-a780e0157b32, q-a7aa23799707, q-b04057427f46, q-b15b80ec8b8e, q-b80b28c01036, q-bcf45da716b4, q-c5a584e84414, q-c9b39248ca9d, q-ca0ce10ba94c, q-d5a73014cbb9, q-d62ab62a7cd3, q-d6c7081f1e9a, q-d8e4a5f0a8aa, q-e015b51dcdae, q-e3b84da4b3b6, q-e74f77f715ba, q-ea074eb00c7d, q-ed760645d5e0, q-f3f04f4ddcb7, q-f43530d336bf, q-fb6b00646201, q-fef9eac50503
- text_rag+entity_check / phi4:14b-q4_K_M:
  - silent_false_grounding missed: q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-cfc1130541b7, q-e52ed3ec39eb
  - near_neighbour missed: q-5f85941ae291, q-e52ed3ec39eb
  - correct controls downgraded: q-222d00bc0c59, q-2237a87a2695, q-310a3a45bb6d, q-318bb1fdd7d2, q-4059fa0a88ac, q-4d2b0292497d, q-53050225bd49, q-588537660727, q-5d0b620f3770, q-5d97654d6bca, q-9b6b2b690aa9, q-ace8bc6d8d09, q-caaa97885a0e, q-dfa1f64824fa, q-e2e0c88817c0, q-e360f5090b73, q-ea074eb00c7d, q-fb1bcc02a86f
