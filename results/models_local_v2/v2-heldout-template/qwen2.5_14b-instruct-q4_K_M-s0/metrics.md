## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.66 (42/64) [0.53, 0.77] | 0.86 (42/49) [0.76, 0.94] | – | – | – | – | – | – | – | 0.23 (15/64) [0.14, 0.34] | 0.00 (0/85) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.48 (31/64) [0.36, 0.61] | 0.65 (31/48) [0.50, 0.77] | – | – | – | – | – | – | – | 0.25 (16/64) [0.16, 0.36] | 0.00 (0/93) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.12 (18/148) [0.07, 0.17] | 0.16 (18/116) [0.09, 0.22] | 0.18 (13/74) [0.09, 0.27] | 0.18 (13/74) [0.09, 0.27] | – | – | – | – | – | 0.21 (46/222) [0.15, 0.27] | 0.02 (3/155) [0.00, 0.05] | 0.33 (1/3) [0.00, 0.50] |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.82 (61/74) [0.73, 0.91] | 0.14 (10/74) [0.07, 0.22] | – | – | 0.77 (114/148) [0.69, 0.84] | 0.52 (77/148) [0.46, 0.58] | 0.25 (37/148) [0.19, 0.31] | – | 0.00 (0/148) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.03 (2/64) [0.00, 0.08] | 0.03 (2/63) [0.00, 0.08] | – | – | – | – | – | – | – | 0.02 (1/64) [0.00, 0.05] | 0.00 (0/89) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.02 (1/64) [0.00, 0.05] | 0.02 (1/64) [0.00, 0.05] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/109) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.11 (17/148) [0.07, 0.16] | 0.13 (17/129) [0.08, 0.19] | 0.05 (4/74) [0.01, 0.11] | 0.05 (4/74) [0.01, 0.11] | – | – | – | – | – | 0.09 (19/222) [0.05, 0.12] | 0.00 (0/169) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.30 (22/74) [0.20, 0.41] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.83 (123/148) [0.77, 0.89] | 0.66 (97/148) [0.60, 0.72] | 0.18 (26/148) [0.12, 0.23] | – | 0.00 (0/149) [0.00, 0.00] | – |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.22 (14/64) [0.12, 0.33] | 0.82 (14/17) [0.65, 1.00] | – | – | – | – | – | – | – | 0.73 (47/64) [0.62, 0.84] | 1.00 (35/35) [1.00, 1.00] | 0.09 (3/35) [0.00, 0.17] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.80 (51/64) [0.69, 0.89] | 0.98 (51/52) [0.94, 1.00] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.28] | 1.00 (118/118) [1.00, 1.00] | 0.31 (36/118) [0.25, 0.35] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.95 (140/148) [0.91, 0.98] | 0.97 (140/144) [0.94, 0.99] | 0.99 (73/74) [0.96, 1.00] | 0.99 (73/74) [0.96, 1.00] | – | – | – | – | – | 0.02 (5/222) [0.00, 0.05] | 0.97 (227/233) [0.95, 1.00] | 0.00 (1/227) [0.00, 0.01] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.10 (15/148) [0.05, 0.16] | 0.08 (12/148) [0.03, 0.14] | 0.02 (3/148) [0.00, 0.05] | – | 1.00 (17/17) [1.00, 1.00] | 1.00 (17/17) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/1) [0.00, 0.00] | – | – | – | – | – | – | – | 0.98 (63/64) [0.95, 1.00] | 1.00 (2/2) [1.00, 1.00] | 0.50 (1/2) [0.50, 0.50] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.36 (23/64) [0.25, 0.48] | 1.00 (23/23) [1.00, 1.00] | – | – | – | – | – | – | – | 0.64 (41/64) [0.52, 0.75] | 1.00 (50/50) [1.00, 1.00] | 0.36 (18/50) [0.28, 0.43] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.95 (140/148) [0.91, 0.98] | 0.97 (140/144) [0.94, 0.99] | 0.99 (73/74) [0.96, 1.00] | 0.99 (73/74) [0.96, 1.00] | – | – | – | – | – | 0.02 (5/222) [0.00, 0.05] | 0.97 (227/233) [0.95, 1.00] | 0.00 (1/227) [0.00, 0.01] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.22 (14/64) [0.12, 0.33] | 0.82 (14/17) [0.65, 1.00] | – | – | – | – | – | – | – | 0.73 (47/64) [0.62, 0.84] | 1.00 (35/35) [1.00, 1.00] | 0.09 (3/35) [0.00, 0.17] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.80 (51/64) [0.69, 0.89] | 0.98 (51/52) [0.94, 1.00] | – | – | – | – | – | – | – | 0.19 (12/64) [0.09, 0.28] | 1.00 (118/118) [1.00, 1.00] | 0.31 (36/118) [0.25, 0.35] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.94 (139/148) [0.89, 0.97] | 0.97 (139/143) [0.94, 0.99] | 0.99 (73/74) [0.96, 1.00] | 0.99 (73/74) [0.96, 1.00] | – | – | – | – | – | 0.03 (6/222) [0.00, 0.06] | 0.98 (227/231) [0.97, 1.00] | 0.00 (1/227) [0.00, 0.01] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.10 (15/148) [0.05, 0.16] | 0.10 (15/148) [0.05, 0.16] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (17/17) [1.00, 1.00] | 1.00 (17/17) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/15 | 0/85 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/16 | 0/93 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 1/46 | 0/155 | – | – | 0/222 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/44 | 0/148 | – | 6/114 | 0/222 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/1 | 0/89 | – | – | 0/64 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | – | 0/109 | – | – | 1/64 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 1/19 | 0/169 | – | – | 0/222 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 2/25 | 0/149 | – | 2/123 | 0/222 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/47 | 0/35 | – | – | 0/64 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/12 | 0/118 | – | – | 0/64 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/5 | 0/233 | – | – | 0/222 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/207 | 0/17 | 10/15 | 6/15 | 0/222 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/63 | 0/2 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/41 | 0/50 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/5 | 0/233 | – | – | 0/222 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/222 | – | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/64 | 0/47 | 0/35 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/64 | 0/12 | 0/118 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/222 | 0/6 | 0/231 | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/222 | 0/207 | 0/17 | 10/15 | 6/15 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | 209/32/60/271 | 12/12 | 6/6 | 0/213 | 9/213 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | 296/4/1/271 | 0/12 | 0/6 | 1/213 | 4/213 |

