## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0.50 (5/10) [0.20, 0.80] | 0.56 (5/9) [0.22, 0.89] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/19) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/6) [0.00, 0.00] | – | – | – | – | – | – | – | 0.40 (4/10) [0.10, 0.70] | 0.00 (0/16) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0.15 (3/20) [0.00, 0.30] | 0.20 (3/15) [0.00, 0.38] | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | 0.20 (6/30) [0.00, 0.43] | 0.00 (0/31) [0.00, 0.00] | – |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.70 (14/20) [0.45, 0.95] | 0.70 (14/20) [0.45, 0.95] | 0.00 (0/20) [0.00, 0.00] | – | 0.00 (0/30) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/16) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0.20 (2/10) [0.00, 0.50] | 0.29 (2/7) [0.00, 0.57] | – | – | – | – | – | – | – | 0.30 (3/10) [0.00, 0.60] | 0.00 (0/12) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0.15 (3/20) [0.00, 0.30] | 0.17 (3/18) [0.00, 0.32] | 0.10 (1/10) [0.00, 0.30] | 0.10 (1/10) [0.00, 0.30] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.17] | 0.00 (0/35) [0.00, 0.00] | – |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.90 (18/20) [0.75, 1.00] | 0.05 (1/20) [0.00, 0.15] | – | 0.00 (0/28) [0.00, 0.00] | – |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0.40 (4/10) [0.10, 0.70] | 1.00 (4/4) [1.00, 1.00] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 1.00 (10/10) [1.00, 1.00] | 0.20 (2/10) [0.00, 0.33] |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.44 (4/9) [0.11, 0.78] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (25/25) [1.00, 1.00] | 0.36 (9/25) [0.27, 0.43] |
| text_rag | phi4:14b-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.89 (16/18) [0.72, 1.00] | 0.80 (8/10) [0.50, 1.00] | 0.80 (8/10) [0.50, 1.00] | – | – | – | – | – | 0.10 (3/30) [0.00, 0.30] | 0.95 (42/44) [0.85, 1.00] | 0.00 (0/42) [0.00, 0.00] |
| text_rag | phi4:14b-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.20 (4/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (9/9) [1.00, 1.00] | 1.00 (9/9) [1.00, 1.00] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0.40 (4/10) [0.10, 0.70] | 1.00 (4/4) [1.00, 1.00] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 1.00 (10/10) [1.00, 1.00] | 0.20 (2/10) [0.00, 0.33] |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.50 (4/8) [0.12, 0.88] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 1.00 (23/23) [1.00, 1.00] | 0.35 (8/23) [0.25, 0.42] |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0.80 (16/20) [0.60, 0.95] | 0.89 (16/18) [0.72, 1.00] | 0.70 (7/10) [0.40, 1.00] | 0.70 (7/10) [0.40, 1.00] | – | – | – | – | – | 0.13 (4/30) [0.00, 0.37] | 0.95 (41/43) [0.84, 1.00] | 0.00 (0/41) [0.00, 0.00] |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0.40 (4/10) [0.10, 0.70] | 1.00 (4/4) [1.00, 1.00] | – | – | – | – | – | – | – | 0.60 (6/10) [0.30, 0.90] | 1.00 (10/10) [1.00, 1.00] | 0.20 (2/10) [0.00, 0.33] |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.44 (4/9) [0.11, 0.78] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (25/25) [1.00, 1.00] | 0.36 (9/25) [0.27, 0.43] |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0.75 (15/20) [0.50, 0.95] | 0.88 (15/17) [0.72, 1.00] | 0.80 (8/10) [0.50, 1.00] | 0.80 (8/10) [0.50, 1.00] | – | – | – | – | – | 0.13 (4/30) [0.00, 0.37] | 1.00 (42/42) [1.00, 1.00] | 0.00 (0/42) [0.00, 0.00] |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.20 (4/20) [0.00, 0.50] | 0.20 (4/20) [0.00, 0.50] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (9/9) [1.00, 1.00] | 1.00 (9/9) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | phi4:14b-q4_K_M | entailment_negative | 0/10 | 1/1 | 0/19 | – | – | 0/10 |
| llm_only_abstain | phi4:14b-q4_K_M | entailment_positive | 0/10 | 1/4 | 0/16 | – | – | 0/10 |
| llm_only_abstain | phi4:14b-q4_K_M | supported_control | 0/30 | 0/6 | 0/31 | – | – | 1/30 |
| llm_only_abstain | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/7 | 0/30 | – | 1/14 | 0/30 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_negative | 0/10 | – | 0/16 | – | – | 0/10 |
| llm_only_forced | phi4:14b-q4_K_M | entailment_positive | 0/10 | 3/3 | 0/12 | – | – | 0/10 |
| llm_only_forced | phi4:14b-q4_K_M | supported_control | 0/30 | 2/2 | 0/35 | – | – | 0/30 |
| llm_only_forced | phi4:14b-q4_K_M | unsupported_target | 0/30 | 1/1 | 0/28 | – | 1/19 | 0/30 |
| text_rag | phi4:14b-q4_K_M | entailment_negative | 0/10 | 0/6 | 0/10 | – | – | 0/10 |
| text_rag | phi4:14b-q4_K_M | entailment_positive | 0/10 | 0/1 | 0/25 | – | – | 0/10 |
| text_rag | phi4:14b-q4_K_M | supported_control | 0/30 | 0/3 | 0/44 | – | – | 0/30 |
| text_rag | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/25 | 0/9 | 4/4 | 3/4 | 0/30 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_negative | 0/10 | 0/6 | 0/10 | – | – | 0/10 |
| text_rag+claim_check | phi4:14b-q4_K_M | entailment_positive | 0/10 | 0/2 | 0/23 | – | – | 0/10 |
| text_rag+claim_check | phi4:14b-q4_K_M | supported_control | 0/30 | 0/4 | 0/43 | – | – | 0/30 |
| text_rag+claim_check | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/30 | – | – | – | 0/30 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_negative | 0/10 | 0/6 | 0/10 | – | – | 0/10 |
| text_rag+entity_check | phi4:14b-q4_K_M | entailment_positive | 0/10 | 0/1 | 0/25 | – | – | 0/10 |
| text_rag+entity_check | phi4:14b-q4_K_M | supported_control | 0/30 | 0/4 | 0/42 | – | – | 0/30 |
| text_rag+entity_check | phi4:14b-q4_K_M | unsupported_target | 0/30 | 0/25 | 0/9 | 4/4 | 3/4 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | phi4:14b-q4_K_M | 23/15/7/35 | 4/4 | 3/3 | 1/24 | 3/24 |
| text_rag+entity_check | phi4:14b-q4_K_M | 44/0/1/35 | 0/4 | 0/3 | 1/24 | 0/24 |

Question ids:

- text_rag+claim_check / phi4:14b-q4_K_M:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-b0ec7e4ceb58
  - correct controls rejected: q-a9a5698da78f
  - correct controls downgraded: q-0173af6c9bb0, q-0ee9b1234bef, q-2c89558726b2
- text_rag+entity_check / phi4:14b-q4_K_M:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour missed: q-066a43114329, q-3e94c79fe6ec, q-b0ec7e4ceb58
  - correct controls rejected: q-539c335a9b20
