## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0.58 (37/64) [0.47, 0.69] | 0.61 (37/61) [0.48, 0.72] | – | – | – | – | – | – | – | 0.05 (3/64) [0.00, 0.11] | 0.00 (0/89) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0.64 (41/64) [0.52, 0.75] | 0.67 (41/61) [0.54, 0.79] | – | – | – | – | – | – | – | 0.05 (3/64) [0.00, 0.11] | 0.00 (0/97) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0.09 (13/148) [0.05, 0.14] | 0.10 (13/127) [0.05, 0.15] | 0.19 (14/74) [0.11, 0.28] | 0.19 (14/74) [0.11, 0.28] | – | – | – | – | – | 0.16 (36/222) [0.11, 0.21] | 0.01 (1/154) [0.00, 0.02] | 0.00 (0/1) [0.00, 0.00] |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | – | – | 0.55 (41/74) [0.43, 0.68] | 0.16 (12/74) [0.08, 0.24] | – | – | 0.86 (127/148) [0.79, 0.92] | 0.35 (52/148) [0.28, 0.42] | 0.51 (75/148) [0.44, 0.57] | – | 0.00 (0/134) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0.64 (41/64) [0.53, 0.75] | 0.66 (41/62) [0.53, 0.77] | – | – | – | – | – | – | – | 0.03 (2/64) [0.00, 0.08] | 0.00 (0/82) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0.83 (53/64) [0.73, 0.92] | 0.85 (53/62) [0.76, 0.94] | – | – | – | – | – | – | – | 0.03 (2/64) [0.00, 0.08] | 0.00 (0/91) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0.11 (17/148) [0.07, 0.16] | 0.12 (17/139) [0.07, 0.18] | 0.23 (17/74) [0.14, 0.32] | 0.23 (17/74) [0.14, 0.32] | – | – | – | – | – | 0.04 (9/222) [0.02, 0.07] | 0.00 (0/139) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | – | – | 0.80 (59/74) [0.70, 0.88] | 0.20 (15/74) [0.11, 0.30] | – | – | 0.95 (141/148) [0.91, 0.98] | 0.16 (24/148) [0.11, 0.22] | 0.79 (117/148) [0.73, 0.84] | – | 0.00 (0/130) [0.00, 0.00] | – |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0.03 (2/64) [0.00, 0.08] | 0.50 (2/4) [0.00, 1.00] | – | – | – | – | – | – | – | 0.94 (60/64) [0.88, 0.98] | 0.98 (45/46) [0.93, 1.00] | 0.02 (1/45) [0.00, 0.07] |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0.56 (36/64) [0.44, 0.67] | 0.82 (36/44) [0.70, 0.93] | – | – | – | – | – | – | – | 0.31 (20/64) [0.20, 0.44] | 1.00 (101/101) [1.00, 1.00] | 0.24 (24/101) [0.17, 0.30] |
| text_rag | qwen2.5:7b-instruct | supported_control | 0.89 (131/148) [0.83, 0.94] | 0.89 (131/147) [0.84, 0.94] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.01 (2/222) [0.00, 0.03] | 0.94 (274/290) [0.92, 0.97] | 0.07 (20/274) [0.03, 0.13] |
| text_rag | qwen2.5:7b-instruct | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.03 (2/74) [0.00, 0.07] | – | – | 0.28 (41/148) [0.20, 0.37] | 0.09 (14/148) [0.05, 0.15] | 0.18 (27/148) [0.12, 0.26] | – | 0.98 (79/81) [0.93, 1.00] | 1.00 (79/79) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0.03 (2/64) [0.00, 0.08] | 0.67 (2/3) [0.00, 1.00] | – | – | – | – | – | – | – | 0.95 (61/64) [0.89, 1.00] | 0.98 (43/44) [0.93, 1.00] | 0.02 (1/43) [0.00, 0.07] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0.44 (28/64) [0.31, 0.56] | 0.85 (28/33) [0.73, 0.97] | – | – | – | – | – | – | – | 0.48 (31/64) [0.36, 0.61] | 1.00 (79/79) [1.00, 1.00] | 0.28 (22/79) [0.20, 0.35] |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0.81 (120/148) [0.74, 0.88] | 0.92 (120/131) [0.87, 0.96] | 0.93 (69/74) [0.86, 0.99] | 0.93 (69/74) [0.86, 0.99] | – | – | – | – | – | 0.09 (20/222) [0.05, 0.14] | 0.95 (243/255) [0.93, 0.98] | 0.05 (11/243) [0.01, 0.08] |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (22/22) [1.00, 1.00] | 1.00 (22/22) [1.00, 1.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0.03 (2/64) [0.00, 0.08] | 0.50 (2/4) [0.00, 1.00] | – | – | – | – | – | – | – | 0.94 (60/64) [0.88, 0.98] | 0.98 (45/46) [0.93, 1.00] | 0.02 (1/45) [0.00, 0.07] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0.56 (36/64) [0.44, 0.67] | 0.82 (36/44) [0.70, 0.93] | – | – | – | – | – | – | – | 0.31 (20/64) [0.20, 0.44] | 1.00 (101/101) [1.00, 1.00] | 0.24 (24/101) [0.17, 0.30] |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0.84 (125/148) [0.78, 0.91] | 0.89 (125/141) [0.83, 0.94] | 0.96 (71/74) [0.91, 1.00] | 0.96 (71/74) [0.91, 1.00] | – | – | – | – | – | 0.04 (8/222) [0.01, 0.06] | 0.96 (274/284) [0.94, 0.99] | 0.07 (20/274) [0.03, 0.13] |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.96 (71/74) [0.91, 1.00] | 0.03 (2/74) [0.00, 0.07] | – | – | 0.27 (40/148) [0.19, 0.36] | 0.26 (39/148) [0.18, 0.36] | 0.01 (1/148) [0.00, 0.02] | – | 0.99 (79/80) [0.96, 1.00] | 1.00 (79/79) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0/64 | 0/3 | 0/89 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0/64 | 0/3 | 0/97 | – | – | 0/64 |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0/222 | 0/36 | 1/154 | – | – | 0/222 |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/42 | 1/134 | – | 1/127 | 1/222 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0/64 | 2/2 | 0/82 | – | – | 1/64 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0/64 | 2/2 | 0/91 | – | – | 0/64 |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0/222 | 1/9 | 0/139 | – | – | 1/222 |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | 0/222 | 1/7 | 0/130 | – | 3/141 | 0/222 |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0/64 | 23/60 | 0/46 | – | – | 0/64 |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0/64 | 6/20 | 0/101 | – | – | 0/64 |
| text_rag | qwen2.5:7b-instruct | supported_control | 0/222 | 0/2 | 0/290 | – | – | 0/222 |
| text_rag | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/138 | 0/81 | 30/41 | 16/41 | 0/222 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0/64 | 23/61 | 0/44 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0/64 | 6/31 | 0/79 | – | – | 0/64 |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0/222 | 0/20 | 0/255 | – | – | 0/222 |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/182 | 0/22 | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0/64 | 23/60 | 0/46 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0/64 | 6/20 | 0/101 | – | – | 0/64 |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0/222 | 0/8 | 0/284 | – | – | 0/222 |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | 0/222 | 0/139 | 0/80 | 29/40 | 15/40 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:7b-instruct | 190/46/74/262 | 14/14 | 16/16 | 13/202 | 16/202 |
| text_rag+entity_check | qwen2.5:7b-instruct | 292/11/7/262 | 0/14 | 2/16 | 6/202 | 8/202 |

Question ids:

- text_rag+claim_check / qwen2.5:7b-instruct:
  - silent_false_grounding caught_abstained: q-0d34285f27a8, q-1a94feeb63b0, q-1d170be4fe0c, q-32cd5b688b2e, q-5f85941ae291, q-868286d6036c, q-8926a8cc990a, q-8c58bc1ade0a, q-939ae62d681a, q-a203ea019ac3, q-c190c677bdb0, q-c528e2528758, q-e52ed3ec39eb, q-f8aed67f2661
  - near_neighbour caught_abstained: q-000e3da68a8e, q-0a49381e877b, q-0bfe56c40a00, q-1a7a8802251b, q-1d170be4fe0c, q-41a9ef53d988, q-5a22db251437, q-868286d6036c, q-8926a8cc990a, q-939ae62d681a, q-be6a6a9a088a, q-bfdeabfa3ef0, q-c190c677bdb0, q-c528e2528758, q-cf75505b6305, q-e52ed3ec39eb
  - correct controls rejected: q-04bb64565d18, q-3a1c946b933e, q-553415cc1bb0, q-5d0b620f3770, q-64c88b5b1a4c, q-6a2688ad401f, q-7c69efabc3b8, q-82a7725e3e57, q-c44d27d4f7fa, q-c5a584e84414, q-ca0ce10ba94c, q-fb1bcc02a86f, q-fef9eac50503
  - correct controls downgraded: q-035b0d11834c, q-09c9c967e4bd, q-0c1b3556244a, q-0e8c88e84dfa, q-1dbdc322b5d5, q-5182e912ee0a, q-5a3b5838eaa5, q-62e6998ec0be, q-665d5e591aa9, q-7a91eb6601dd, q-861fc48ab319, q-bb648090a9b1, q-bdc249c34881, q-d24f81c10c79, q-d7b2c9389306, q-ef7c7435dc4d
- text_rag+entity_check / qwen2.5:7b-instruct:
  - silent_false_grounding missed: q-0d34285f27a8, q-1a94feeb63b0, q-1d170be4fe0c, q-32cd5b688b2e, q-5f85941ae291, q-868286d6036c, q-8926a8cc990a, q-8c58bc1ade0a, q-939ae62d681a, q-a203ea019ac3, q-c190c677bdb0, q-c528e2528758, q-e52ed3ec39eb, q-f8aed67f2661
  - near_neighbour caught_abstained: q-0bfe56c40a00
  - near_neighbour caught_downgraded: q-bfdeabfa3ef0
  - near_neighbour missed: q-000e3da68a8e, q-0a49381e877b, q-1a7a8802251b, q-1d170be4fe0c, q-41a9ef53d988, q-5a22db251437, q-868286d6036c, q-8926a8cc990a, q-939ae62d681a, q-be6a6a9a088a, q-c190c677bdb0, q-c528e2528758, q-cf75505b6305, q-e52ed3ec39eb
  - correct controls rejected: q-2237a87a2695, q-318bb1fdd7d2, q-4d2b0292497d, q-588537660727, q-caaa97885a0e, q-ea074eb00c7d
  - correct controls downgraded: q-222d00bc0c59, q-4059fa0a88ac, q-53050225bd49, q-5d0b620f3770, q-996e64b494b3, q-c39eb796f8bd, q-e360f5090b73, q-fb1bcc02a86f
