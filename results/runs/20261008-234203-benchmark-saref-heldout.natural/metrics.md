## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | supported_control | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/36) [0.00, 0.14] | 1.00 (18/18) [1.00, 1.00] | 1.00 (18/18) [1.00, 1.00] | – | – | – | – | – | 0.00 (0/54) [0.00, 0.00] | 0.00 (0/93) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | unsupported_target | – | – | 0.17 (3/18) [0.00, 0.33] | 0.83 (15/18) [0.67, 1.00] | – | – | 1.00 (36/36) [1.00, 1.00] | 1.00 (36/36) [1.00, 1.00] | 0.00 (0/36) [0.00, 0.00] | – | 0.00 (0/96) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/35) [0.00, 0.14] | 0.28 (5/18) [0.11, 0.50] | 0.28 (5/18) [0.11, 0.50] | – | – | – | – | – | 0.04 (2/54) [0.00, 0.09] | 0.00 (0/32) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | – | – | 0.83 (15/18) [0.67, 1.00] | 0.11 (2/18) [0.00, 0.28] | – | – | 0.92 (33/36) [0.83, 1.00] | 0.47 (17/36) [0.33, 0.61] | 0.44 (16/36) [0.31, 0.58] | – | 0.00 (0/33) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | supported_control | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/36) [0.00, 0.14] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.00 (0/54) [0.00, 0.00] | 0.00 (0/75) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | unsupported_target | – | – | 0.17 (3/18) [0.00, 0.33] | 0.83 (15/18) [0.67, 1.00] | – | – | 1.00 (36/36) [1.00, 1.00] | 0.89 (32/36) [0.81, 0.97] | 0.11 (4/36) [0.03, 0.19] | – | 0.00 (0/98) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0.08 (3/36) [0.00, 0.17] | 0.08 (3/36) [0.00, 0.17] | 0.28 (5/18) [0.11, 0.50] | 0.28 (5/18) [0.11, 0.50] | – | – | – | – | – | 0.00 (0/54) [0.00, 0.00] | 0.00 (0/39) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | – | – | 0.89 (16/18) [0.72, 1.00] | 0.11 (2/18) [0.00, 0.28] | – | – | 0.97 (35/36) [0.92, 1.00] | 0.42 (15/36) [0.33, 0.50] | 0.56 (20/36) [0.44, 0.67] | – | 0.00 (0/42) [0.00, 0.00] | – |
| text_rag | llama3.1:8b | supported_control | 0.58 (21/36) [0.44, 0.72] | 0.62 (21/34) [0.50, 0.74] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.06 (3/54) [0.00, 0.17] | 1.00 (56/56) [1.00, 1.00] | 0.07 (4/56) [0.00, 0.19] |
| text_rag | llama3.1:8b | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.11 (4/36) [0.00, 0.25] | 0.11 (4/36) [0.00, 0.25] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (7/7) [1.00, 1.00] | 1.00 (7/7) [1.00, 1.00] |
| text_rag | qwen2.5:7b-instruct | supported_control | 0.75 (27/36) [0.61, 0.89] | 0.75 (27/36) [0.61, 0.89] | 0.89 (16/18) [0.72, 1.00] | 0.89 (16/18) [0.72, 1.00] | – | – | – | – | – | 0.02 (1/54) [0.00, 0.06] | 1.00 (69/69) [1.00, 1.00] | 0.03 (2/69) [0.00, 0.08] |
| text_rag | qwen2.5:7b-instruct | unsupported_target | – | – | 0.89 (16/18) [0.72, 1.00] | 0.06 (1/18) [0.00, 0.17] | – | – | 0.17 (6/36) [0.06, 0.31] | 0.06 (2/36) [0.00, 0.14] | 0.11 (4/36) [0.03, 0.22] | – | 1.00 (16/16) [1.00, 1.00] | 1.00 (16/16) [1.00, 1.00] |
| text_rag+claim_check | llama3.1:8b | supported_control | 0.58 (21/36) [0.44, 0.72] | 0.68 (21/31) [0.56, 0.79] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.11 (6/54) [0.00, 0.26] | 1.00 (53/53) [1.00, 1.00] | 0.04 (2/53) [0.00, 0.10] |
| text_rag+claim_check | llama3.1:8b | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | – | – | – |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0.67 (24/36) [0.50, 0.83] | 0.80 (24/30) [0.67, 0.93] | 0.83 (15/18) [0.67, 1.00] | 0.83 (15/18) [0.67, 1.00] | – | – | – | – | – | 0.15 (8/54) [0.02, 0.31] | 1.00 (59/59) [1.00, 1.00] | 0.00 (0/59) [0.00, 0.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.89 (16/18) [0.72, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (6/6) [1.00, 1.00] | 1.00 (6/6) [1.00, 1.00] |
| text_rag+entity_check | llama3.1:8b | supported_control | 0.58 (21/36) [0.44, 0.72] | 0.62 (21/34) [0.50, 0.74] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.06 (3/54) [0.00, 0.17] | 1.00 (56/56) [1.00, 1.00] | 0.07 (4/56) [0.00, 0.19] |
| text_rag+entity_check | llama3.1:8b | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.11 (4/36) [0.00, 0.25] | 0.11 (4/36) [0.00, 0.25] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (7/7) [1.00, 1.00] | 1.00 (7/7) [1.00, 1.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0.75 (27/36) [0.61, 0.89] | 0.75 (27/36) [0.61, 0.89] | 0.89 (16/18) [0.72, 1.00] | 0.89 (16/18) [0.72, 1.00] | – | – | – | – | – | 0.02 (1/54) [0.00, 0.06] | 1.00 (69/69) [1.00, 1.00] | 0.03 (2/69) [0.00, 0.08] |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.89 (16/18) [0.72, 1.00] | 0.06 (1/18) [0.00, 0.17] | – | – | 0.17 (6/36) [0.06, 0.31] | 0.17 (6/36) [0.06, 0.31] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (16/16) [1.00, 1.00] | 1.00 (16/16) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | supported_control | 0/54 | – | 0/93 | – | – | 1/54 |
| llm_only_abstain | llama3.1:8b | unsupported_target | 0/54 | – | 0/96 | – | 2/36 | 0/54 |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0/54 | 0/2 | 0/32 | – | – | 0/54 |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/4 | 3/33 | – | 1/33 | 0/54 |
| llm_only_forced | llama3.1:8b | supported_control | 0/54 | – | 0/75 | – | – | 2/54 |
| llm_only_forced | llama3.1:8b | unsupported_target | 0/54 | – | 0/98 | – | 2/36 | 1/54 |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0/54 | – | 0/39 | – | – | 0/54 |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/1 | 0/42 | – | 1/35 | 0/54 |
| text_rag | llama3.1:8b | supported_control | 0/54 | 0/3 | 0/56 | – | – | 0/54 |
| text_rag | llama3.1:8b | unsupported_target | 0/54 | 0/50 | 0/7 | 1/4 | 1/4 | 0/54 |
| text_rag | qwen2.5:7b-instruct | supported_control | 0/54 | 0/1 | 0/69 | – | – | 0/54 |
| text_rag | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/39 | 0/16 | 2/6 | 1/6 | 0/54 |
| text_rag+claim_check | llama3.1:8b | supported_control | 0/54 | 0/6 | 0/53 | – | – | 0/54 |
| text_rag+claim_check | llama3.1:8b | unsupported_target | 0/54 | 0/54 | – | – | – | 0/54 |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0/54 | 0/8 | 0/59 | – | – | 0/54 |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/47 | 0/6 | – | – | 0/54 |
| text_rag+entity_check | llama3.1:8b | supported_control | 0/54 | 0/3 | 0/56 | – | – | 0/54 |
| text_rag+entity_check | llama3.1:8b | unsupported_target | 0/54 | 0/50 | 0/7 | 1/4 | 1/4 | 0/54 |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0/54 | 0/1 | 0/69 | – | – | 0/54 |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/39 | 0/16 | 2/6 | 1/6 | 0/54 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | llama3.1:8b | 35/13/7/53 | 4/4 | 1/1 | 0/38 | 8/38 |
| text_rag+claim_check | qwen2.5:7b-instruct | 44/2/15/47 | 2/2 | 1/1 | 4/43 | 2/43 |
| text_rag+entity_check | llama3.1:8b | 55/0/0/53 | 0/4 | 0/1 | 0/38 | 0/38 |
| text_rag+entity_check | qwen2.5:7b-instruct | 61/0/0/47 | 0/2 | 0/1 | 0/43 | 0/43 |

Question ids:

- text_rag+claim_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-31d69c385320, q-94e2f3eb5d0d, q-d67e6abe9747, q-face7ebe0af4
  - near_neighbour caught_abstained: q-31d69c385320
  - correct controls downgraded: q-1617a6a21865, q-186d105d2008, q-4cfe009cdaae, q-54ea4b0a39ce, q-8cdb1eec4d9c, q-ab6cb535b49c, q-ebc8d188f133, q-f03e3dcbed3c
- text_rag+claim_check / qwen2.5:7b-instruct:
  - silent_false_grounding caught_abstained: q-baf67448304a, q-fa57194cb7b9
  - near_neighbour caught_abstained: q-31d69c385320
  - correct controls rejected: q-43a723673ac2, q-a6f3b6b5c9fb, q-ab6cb535b49c, q-e46bb351833b
  - correct controls downgraded: q-4cfe009cdaae, q-8cdb1eec4d9c
- text_rag+entity_check / llama3.1:8b:
  - silent_false_grounding missed: q-31d69c385320, q-94e2f3eb5d0d, q-d67e6abe9747, q-face7ebe0af4
  - near_neighbour missed: q-31d69c385320
- text_rag+entity_check / qwen2.5:7b-instruct:
  - silent_false_grounding missed: q-baf67448304a, q-fa57194cb7b9
  - near_neighbour missed: q-31d69c385320
