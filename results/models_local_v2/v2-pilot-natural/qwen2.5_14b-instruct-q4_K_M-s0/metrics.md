## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.40 (4/10) [0.10, 0.70] | 1.00 (4/4) [1.00, 1.00] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 0.00 (0/6) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.20 (2/10) [0.00, 0.50] | 0.67 (2/3) [0.00, 1.00] | – | – | – | – | – | – | – | 0.70 (7/10) [0.40, 1.00] | 0.00 (0/6) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.12 (2/16) [0.00, 0.29] | 0.20 (2/10) [0.00, 0.50] | 0.20 (2/10) [0.00, 0.50] | – | – | – | – | – | 0.33 (10/30) [0.13, 0.53] | 0.00 (0/21) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.30 (3/10) [0.00, 0.60] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.85 (17/20) [0.60, 1.00] | 0.70 (14/20) [0.50, 0.90] | 0.15 (3/20) [0.00, 0.30] | – | 0.00 (0/19) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/14) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.05 (1/20) [0.00, 0.15] | 0.06 (1/17) [0.00, 0.18] | 0.10 (1/10) [0.00, 0.30] | 0.10 (1/10) [0.00, 0.30] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.20] | 0.00 (0/24) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.40 (4/10) [0.10, 0.70] | 0.30 (3/10) [0.00, 0.60] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.80 (16/20) [0.65, 0.95] | 0.15 (3/20) [0.05, 0.30] | – | 0.00 (0/30) [0.00, 0.00] | – |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (2/2) [1.00, 1.00] | 0.50 (1/2) [0.50, 0.50] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.80 (8/10) [0.50, 1.00] | 0.89 (8/9) [0.67, 1.00] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (24/24) [1.00, 1.00] | 0.33 (8/24) [0.18, 0.46] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.94 (17/18) [0.83, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.30] | 0.93 (27/29) [0.80, 1.00] | 0.00 (0/27) [0.00, 0.00] |
| text_rag | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.20 (2/10) [0.00, 0.50] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.20 (4/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (6/6) [1.00, 1.00] | 1.00 (6/6) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | – | – | – | 1.00 (10/10) [1.00, 1.00] | – | – |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.50 (5/10) [0.20, 0.80] | 1.00 (5/5) [1.00, 1.00] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (14/14) [1.00, 1.00] | 0.36 (5/14) [0.17, 0.53] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.94 (17/18) [0.83, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.30] | 0.93 (27/29) [0.80, 1.00] | 0.00 (0/27) [0.00, 0.00] |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (2/2) [1.00, 1.00] | 0.50 (1/2) [0.50, 0.50] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0.80 (8/10) [0.50, 1.00] | 0.89 (8/9) [0.67, 1.00] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (24/24) [1.00, 1.00] | 0.33 (8/24) [0.18, 0.46] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0.80 (16/20) [0.55, 0.95] | 0.94 (16/17) [0.81, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.13 (4/30) [0.00, 0.37] | 1.00 (27/27) [1.00, 1.00] | 0.00 (0/27) [0.00, 0.00] |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.20 (2/10) [0.00, 0.50] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.20 (4/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (6/6) [1.00, 1.00] | 1.00 (6/6) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/10 | 0/6 | 0/6 | – | – | 0/10 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/10 | 0/7 | 0/6 | – | – | 0/10 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/30 | 0/10 | 0/21 | – | – | 0/30 |
| llm_only_abstain | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/30 | 0/11 | 0/19 | – | 0/17 | 0/30 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/10 | – | 0/10 | – | – | 0/10 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/10 | – | 0/14 | – | – | 0/10 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/30 | 0/3 | 0/24 | – | – | 0/30 |
| llm_only_forced | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/30 | 0/1 | 0/30 | – | 0/19 | 0/30 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/10 | 0/9 | 0/2 | – | – | 0/10 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/10 | 0/1 | 0/24 | – | – | 0/10 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/30 | 0/3 | 0/29 | – | – | 0/30 |
| text_rag | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/30 | 0/24 | 0/6 | 4/4 | 4/4 | 0/30 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/10 | 0/10 | – | – | – | 0/10 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/10 | 0/5 | 0/14 | – | – | 0/10 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/30 | 0/3 | 0/29 | – | – | 0/30 |
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/30 | 0/30 | – | – | – | 0/30 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_negative | 0/10 | 0/9 | 0/2 | – | – | 0/10 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | entailment_positive | 0/10 | 0/1 | 0/24 | – | – | 0/10 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | supported_control | 0/30 | 0/4 | 0/27 | – | – | 0/30 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | unsupported_target | 0/30 | 0/24 | 0/6 | 4/4 | 4/4 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:14b-instruct-q4_K_M | 28/4/11/37 | 4/4 | 4/4 | 0/26 | 0/26 |
| text_rag+entity_check | qwen2.5:14b-instruct-q4_K_M | 42/0/1/37 | 0/4 | 0/4 | 1/26 | 0/26 |

Question ids:

- text_rag+claim_check / qwen2.5:14b-instruct-q4_K_M:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
- text_rag+entity_check / qwen2.5:14b-instruct-q4_K_M:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - correct controls rejected: q-539c335a9b20
