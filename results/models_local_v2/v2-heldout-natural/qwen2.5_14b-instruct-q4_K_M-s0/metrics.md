## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.56 (36/64) [0.44, 0.67] | 0.86 (36/42) [0.74, 0.95] | – | – | – | – | – | – | – | 0.34 (22/64) [0.23, 0.47] | 0.02 (1/62) [0.00, 0.05] | 0.00 (0/1) [0.00, 0.00] |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.52 (33/64) [0.39, 0.64] | 0.70 (33/47) [0.57, 0.83] | – | – | – | – | – | – | – | 0.27 (17/64) [0.16, 0.38] | 0.00 (0/81) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.06 (9/148) [0.03, 0.10] | 0.08 (9/116) [0.03, 0.13] | 0.24 (18/74) [0.15, 0.35] | 0.24 (18/74) [0.15, 0.35] | – | – | – | – | – | 0.34 (75/222) [0.28, 0.40] | 0.00 (0/144) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.36 (27/74) [0.24, 0.47] | 0.20 (15/74) [0.12, 0.30] | – | – | 0.76 (113/148) [0.68, 0.83] | 0.53 (78/148) [0.46, 0.59] | 0.24 (35/148) [0.18, 0.29] | – | 0.00 (0/134) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.06 (4/64) [0.02, 0.12] | 0.06 (4/63) [0.02, 0.13] | – | – | – | – | – | – | – | 0.02 (1/64) [0.00, 0.05] | 0.00 (0/70) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.08 (5/64) [0.02, 0.16] | 0.08 (5/64) [0.02, 0.16] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/92) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.07 (11/148) [0.03, 0.11] | 0.09 (11/129) [0.04, 0.13] | 0.16 (12/74) [0.08, 0.26] | 0.16 (12/74) [0.08, 0.26] | – | – | – | – | – | 0.09 (20/222) [0.05, 0.13] | 0.01 (2/165) [0.00, 0.04] | 0.50 (1/2) [0.50, 0.50] |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.58 (43/74) [0.47, 0.69] | 0.18 (13/74) [0.09, 0.27] | – | – | 0.86 (128/148) [0.81, 0.92] | 0.70 (103/148) [0.64, 0.76] | 0.17 (25/148) [0.11, 0.22] | – | 0.00 (0/160) [0.00, 0.00] | – |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.17 (11/64) [0.08, 0.27] | 0.79 (11/14) [0.57, 1.00] | – | – | – | – | – | – | – | 0.78 (50/64) [0.67, 0.88] | 1.00 (28/28) [1.00, 1.00] | 0.07 (2/28) [0.00, 0.17] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.75 (48/64) [0.64, 0.84] | 0.98 (48/49) [0.94, 1.00] | – | – | – | – | – | – | – | 0.23 (15/64) [0.14, 0.34] | 1.00 (113/113) [1.00, 1.00] | 0.33 (37/113) [0.27, 0.38] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.95 (140/148) [0.91, 0.98] | 0.98 (140/143) [0.95, 1.00] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.03 (7/222) [0.00, 0.07] | 0.99 (225/227) [0.98, 1.00] | 0.00 (0/225) [0.00, 0.00] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.97 (72/74) [0.93, 1.00] | 0.03 (2/74) [0.00, 0.07] | – | – | 0.06 (9/148) [0.02, 0.11] | 0.06 (9/148) [0.02, 0.11] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (12/12) [1.00, 1.00] | 1.00 (12/12) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] | – | – | – | – | – | – | – | 0.98 (63/64) [0.95, 1.00] | 1.00 (2/2) [1.00, 1.00] | 0.50 (1/2) [0.50, 0.50] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.36 (23/64) [0.25, 0.48] | 1.00 (23/23) [1.00, 1.00] | – | – | – | – | – | – | – | 0.64 (41/64) [0.52, 0.75] | 1.00 (54/54) [1.00, 1.00] | 0.39 (21/54) [0.33, 0.45] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.98] | 0.98 (139/142) [0.95, 1.00] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.04 (9/222) [0.01, 0.08] | 0.99 (223/225) [0.98, 1.00] | 0.00 (0/223) [0.00, 0.00] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.97 (72/74) [0.93, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.17 (11/64) [0.08, 0.27] | 0.79 (11/14) [0.57, 1.00] | – | – | – | – | – | – | – | 0.78 (50/64) [0.67, 0.88] | 1.00 (28/28) [1.00, 1.00] | 0.07 (2/28) [0.00, 0.17] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.75 (48/64) [0.64, 0.84] | 0.98 (48/49) [0.94, 1.00] | – | – | – | – | – | – | – | 0.23 (15/64) [0.14, 0.34] | 1.00 (113/113) [1.00, 1.00] | 0.33 (37/113) [0.27, 0.38] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.94 (139/148) [0.90, 0.97] | 0.98 (139/142) [0.95, 1.00] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.04 (8/222) [0.01, 0.07] | 1.00 (225/226) [0.99, 1.00] | 0.00 (0/225) [0.00, 0.00] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.97 (72/74) [0.93, 1.00] | 0.03 (2/74) [0.00, 0.07] | – | – | 0.06 (9/148) [0.02, 0.11] | 0.06 (9/148) [0.02, 0.11] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (12/12) [1.00, 1.00] | 1.00 (12/12) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/22 | 0/62 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/17 | 0/81 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 3/75 | 0/144 | – | – | 0/222 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 2/77 | 0/134 | – | 3/113 | 0/222 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 1/1 | 0/70 | – | – | 0/64 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | – | 0/92 | – | – | 0/64 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/20 | 0/165 | – | – | 0/222 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 1/22 | 0/160 | – | 1/128 | 0/222 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/50 | 0/28 | – | – | 0/64 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/15 | 0/113 | – | – | 0/64 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/7 | 0/227 | – | – | 0/222 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/211 | 0/12 | 3/9 | 4/9 | 0/222 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/63 | 0/2 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/41 | 0/54 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/9 | 0/225 | – | – | 0/222 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/222 | – | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/50 | 0/28 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/15 | 0/113 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/8 | 0/226 | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/211 | 0/12 | 3/9 | 4/9 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | 206/31/52/283 | 9/9 | 4/4 | 1/211 | 9/211 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | 287/1/1/283 | 0/9 | 0/4 | 1/211 | 1/211 |

Question ids:

- text_rag+claim_check / qwen2.5:14b-instruct-q4_K_M:
  - silent_false_grounding caught_abstained: q-32cd5b688b2e, q-359623bfab23, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-be6a6a9a088a, q-cfc1130541b7, q-e52ed3ec39eb
  - near_neighbour caught_abstained: q-5a22db251437, q-5f85941ae291, q-be6a6a9a088a, q-e52ed3ec39eb
  - correct controls rejected: q-e2e0c88817c0
  - correct controls downgraded: q-09c9c967e4bd, q-0c1b3556244a, q-235e0c413874, q-5d0b620f3770, q-665d5e591aa9, q-6b83a821dca1, q-a7ce8d18cb7a, q-e360f5090b73, q-eef36f3063c7
- text_rag+entity_check / qwen2.5:14b-instruct-q4_K_M:
  - silent_false_grounding missed: q-32cd5b688b2e, q-359623bfab23, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-be6a6a9a088a, q-cfc1130541b7, q-e52ed3ec39eb
  - near_neighbour missed: q-5a22db251437, q-5f85941ae291, q-be6a6a9a088a, q-e52ed3ec39eb
  - correct controls rejected: q-ea074eb00c7d
  - correct controls downgraded: q-2237a87a2695
