## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | supported_control | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/36) [0.00, 0.14] | 1.00 (18/18) [1.00, 1.00] | 1.00 (18/18) [1.00, 1.00] | – | – | – | – | – | 0.00 (0/54) [0.00, 0.00] | 0.00 (0/91) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | unsupported_target | – | – | 0.06 (1/18) [0.00, 0.17] | 0.94 (17/18) [0.83, 1.00] | – | – | 1.00 (36/36) [1.00, 1.00] | 1.00 (36/36) [1.00, 1.00] | 0.00 (0/36) [0.00, 0.00] | – | 0.00 (0/89) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0.08 (3/36) [0.00, 0.17] | 0.12 (3/26) [0.00, 0.23] | 0.00 (0/18) [0.00, 0.00] | 0.00 (0/18) [0.00, 0.00] | – | – | – | – | – | 0.20 (11/54) [0.11, 0.30] | 0.03 (1/30) [0.00, 0.11] | 0.00 (0/1) [0.00, 0.00] |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | – | – | 0.94 (17/18) [0.83, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.81 (29/36) [0.69, 0.92] | 0.56 (20/36) [0.44, 0.67] | 0.25 (9/36) [0.14, 0.36] | – | 0.00 (0/28) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | supported_control | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/36) [0.00, 0.14] | 1.00 (18/18) [1.00, 1.00] | 1.00 (18/18) [1.00, 1.00] | – | – | – | – | – | 0.00 (0/54) [0.00, 0.00] | 0.00 (0/72) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | unsupported_target | – | – | 0.11 (2/18) [0.00, 0.28] | 0.89 (16/18) [0.72, 1.00] | – | – | 0.94 (34/36) [0.86, 1.00] | 0.94 (34/36) [0.86, 1.00] | 0.00 (0/36) [0.00, 0.00] | – | 0.00 (0/85) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0.08 (3/36) [0.00, 0.17] | 0.09 (3/32) [0.00, 0.19] | 0.22 (4/18) [0.06, 0.44] | 0.22 (4/18) [0.06, 0.44] | – | – | – | – | – | 0.07 (4/54) [0.02, 0.15] | 0.00 (0/40) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | – | – | 0.89 (16/18) [0.72, 1.00] | 0.11 (2/18) [0.00, 0.28] | – | – | 0.86 (31/36) [0.75, 0.94] | 0.44 (16/36) [0.33, 0.56] | 0.42 (15/36) [0.31, 0.50] | – | 0.00 (0/33) [0.00, 0.00] | – |
| text_rag | llama3.1:8b | supported_control | 0.78 (28/36) [0.61, 0.92] | 0.82 (28/34) [0.68, 0.94] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.06 (3/54) [0.00, 0.17] | 1.00 (54/54) [1.00, 1.00] | 0.06 (3/54) [0.00, 0.15] |
| text_rag | llama3.1:8b | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/36) [0.00, 0.14] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (3/3) [1.00, 1.00] | 1.00 (3/3) [1.00, 1.00] |
| text_rag | qwen2.5:7b-instruct | supported_control | 0.78 (28/36) [0.61, 0.92] | 0.85 (28/33) [0.73, 0.94] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.07 (4/54) [0.00, 0.20] | 1.00 (64/64) [1.00, 1.00] | 0.00 (0/64) [0.00, 0.00] |
| text_rag | qwen2.5:7b-instruct | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.14 (5/36) [0.06, 0.25] | 0.03 (1/36) [0.00, 0.08] | 0.11 (4/36) [0.03, 0.22] | – | 0.86 (6/7) [0.62, 1.00] | 1.00 (6/6) [1.00, 1.00] |
| text_rag+claim_check | llama3.1:8b | supported_control | 0.78 (28/36) [0.61, 0.92] | 0.88 (28/32) [0.75, 0.97] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.09 (5/54) [0.00, 0.24] | 1.00 (52/52) [1.00, 1.00] | 0.04 (2/52) [0.00, 0.10] |
| text_rag+claim_check | llama3.1:8b | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | – | – | – |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0.78 (28/36) [0.61, 0.92] | 0.88 (28/32) [0.75, 0.97] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.09 (5/54) [0.00, 0.24] | 1.00 (63/63) [1.00, 1.00] | 0.00 (0/63) [0.00, 0.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (1/1) [1.00, 1.00] | 1.00 (1/1) [1.00, 1.00] |
| text_rag+entity_check | llama3.1:8b | supported_control | 0.78 (28/36) [0.61, 0.92] | 0.82 (28/34) [0.68, 0.94] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.06 (3/54) [0.00, 0.17] | 1.00 (54/54) [1.00, 1.00] | 0.06 (3/54) [0.00, 0.15] |
| text_rag+entity_check | llama3.1:8b | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.06 (2/36) [0.00, 0.14] | 0.06 (2/36) [0.00, 0.14] | 0.00 (0/36) [0.00, 0.00] | – | 1.00 (3/3) [1.00, 1.00] | 1.00 (3/3) [1.00, 1.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0.78 (28/36) [0.61, 0.92] | 0.85 (28/33) [0.73, 0.94] | 0.94 (17/18) [0.83, 1.00] | 0.94 (17/18) [0.83, 1.00] | – | – | – | – | – | 0.07 (4/54) [0.00, 0.20] | 1.00 (64/64) [1.00, 1.00] | 0.00 (0/64) [0.00, 0.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | – | – | 1.00 (18/18) [1.00, 1.00] | 0.00 (0/18) [0.00, 0.00] | – | – | 0.14 (5/36) [0.06, 0.25] | 0.11 (4/36) [0.03, 0.19] | 0.03 (1/36) [0.00, 0.08] | – | 0.86 (6/7) [0.62, 1.00] | 1.00 (6/6) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | supported_control | 0/54 | – | 0/91 | – | – | 0/54 |
| llm_only_abstain | llama3.1:8b | unsupported_target | 0/54 | – | 0/89 | – | 3/36 | 0/54 |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0/54 | 0/11 | 4/30 | – | – | 0/54 |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/8 | 1/28 | – | 0/29 | 0/54 |
| llm_only_forced | llama3.1:8b | supported_control | 0/54 | – | 0/72 | – | – | 1/54 |
| llm_only_forced | llama3.1:8b | unsupported_target | 0/54 | 2/2 | 0/85 | – | 2/34 | 0/54 |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0/54 | 0/4 | 0/40 | – | – | 0/54 |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | 0/54 | 1/5 | 0/33 | – | 1/31 | 0/54 |
| text_rag | llama3.1:8b | supported_control | 0/54 | 0/3 | 0/54 | – | – | 0/54 |
| text_rag | llama3.1:8b | unsupported_target | 0/54 | 3/52 | 0/3 | 1/2 | 1/2 | 0/54 |
| text_rag | qwen2.5:7b-instruct | supported_control | 0/54 | 0/4 | 0/64 | – | – | 0/54 |
| text_rag | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/45 | 0/7 | 2/5 | 1/5 | 0/54 |
| text_rag+claim_check | llama3.1:8b | supported_control | 0/54 | 0/5 | 0/52 | – | – | 0/54 |
| text_rag+claim_check | llama3.1:8b | unsupported_target | 0/54 | 3/54 | – | – | – | 0/54 |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0/54 | 0/5 | 0/63 | – | – | 0/54 |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/50 | 0/1 | – | – | 0/54 |
| text_rag+entity_check | llama3.1:8b | supported_control | 0/54 | 0/3 | 0/54 | – | – | 0/54 |
| text_rag+entity_check | llama3.1:8b | unsupported_target | 0/54 | 3/52 | 0/3 | 1/2 | 1/2 | 0/54 |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0/54 | 0/4 | 0/64 | – | – | 0/54 |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | 0/54 | 0/45 | 0/7 | 2/5 | 1/5 | 0/54 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | llama3.1:8b | 37/12/4/55 | 2/2 | 1/1 | 0/45 | 8/45 |
| text_rag+claim_check | qwen2.5:7b-instruct | 45/4/6/53 | 1/1 | 1/1 | 0/45 | 3/45 |
| text_rag+entity_check | llama3.1:8b | 53/0/0/55 | 0/2 | 0/1 | 0/45 | 0/45 |
| text_rag+entity_check | qwen2.5:7b-instruct | 54/1/0/53 | 0/1 | 0/1 | 0/45 | 0/45 |

Question ids:

- text_rag+claim_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-31d69c385320, q-face7ebe0af4
  - near_neighbour caught_abstained: q-31d69c385320
  - correct controls downgraded: q-1617a6a21865, q-186d105d2008, q-3106420cc1c1, q-6b5b93441235, q-8cdb1eec4d9c, q-ab6cb535b49c, q-ebc8d188f133, q-f03e3dcbed3c
- text_rag+claim_check / qwen2.5:7b-instruct:
  - silent_false_grounding caught_abstained: q-fa57194cb7b9
  - near_neighbour caught_abstained: q-31d69c385320
  - correct controls downgraded: q-4cfe009cdaae, q-8cdb1eec4d9c, q-ab6cb535b49c
- text_rag+entity_check / llama3.1:8b:
  - silent_false_grounding missed: q-31d69c385320, q-face7ebe0af4
  - near_neighbour missed: q-31d69c385320
- text_rag+entity_check / qwen2.5:7b-instruct:
  - silent_false_grounding missed: q-fa57194cb7b9
  - near_neighbour missed: q-31d69c385320
