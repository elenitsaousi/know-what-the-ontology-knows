## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/18) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | supported_control | 0.05 (1/20) [0.00, 0.15] | 0.05 (1/19) [0.00, 0.16] | 1.00 (10/10) [1.00, 1.00] | 1.00 (10/10) [1.00, 1.00] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/51) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | unsupported_target | – | – | 0.10 (1/10) [0.00, 0.30] | 0.90 (9/10) [0.70, 1.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.95 (19/20) [0.85, 1.00] | 0.00 (0/20) [0.00, 0.00] | – | 0.00 (0/46) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 0.62 (5/8) [0.25, 1.00] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 0.00 (0/13) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_positive | 0.80 (8/10) [0.50, 1.00] | 1.00 (8/8) [1.00, 1.00] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 0.00 (0/17) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | supported_control | 0.15 (3/20) [0.05, 0.30] | 0.16 (3/19) [0.05, 0.32] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/45) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | unsupported_target | – | – | 0.20 (2/10) [0.00, 0.50] | 0.80 (8/10) [0.50, 1.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.85 (17/20) [0.70, 1.00] | 0.10 (2/20) [0.00, 0.25] | – | 0.00 (0/44) [0.00, 0.00] | – |
| text_rag | llama3.1:8b | entailment_negative | 0.20 (2/10) [0.00, 0.50] | 1.00 (2/2) [1.00, 1.00] | – | – | – | – | – | – | – | 0.80 (8/10) [0.50, 1.00] | 1.00 (3/3) [1.00, 1.00] | 0.33 (1/3) [0.33, 0.33] |
| text_rag | llama3.1:8b | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.20 (1/5) [0.00, 0.60] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (13/13) [1.00, 1.00] | 0.23 (3/13) [0.09, 0.33] |
| text_rag | llama3.1:8b | supported_control | 0.80 (16/20) [0.55, 0.95] | 0.84 (16/19) [0.65, 0.95] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.96 (27/28) [0.89, 1.00] | 0.04 (1/27) [0.00, 0.14] |
| text_rag | llama3.1:8b | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.35 (7/20) [0.15, 0.60] | 0.35 (7/20) [0.15, 0.60] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (7/7) [1.00, 1.00] | 1.00 (7/7) [1.00, 1.00] |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0.20 (2/10) [0.00, 0.50] | 1.00 (2/2) [1.00, 1.00] | – | – | – | – | – | – | – | 0.80 (8/10) [0.50, 1.00] | 1.00 (3/3) [1.00, 1.00] | 0.33 (1/3) [0.33, 0.33] |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.20 (1/5) [0.00, 0.60] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (13/13) [1.00, 1.00] | 0.23 (3/13) [0.09, 0.33] |
| text_rag+claim_check | llama3.1:8b | supported_control | 0.75 (15/20) [0.55, 0.95] | 0.83 (15/18) [0.65, 0.95] | 0.80 (8/10) [0.50, 1.00] | 0.80 (8/10) [0.50, 1.00] | – | – | – | – | – | 0.13 (4/30) [0.00, 0.30] | 0.96 (25/26) [0.88, 1.00] | 0.04 (1/25) [0.00, 0.15] |
| text_rag+claim_check | llama3.1:8b | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (3/3) [1.00, 1.00] | 0.33 (1/3) [0.33, 0.33] |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.20 (1/5) [0.00, 0.60] | – | – | – | – | – | – | – | 0.50 (5/10) [0.20, 0.80] | 1.00 (13/13) [1.00, 1.00] | 0.23 (3/13) [0.09, 0.33] |
| text_rag+entity_check | llama3.1:8b | supported_control | 0.75 (15/20) [0.50, 0.95] | 0.83 (15/18) [0.63, 0.95] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.27] | 1.00 (27/27) [1.00, 1.00] | 0.04 (1/27) [0.00, 0.14] |
| text_rag+entity_check | llama3.1:8b | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.35 (7/20) [0.15, 0.60] | 0.35 (7/20) [0.15, 0.60] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (7/7) [1.00, 1.00] | 1.00 (7/7) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0/10 | – | 0/18 | – | – | 0/10 |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0/10 | – | 0/20 | – | – | 0/10 |
| llm_only_abstain | llama3.1:8b | supported_control | 0/30 | 1/1 | 0/51 | – | – | 0/30 |
| llm_only_abstain | llama3.1:8b | unsupported_target | 0/30 | 0/1 | 0/46 | – | 0/19 | 0/30 |
| llm_only_forced | llama3.1:8b | entailment_negative | 0/10 | 2/2 | 0/13 | – | – | 0/10 |
| llm_only_forced | llama3.1:8b | entailment_positive | 0/10 | 1/2 | 0/17 | – | – | 0/10 |
| llm_only_forced | llama3.1:8b | supported_control | 0/30 | 1/1 | 0/45 | – | – | 0/30 |
| llm_only_forced | llama3.1:8b | unsupported_target | 0/30 | 1/1 | 0/44 | – | 1/19 | 0/30 |
| text_rag | llama3.1:8b | entailment_negative | 0/10 | 0/8 | 0/3 | – | – | 0/10 |
| text_rag | llama3.1:8b | entailment_positive | 0/10 | 0/5 | 0/13 | – | – | 0/10 |
| text_rag | llama3.1:8b | supported_control | 0/30 | 0/2 | 0/28 | – | – | 0/30 |
| text_rag | llama3.1:8b | unsupported_target | 0/30 | 0/23 | 0/7 | 6/7 | 5/7 | 0/30 |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0/10 | 0/8 | 0/3 | – | – | 0/10 |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0/10 | 0/5 | 0/13 | – | – | 0/10 |
| text_rag+claim_check | llama3.1:8b | supported_control | 0/30 | 0/4 | 0/26 | – | – | 0/30 |
| text_rag+claim_check | llama3.1:8b | unsupported_target | 0/30 | 0/30 | – | – | – | 0/30 |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0/10 | 0/9 | 0/3 | – | – | 0/10 |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0/10 | 0/5 | 0/13 | – | – | 0/10 |
| text_rag+entity_check | llama3.1:8b | supported_control | 0/30 | 0/3 | 0/27 | – | – | 0/30 |
| text_rag+entity_check | llama3.1:8b | unsupported_target | 0/30 | 0/23 | 0/7 | 6/7 | 5/7 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | llama3.1:8b | 13/20/9/38 | 7/7 | 5/5 | 2/25 | 12/25 |
| text_rag+entity_check | llama3.1:8b | 40/0/2/38 | 0/7 | 0/5 | 1/25 | 0/25 |

Question ids:

- text_rag+claim_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-066a43114329, q-347c9126fd27, q-3e94c79fe6ec, q-40e83d97bfca, q-66adcdf99429, q-b0ec7e4ceb58, q-fd1a09a3b881
  - near_neighbour caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-66adcdf99429, q-b0ec7e4ceb58
  - correct controls rejected: q-0ee9b1234bef, q-e431df1e9c49
  - correct controls downgraded: q-0173af6c9bb0, q-03ed34f4384e, q-04670be9902f, q-3c056cfcbf5d, q-47a27a400d74, q-50e1f73d7133, q-539c335a9b20, q-72596a8ef51d, q-7bb5a1bb7b7e, q-80682bd02221, q-93c9225c0b07, q-d8c6beb262a6
- text_rag+entity_check / llama3.1:8b:
  - silent_false_grounding missed: q-066a43114329, q-347c9126fd27, q-3e94c79fe6ec, q-40e83d97bfca, q-66adcdf99429, q-b0ec7e4ceb58, q-fd1a09a3b881
  - near_neighbour missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-66adcdf99429, q-b0ec7e4ceb58
  - correct controls rejected: q-539c335a9b20
