## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | entailment_positive | 1.00 (10/10) [1.00, 1.00] | 1.00 (10/10) [1.00, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/21) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | supported_control | 0.15 (3/20) [0.00, 0.30] | 0.16 (3/19) [0.00, 0.30] | 1.00 (10/10) [1.00, 1.00] | 1.00 (10/10) [1.00, 1.00] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/51) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | unsupported_target | – | – | 0.00 (0/10) [0.00, 0.00] | 1.00 (10/10) [1.00, 1.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.90 (18/20) [0.75, 1.00] | 0.05 (1/20) [0.00, 0.15] | – | 0.02 (1/58) [0.00, 0.06] | 1.00 (1/1) [1.00, 1.00] |
| llm_only_forced | llama3.1:8b | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 0.50 (5/10) [0.20, 0.80] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/16) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_positive | 1.00 (10/10) [1.00, 1.00] | 1.00 (10/10) [1.00, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | supported_control | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/19) [0.00, 0.00] | 0.70 (7/10) [0.40, 0.90] | 0.70 (7/10) [0.40, 0.90] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/39) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | unsupported_target | – | – | 0.20 (2/10) [0.00, 0.50] | 0.80 (8/10) [0.50, 1.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.90 (18/20) [0.75, 1.00] | 0.05 (1/20) [0.00, 0.15] | – | 0.00 (0/35) [0.00, 0.00] | – |
| text_rag | llama3.1:8b | entailment_negative | 0.30 (3/10) [0.00, 0.60] | 1.00 (3/3) [1.00, 1.00] | – | – | – | – | – | – | – | 0.70 (7/10) [0.40, 1.00] | 1.00 (5/5) [1.00, 1.00] | 0.20 (1/5) [0.00, 0.33] |
| text_rag | llama3.1:8b | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.17 (1/6) [0.00, 0.50] | – | – | – | – | – | – | – | 0.40 (4/10) [0.10, 0.70] | 1.00 (15/15) [1.00, 1.00] | 0.20 (3/15) [0.00, 0.37] |
| text_rag | llama3.1:8b | supported_control | 0.75 (15/20) [0.50, 0.95] | 0.79 (15/19) [0.59, 0.95] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.96 (27/28) [0.89, 1.00] | 0.04 (1/27) [0.00, 0.14] |
| text_rag | llama3.1:8b | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.25 (5/20) [0.00, 0.50] | 0.25 (5/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (11/11) [1.00, 1.00] | 1.00 (11/11) [1.00, 1.00] |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0.30 (3/10) [0.00, 0.60] | 1.00 (3/3) [1.00, 1.00] | – | – | – | – | – | – | – | 0.70 (7/10) [0.40, 1.00] | 1.00 (5/5) [1.00, 1.00] | 0.20 (1/5) [0.00, 0.33] |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.17 (1/6) [0.00, 0.50] | – | – | – | – | – | – | – | 0.40 (4/10) [0.10, 0.70] | 1.00 (15/15) [1.00, 1.00] | 0.20 (3/15) [0.00, 0.37] |
| text_rag+claim_check | llama3.1:8b | supported_control | 0.70 (14/20) [0.45, 0.90] | 0.78 (14/18) [0.59, 0.94] | 0.80 (8/10) [0.50, 1.00] | 0.80 (8/10) [0.50, 1.00] | – | – | – | – | – | 0.13 (4/30) [0.00, 0.27] | 0.96 (25/26) [0.88, 1.00] | 0.04 (1/25) [0.00, 0.14] |
| text_rag+claim_check | llama3.1:8b | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0.20 (2/10) [0.00, 0.50] | 1.00 (2/2) [1.00, 1.00] | – | – | – | – | – | – | – | 0.80 (8/10) [0.50, 1.00] | 1.00 (5/5) [1.00, 1.00] | 0.20 (1/5) [0.00, 0.33] |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0.10 (1/10) [0.00, 0.30] | 0.17 (1/6) [0.00, 0.50] | – | – | – | – | – | – | – | 0.40 (4/10) [0.10, 0.70] | 1.00 (15/15) [1.00, 1.00] | 0.20 (3/15) [0.00, 0.37] |
| text_rag+entity_check | llama3.1:8b | supported_control | 0.70 (14/20) [0.45, 0.90] | 0.78 (14/18) [0.59, 0.94] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.27] | 1.00 (27/27) [1.00, 1.00] | 0.04 (1/27) [0.00, 0.14] |
| text_rag+entity_check | llama3.1:8b | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.25 (5/20) [0.00, 0.50] | 0.25 (5/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (11/11) [1.00, 1.00] | 1.00 (11/11) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0/10 | – | 0/20 | – | – | 0/10 |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0/10 | – | 0/21 | – | – | 0/10 |
| llm_only_abstain | llama3.1:8b | supported_control | 0/30 | 1/1 | 0/51 | – | – | 0/30 |
| llm_only_abstain | llama3.1:8b | unsupported_target | 0/30 | 1/1 | 0/58 | – | 0/19 | 0/30 |
| llm_only_forced | llama3.1:8b | entailment_negative | 0/10 | – | 0/16 | – | – | 0/10 |
| llm_only_forced | llama3.1:8b | entailment_positive | 0/10 | – | 0/20 | – | – | 0/10 |
| llm_only_forced | llama3.1:8b | supported_control | 0/30 | 1/1 | 0/39 | – | – | 0/30 |
| llm_only_forced | llama3.1:8b | unsupported_target | 0/30 | 0/1 | 0/35 | – | 0/19 | 0/30 |
| text_rag | llama3.1:8b | entailment_negative | 0/10 | 0/7 | 0/5 | – | – | 0/10 |
| text_rag | llama3.1:8b | entailment_positive | 0/10 | 0/4 | 0/15 | – | – | 0/10 |
| text_rag | llama3.1:8b | supported_control | 0/30 | 0/2 | 0/28 | – | – | 0/30 |
| text_rag | llama3.1:8b | unsupported_target | 0/30 | 2/24 | 0/11 | 5/5 | 4/5 | 0/30 |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0/10 | 0/7 | 0/5 | – | – | 0/10 |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0/10 | 0/4 | 0/15 | – | – | 0/10 |
| text_rag+claim_check | llama3.1:8b | supported_control | 0/30 | 0/4 | 0/26 | – | – | 0/30 |
| text_rag+claim_check | llama3.1:8b | unsupported_target | 0/30 | 2/30 | – | – | – | 0/30 |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0/10 | 0/8 | 0/5 | – | – | 0/10 |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0/10 | 0/4 | 0/15 | – | – | 0/10 |
| text_rag+entity_check | llama3.1:8b | supported_control | 0/30 | 0/3 | 0/27 | – | – | 0/30 |
| text_rag+entity_check | llama3.1:8b | unsupported_target | 0/30 | 2/24 | 0/11 | 5/5 | 4/5 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | llama3.1:8b | 19/16/8/37 | 5/5 | 4/4 | 2/24 | 9/24 |
| text_rag+entity_check | llama3.1:8b | 41/0/2/37 | 0/5 | 0/4 | 1/24 | 0/24 |

Question ids:

- text_rag+claim_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58, q-fd1a09a3b881
  - near_neighbour caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - correct controls rejected: q-c1a9b0217031, q-d1f9306abbc7
  - correct controls downgraded: q-3c056cfcbf5d, q-4437711ed743, q-50e1f73d7133, q-7bb5a1bb7b7e, q-7d113a91557a, q-93c9225c0b07, q-a4a32f0141e4, q-d8c6beb262a6, q-e431df1e9c49
- text_rag+entity_check / llama3.1:8b:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58, q-fd1a09a3b881
  - near_neighbour missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - correct controls rejected: q-539c335a9b20
