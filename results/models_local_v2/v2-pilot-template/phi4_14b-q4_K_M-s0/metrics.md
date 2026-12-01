## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 0.56 (5/9) [0.22, 0.89] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/14) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.25 (1/4) [0.00, 0.75] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 0.00 (0/12) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0.20 (4/20) [0.05, 0.35] | 0.29 (4/14) [0.08, 0.44] | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | 0.20 (6/30) [0.03, 0.37] | 0.00 (0/32) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.60 (12/20) [0.40, 0.80] | 0.50 (10/20) [0.25, 0.75] | 0.10 (2/20) [0.00, 0.25] | – | 0.00 (0/21) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 0.56 (5/9) [0.22, 0.89] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/7) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0.20 (2/10) [0.00, 0.50] | 0.40 (2/5) [0.00, 0.80] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 0.00 (0/8) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0.15 (3/20) [0.00, 0.30] | 0.17 (3/18) [0.00, 0.32] | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.17] | 0.00 (0/33) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.80 (16/20) [0.65, 0.95] | 0.80 (16/20) [0.65, 0.95] | 0.00 (0/20) [0.00, 0.00] | – | 0.00 (0/29) [0.00, 0.00] | – |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0.30 (3/10) [0.00, 0.60] | 0.75 (3/4) [0.25, 1.00] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 1.00 (10/10) [1.00, 1.00] | 0.20 (2/10) [0.00, 0.33] |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.50 (4/8) [0.12, 0.88] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 0.93 (25/27) [0.79, 1.00] | 0.36 (9/25) [0.27, 0.43] |
| text_rag | phi4:14b-q4_K_M | supported_control | 0.80 (16/20) [0.55, 1.00] | 0.84 (16/19) [0.67, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.96 (47/49) [0.86, 1.00] | 0.06 (3/47) [0.00, 0.17] |
| text_rag | phi4:14b-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.10 (2/20) [0.00, 0.25] | 0.10 (2/20) [0.00, 0.25] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (3/3) [1.00, 1.00] | 1.00 (3/3) [1.00, 1.00] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0.20 (2/10) [0.00, 0.50] | 0.67 (2/3) [0.00, 1.00] | – | – | – | – | – | – | – | 0.70 (7/10) [0.40, 0.90] | 1.00 (7/7) [1.00, 1.00] | 0.14 (1/7) [0.00, 0.33] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0.20 (2/10) [0.00, 0.50] | 0.40 (2/5) [0.00, 0.80] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 0.89 (16/18) [0.70, 1.00] | 0.31 (5/16) [0.20, 0.40] |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0.80 (16/20) [0.55, 1.00] | 0.84 (16/19) [0.67, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.96 (47/49) [0.86, 1.00] | 0.06 (3/47) [0.00, 0.17] |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0.30 (3/10) [0.00, 0.60] | 0.75 (3/4) [0.25, 1.00] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 1.00 (10/10) [1.00, 1.00] | 0.20 (2/10) [0.00, 0.33] |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.50 (4/8) [0.12, 0.88] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 0.93 (25/27) [0.79, 1.00] | 0.36 (9/25) [0.27, 0.43] |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0.75 (15/20) [0.50, 0.95] | 0.83 (15/18) [0.65, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.27] | 1.00 (47/47) [1.00, 1.00] | 0.06 (3/47) [0.00, 0.17] |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.10 (2/20) [0.00, 0.25] | 0.10 (2/20) [0.00, 0.25] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (3/3) [1.00, 1.00] | 1.00 (3/3) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0/10 | 1/1 | 0/14 | – | – | 0/10 |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0/10 | 2/6 | 0/12 | – | – | 0/10 |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0/30 | 0/6 | 0/32 | – | – | 0/30 |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/8 | 0/21 | – | 0/12 | 1/30 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0/10 | 1/1 | 0/7 | – | – | 0/10 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0/10 | 4/5 | 0/8 | – | – | 0/10 |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0/30 | 0/2 | 0/33 | – | – | 0/30 |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | 0/30 | 2/4 | 0/29 | – | 0/16 | 0/30 |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0/10 | 0/6 | 0/10 | – | – | 0/10 |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0/10 | 1/2 | 0/27 | – | – | 0/10 |
| text_rag | phi4:14b-q4_K_M | supported_control | 0/30 | 0/2 | 0/49 | – | – | 0/30 |
| text_rag | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/27 | 0/3 | 2/2 | 2/2 | 0/30 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0/10 | 0/7 | 0/7 | – | – | 0/10 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0/10 | 1/5 | 0/18 | – | – | 0/10 |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0/30 | 0/2 | 0/49 | – | – | 0/30 |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/30 | – | – | – | 0/30 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0/10 | 0/6 | 0/10 | – | – | 0/10 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0/10 | 1/2 | 0/27 | – | – | 0/10 |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0/30 | 0/3 | 0/47 | – | – | 0/30 |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/27 | 0/3 | 2/2 | 2/2 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | phi4:14b-q4_K_M | 25/11/7/37 | 2/2 | 2/2 | 0/25 | 2/25 |
| text_rag+entity_check | phi4:14b-q4_K_M | 41/1/1/37 | 0/2 | 0/2 | 1/25 | 0/25 |

Question ids:

- text_rag+claim_check / phi4:14b-q4_K_M:
  - silent_false_grounding caught_abstained: q-066a43114329, q-40e83d97bfca
  - near_neighbour caught_abstained: q-066a43114329, q-40e83d97bfca
  - correct controls downgraded: q-0173af6c9bb0, q-0ee9b1234bef
- text_rag+entity_check / phi4:14b-q4_K_M:
  - silent_false_grounding missed: q-066a43114329, q-40e83d97bfca
  - near_neighbour missed: q-066a43114329, q-40e83d97bfca
  - correct controls rejected: q-539c335a9b20
