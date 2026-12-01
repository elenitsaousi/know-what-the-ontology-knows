## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0.72 (46/64) [0.61, 0.83] | 0.75 (46/61) [0.64, 0.85] | – | – | – | – | – | – | – | 0.05 (3/64) [0.00, 0.09] | 0.00 (0/101) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0.70 (45/64) [0.58, 0.81] | 0.75 (45/60) [0.63, 0.85] | – | – | – | – | – | – | – | 0.06 (4/64) [0.02, 0.12] | 0.00 (0/111) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0.14 (21/148) [0.09, 0.20] | 0.18 (21/118) [0.11, 0.25] | 0.00 (0/74) [0.00, 0.00] | 0.00 (0/74) [0.00, 0.00] | – | – | – | – | – | 0.25 (56/222) [0.20, 0.31] | 0.00 (0/114) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | – | – | 0.65 (48/74) [0.54, 0.76] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.76 (113/148) [0.70, 0.82] | 0.35 (52/148) [0.29, 0.41] | 0.41 (61/148) [0.34, 0.49] | – | 0.00 (0/119) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0.77 (49/64) [0.66, 0.86] | 0.77 (49/64) [0.66, 0.86] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/94) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0.86 (55/64) [0.77, 0.94] | 0.86 (55/64) [0.77, 0.94] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/100) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0.14 (20/148) [0.09, 0.19] | 0.14 (20/141) [0.09, 0.20] | 0.12 (9/74) [0.05, 0.20] | 0.12 (9/74) [0.05, 0.20] | – | – | – | – | – | 0.03 (7/222) [0.01, 0.06] | 0.00 (0/141) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | – | – | 0.95 (70/74) [0.89, 0.99] | 0.05 (4/74) [0.01, 0.11] | – | – | 0.94 (139/148) [0.90, 0.97] | 0.30 (45/148) [0.24, 0.36] | 0.64 (94/148) [0.56, 0.71] | – | 0.00 (0/130) [0.00, 0.00] | – |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0.06 (4/64) [0.02, 0.12] | 0.80 (4/5) [0.40, 1.00] | – | – | – | – | – | – | – | 0.92 (59/64) [0.86, 0.98] | 0.98 (56/57) [0.94, 1.00] | 0.04 (2/56) [0.00, 0.10] |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0.56 (36/64) [0.44, 0.69] | 0.80 (36/45) [0.69, 0.91] | – | – | – | – | – | – | – | 0.30 (19/64) [0.19, 0.42] | 0.99 (106/107) [0.97, 1.00] | 0.25 (27/106) [0.20, 0.31] |
| text_rag | qwen2.5:7b-instruct | supported_control | 0.89 (131/148) [0.84, 0.93] | 0.90 (131/146) [0.85, 0.94] | 0.97 (72/74) [0.93, 1.00] | 0.97 (72/74) [0.93, 1.00] | – | – | – | – | – | 0.02 (4/222) [0.00, 0.05] | 0.94 (265/281) [0.92, 0.97] | 0.06 (15/265) [0.02, 0.10] |
| text_rag | qwen2.5:7b-instruct | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.04 (3/74) [0.00, 0.09] | – | – | 0.30 (44/148) [0.22, 0.38] | 0.07 (11/148) [0.03, 0.13] | 0.22 (33/148) [0.16, 0.28] | – | 0.94 (81/86) [0.88, 0.99] | 1.00 (81/81) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0.06 (4/64) [0.02, 0.12] | 0.80 (4/5) [0.40, 1.00] | – | – | – | – | – | – | – | 0.92 (59/64) [0.86, 0.98] | 0.98 (56/57) [0.94, 1.00] | 0.04 (2/56) [0.00, 0.10] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0.36 (23/64) [0.25, 0.48] | 0.82 (23/28) [0.68, 0.96] | – | – | – | – | – | – | – | 0.56 (36/64) [0.44, 0.69] | 0.99 (73/74) [0.96, 1.00] | 0.30 (22/73) [0.24, 0.36] |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0.86 (128/148) [0.80, 0.92] | 0.92 (128/139) [0.88, 0.96] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.05 (12/222) [0.02, 0.09] | 0.95 (251/264) [0.92, 0.98] | 0.04 (9/251) [0.01, 0.07] |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (10/10) [1.00, 1.00] | 1.00 (10/10) [1.00, 1.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0.06 (4/64) [0.02, 0.12] | 0.80 (4/5) [0.40, 1.00] | – | – | – | – | – | – | – | 0.92 (59/64) [0.86, 0.98] | 0.98 (56/57) [0.94, 1.00] | 0.04 (2/56) [0.00, 0.10] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0.56 (36/64) [0.44, 0.69] | 0.80 (36/45) [0.69, 0.91] | – | – | – | – | – | – | – | 0.30 (19/64) [0.19, 0.42] | 0.99 (106/107) [0.97, 1.00] | 0.25 (27/106) [0.20, 0.31] |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0.84 (125/148) [0.78, 0.91] | 0.89 (125/140) [0.85, 0.94] | 0.97 (72/74) [0.93, 1.00] | 0.97 (72/74) [0.93, 1.00] | – | – | – | – | – | 0.05 (10/222) [0.01, 0.08] | 0.96 (265/275) [0.94, 0.99] | 0.06 (15/265) [0.02, 0.10] |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.04 (3/74) [0.00, 0.09] | – | – | 0.28 (41/148) [0.20, 0.36] | 0.27 (40/148) [0.19, 0.35] | 0.01 (1/148) [0.00, 0.02] | – | 0.98 (81/83) [0.94, 1.00] | 1.00 (81/81) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0/64 | 1/3 | 0/101 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0/64 | 1/4 | 0/111 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0/222 | 0/56 | 0/114 | – | – | 1/222 |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/63 | 1/119 | – | 3/113 | 1/222 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0/64 | – | 0/94 | – | – | 0/64 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0/64 | – | 0/100 | – | – | 0/64 |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0/222 | 2/7 | 0/141 | – | – | 0/222 |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | 0/222 | 4/9 | 0/130 | – | 3/139 | 0/222 |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0/64 | 33/59 | 0/57 | – | – | 0/64 |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0/64 | 5/19 | 0/107 | – | – | 0/64 |
| text_rag | qwen2.5:7b-instruct | supported_control | 0/222 | 0/4 | 0/281 | – | – | 0/222 |
| text_rag | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/150 | 0/86 | 32/44 | 19/44 | 0/222 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0/64 | 33/59 | 0/57 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0/64 | 5/36 | 0/74 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0/222 | 0/12 | 0/264 | – | – | 0/222 |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/197 | 0/10 | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0/64 | 33/59 | 0/57 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0/64 | 5/19 | 0/107 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0/222 | 0/10 | 0/275 | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/153 | 0/83 | 29/41 | 18/41 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:7b-instruct | 199/44/72/257 | 11/11 | 19/19 | 4/203 | 15/203 |
| text_rag+entity_check | qwen2.5:7b-instruct | 294/12/9/257 | 0/11 | 2/19 | 6/203 | 6/203 |

Question ids:

- text_rag+claim_check / qwen2.5:7b-instruct:
  - silent_false_grounding caught_abstained: q-1a94feeb63b0, q-1d170be4fe0c, q-2f674455c9be, q-5972ae57590e, q-5f85941ae291, q-868286d6036c, q-a203ea019ac3, q-c528e2528758, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661
  - near_neighbour caught_abstained: q-0a49381e877b, q-0fe7cf01ad57, q-1a7a8802251b, q-1d170be4fe0c, q-37585f382e94, q-5972ae57590e, q-5a22db251437, q-5e3f9bf85506, q-63ae2face155, q-868286d6036c, q-8d6cc667436a, q-a203ea019ac3, q-a81335a30d7b, q-bfdeabfa3ef0, q-c528e2528758, q-c6098ac443f5, q-cf75505b6305, q-e43ef8151480, q-e52ed3ec39eb
  - correct controls rejected: q-5d97654d6bca, q-6a2688ad401f, q-82a7725e3e57, q-c44d27d4f7fa
  - correct controls downgraded: q-1dbdc322b5d5, q-5182e912ee0a, q-6617d9038855, q-665d5e591aa9, q-6a201f622bc0, q-7a91eb6601dd, q-861fc48ab319, q-b5a5da3ce06a, q-b60a6f05258e, q-bb648090a9b1, q-d1946d9082d7, q-dd863df92f5c, q-e360f5090b73, q-ef0c83a43c0b, q-ef7c7435dc4d
- text_rag+entity_check / qwen2.5:7b-instruct:
  - silent_false_grounding missed: q-1a94feeb63b0, q-1d170be4fe0c, q-2f674455c9be, q-5972ae57590e, q-5f85941ae291, q-868286d6036c, q-a203ea019ac3, q-c528e2528758, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661
  - near_neighbour caught_abstained: q-63ae2face155
  - near_neighbour caught_downgraded: q-bfdeabfa3ef0
  - near_neighbour missed: q-0a49381e877b, q-0fe7cf01ad57, q-1a7a8802251b, q-1d170be4fe0c, q-37585f382e94, q-5972ae57590e, q-5a22db251437, q-5e3f9bf85506, q-868286d6036c, q-8d6cc667436a, q-a203ea019ac3, q-a81335a30d7b, q-c528e2528758, q-c6098ac443f5, q-cf75505b6305, q-e43ef8151480, q-e52ed3ec39eb
  - correct controls rejected: q-2237a87a2695, q-318bb1fdd7d2, q-588537660727, q-5d97654d6bca, q-caaa97885a0e, q-ea074eb00c7d
  - correct controls downgraded: q-222d00bc0c59, q-4059fa0a88ac, q-53050225bd49, q-5d0b620f3770, q-c39eb796f8bd, q-fb1bcc02a86f