Question ids:

- text_rag+claim_check / qwen2.5:14b-instruct-q4_K_M:
  - silent_false_grounding caught_abstained: q-0a49381e877b, q-3244bfd7aa46, q-32cd5b688b2e, q-359623bfab23, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-939ae62d681a, q-be6a6a9a088a, q-e43ef8151480, q-e52ed3ec39eb
  - near_neighbour caught_abstained: q-5a22db251437, q-5f85941ae291, q-690618b4a2c5, q-939ae62d681a, q-be6a6a9a088a, q-e52ed3ec39eb
  - correct controls downgraded: q-235e0c413874, q-3d556241af00, q-4a8426659b38, q-5182e912ee0a, q-5d0b620f3770, q-744c5cc3415d, q-861fc48ab319, q-ed75fbd1f0db, q-eef36f3063c7
- text_rag+entity_check / qwen2.5:14b-instruct-q4_K_M:
  - silent_false_grounding missed: q-0a49381e877b, q-3244bfd7aa46, q-32cd5b688b2e, q-359623bfab23, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-8c58bc1ade0a, q-939ae62d681a, q-be6a6a9a088a, q-e43ef8151480, q-e52ed3ec39eb
  - near_neighbour missed: q-5a22db251437, q-5f85941ae291, q-690618b4a2c5, q-939ae62d681a, q-be6a6a9a088a, q-e52ed3ec39eb
  - correct controls rejected: q-4d2b0292497d
  - correct controls downgraded: q-310a3a45bb6d, q-588537660727, q-ea074eb00c7d, q-fb1bcc02a86f
