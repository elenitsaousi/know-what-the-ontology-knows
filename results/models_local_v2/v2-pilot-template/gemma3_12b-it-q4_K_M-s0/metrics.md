## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/18) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/18) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0.15 (3/20) [0.05, 0.30] | 0.16 (3/19) [0.05, 0.32] | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/37) [0.00, 0.00] | – |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.30 (3/10) [0.00, 0.60] | 0.70 (7/10) [0.40, 1.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.90 (18/20) [0.75, 1.00] | 0.05 (1/20) [0.00, 0.15] | – | 0.00 (0/38) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 1.00 (10/10) [1.00, 1.00] | 1.00 (10/10) [1.00, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/4) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0.80 (8/10) [0.50, 1.00] | 0.80 (8/10) [0.50, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0.05 (1/20) [0.00, 0.15] | 0.05 (1/19) [0.00, 0.16] | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/36) [0.00, 0.00] | – |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.40 (4/10) [0.10, 0.70] | 0.60 (6/10) [0.30, 0.90] | – | – | 1.00 (20/20) [1.00, 1.00] | 0.60 (12/20) [0.40, 0.85] | 0.40 (8/20) [0.15, 0.60] | – | 0.00 (0/31) [0.00, 0.00] | – |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 1.00 (5/5) [1.00, 1.00] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (9/9) [1.00, 1.00] | 0.22 (2/9) [0.00, 0.44] |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.12 (1/8) [0.00, 0.38] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 1.00 (20/20) [1.00, 1.00] | 0.35 (7/20) [0.21, 0.50] |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.84 (16/19) [0.67, 0.95] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.95 (39/41) [0.85, 1.00] | 0.05 (2/39) [0.00, 0.19] |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.10 (2/20) [0.00, 0.30] | 0.10 (2/20) [0.00, 0.30] | – | 1.00 (6/6) [1.00, 1.00] | 1.00 (6/6) [1.00, 1.00] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.30 (3/10) [0.00, 0.60] | 1.00 (3/3) [1.00, 1.00] | – | – | – | – | – | – | – | 0.70 (7/10) [0.40, 1.00] | 1.00 (6/6) [1.00, 1.00] | 0.33 (2/6) [0.00, 0.50] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/5) [0.00, 0.00] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (14/14) [1.00, 1.00] | 0.43 (6/14) [0.33, 0.57] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.84 (16/19) [0.67, 0.95] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.95 (39/41) [0.85, 1.00] | 0.05 (2/39) [0.00, 0.19] |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.50 (5/10) [0.20, 0.80] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 1.00 (5/5) [1.00, 1.00] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (9/9) [1.00, 1.00] | 0.22 (2/9) [0.00, 0.44] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.12 (1/8) [0.00, 0.38] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 1.00 (20/20) [1.00, 1.00] | 0.35 (7/20) [0.21, 0.50] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.84 (16/19) [0.67, 0.95] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.17] | 0.95 (39/41) [0.85, 1.00] | 0.05 (2/39) [0.00, 0.19] |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | – | – | 0.70 (7/10) [0.40, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.10 (2/20) [0.00, 0.30] | 0.10 (2/20) [0.00, 0.30] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (6/6) [1.00, 1.00] | 1.00 (6/6) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | – | 0/18 | – | – | 0/10 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | – | 0/18 | – | – | 0/10 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 1/1 | 0/37 | – | – | 0/30 |
| llm_only_abstain | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 1/1 | 0/38 | – | 0/19 | 0/30 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | – | 0/4 | – | – | 0/10 |
| llm_only_forced | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | – | 0/10 | – | – | 0/10 |
| llm_only_forced | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 1/1 | 0/36 | – | – | 0/30 |
| llm_only_forced | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | – | 0/31 | – | 0/20 | 0/30 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | 0/5 | 0/9 | – | – | 0/10 |
| text_rag | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | 0/2 | 0/20 | – | – | 0/10 |
| text_rag | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 0/1 | 0/41 | – | – | 1/30 |
| text_rag | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 0/21 | 0/6 | 4/4 | 2/4 | 3/30 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | 0/7 | 0/6 | – | – | 0/10 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | 0/5 | 0/14 | – | – | 0/10 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 0/1 | 0/41 | – | – | 1/30 |
| text_rag+claim_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 0/30 | – | – | – | 3/30 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_negative | 0/10 | 0/5 | 0/9 | – | – | 0/10 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | entailment_positive | 0/10 | 0/2 | 0/20 | – | – | 0/10 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | supported_control | 0/30 | 0/2 | 0/41 | – | – | 1/30 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | unsupported_target | 0/30 | 0/25 | 0/6 | 2/2 | 2/2 | 3/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | gemma3:12b-it-q4_K_M | 26/11/14/29 | 2/2 | 2/2 | 0/25 | 2/25 |
| text_rag+entity_check | gemma3:12b-it-q4_K_M | 45/1/5/29 | 0/2 | 0/2 | 0/25 | 1/25 |

Question ids:

- text_rag+claim_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec
  - near_neighbour caught_abstained: q-066a43114329, q-3e94c79fe6ec
  - correct controls downgraded: q-50e1f73d7133, q-e431df1e9c49
- text_rag+entity_check / gemma3:12b-it-q4_K_M:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec
  - near_neighbour missed: q-066a43114329, q-3e94c79fe6ec
  - correct controls downgraded: q-539c335a9b20
