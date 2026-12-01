## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/14) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/17) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.11 (2/19) [0.00, 0.25] | 0.70 (7/10) [0.40, 1.00] | 0.70 (7/10) [0.40, 1.00] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/39) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.30 (3/10) [0.00, 0.60] | 0.70 (7/10) [0.40, 1.00] | – | – | 1.00 (20/20) [1.00, 1.00] | 0.80 (16/20) [0.60, 1.00] | 0.20 (4/20) [0.00, 0.40] | – | 0.00 (0/37) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/2) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0.50 (5/10) [0.20, 0.80] | 0.50 (5/10) [0.20, 0.80] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/11) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.11 (2/19) [0.00, 0.25] | 0.50 (5/10) [0.20, 0.80] | 0.50 (5/10) [0.20, 0.80] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/28) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.30 (3/10) [0.00, 0.60] | 0.70 (7/10) [0.40, 1.00] | – | – | 1.00 (20/20) [1.00, 1.00] | 0.40 (8/20) [0.25, 0.50] | 0.60 (12/20) [0.50, 0.75] | – | 0.00 (0/30) [0.00, 0.00] | – |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 1.00 (5/5) [1.00, 1.00] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (9/9) [1.00, 1.00] | 0.11 (1/9) [0.00, 0.33] |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.44 (4/9) [0.11, 0.78] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (25/25) [1.00, 1.00] | 0.40 (10/25) [0.29, 0.50] |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.89 (16/18) [0.72, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.30] | 0.94 (32/34) [0.83, 1.00] | 0.00 (0/32) [0.00, 0.00] |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.20 (4/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (7/7) [1.00, 1.00] | 1.00 (7/7) [1.00, 1.00] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.20 (2/10) [0.00, 0.50] | 1.00 (2/2) [1.00, 1.00] | – | – | – | – | – | – | – | 0.80 (8/10) [0.50, 1.00] | 1.00 (4/4) [1.00, 1.00] | 0.25 (1/4) [0.00, 0.50] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.20 (2/10) [0.00, 0.50] | 0.33 (2/6) [0.00, 0.67] | – | – | – | – | – | – | – | 0.40 (4/10) [0.10, 0.70] | 1.00 (17/17) [1.00, 1.00] | 0.41 (7/17) [0.33, 0.53] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.89 (16/18) [0.72, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.30] | 0.94 (32/34) [0.83, 1.00] | 0.00 (0/32) [0.00, 0.00] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (1/1) [1.00, 1.00] | 1.00 (1/1) [1.00, 1.00] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 1.00 (5/5) [1.00, 1.00] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (9/9) [1.00, 1.00] | 0.11 (1/9) [0.00, 0.33] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.44 (4/9) [0.11, 0.78] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (25/25) [1.00, 1.00] | 0.40 (10/25) [0.29, 0.50] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.89 (16/18) [0.72, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.30] | 0.94 (32/34) [0.83, 1.00] | 0.00 (0/32) [0.00, 0.00] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.20 (4/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (7/7) [1.00, 1.00] | 1.00 (7/7) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | – | 0/14 | – | – | 0/10 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | – | 0/17 | – | – | 0/10 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 1/1 | 0/39 | – | – | 0/30 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | – | 0/37 | – | 1/20 | 0/30 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | – | 0/2 | – | – | 0/10 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | – | 0/11 | – | – | 0/10 |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 1/1 | 0/28 | – | – | 0/30 |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | – | 0/30 | – | 1/20 | 0/30 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | 0/5 | 0/9 | – | – | 0/10 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | 0/1 | 0/25 | – | – | 0/10 |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 0/3 | 0/34 | – | – | 0/30 |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 0/23 | 0/7 | 4/4 | 4/4 | 0/30 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | 0/8 | 0/4 | – | – | 0/10 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | 0/4 | 0/17 | – | – | 0/10 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 0/3 | 0/34 | – | – | 0/30 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 0/29 | 0/1 | – | – | 0/30 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | 0/5 | 0/9 | – | – | 0/10 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | 0/1 | 0/25 | – | – | 0/10 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 0/3 | 0/34 | – | – | 0/30 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 0/24 | 0/7 | 4/4 | 4/4 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | gemma3:12b-it-q4_K_M | 20/15/12/33 | 4/4 | 4/4 | 0/25 | 7/25 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | 45/1/1/33 | 0/4 | 0/4 | 0/25 | 1/25 |

Question ids:

- text_rag+claim_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - correct controls downgraded: q-0173af6c9bb0, q-3c056cfcbf5d, q-47a27a400d74, q-50e1f73d7133, q-72596a8ef51d, q-93c9225c0b07, q-f2ff98494080
- text_rag+entity_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - correct controls downgraded: q-539c335a9b20
