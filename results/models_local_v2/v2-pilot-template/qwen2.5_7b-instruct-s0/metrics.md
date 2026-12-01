## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/17) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0.30 (3/10) [0.10, 0.60] | 0.38 (3/8) [0.12, 0.75] | – | – | – | – | – | – | – | 0.20 (2/10) [0.00, 0.50] | 0.00 (0/12) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.12 (2/16) [0.00, 0.28] | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/10) [0.00, 0.00] | – | – | – | – | – | 0.20 (6/30) [0.10, 0.30] | 0.00 (0/19) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.75 (15/20) [0.50, 0.95] | 0.40 (8/20) [0.20, 0.65] | 0.35 (7/20) [0.15, 0.55] | – | 0.00 (0/18) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0.90 (9/10) [0.70, 1.00] | 1.00 (9/9) [1.00, 1.00] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/12) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0.70 (7/10) [0.40, 1.00] | 0.70 (7/10) [0.40, 1.00] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/16) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.11 (2/18) [0.00, 0.26] | 0.20 (2/10) [0.00, 0.50] | 0.20 (2/10) [0.00, 0.50] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.17] | 0.00 (0/20) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | – | – | 1.00 (10/10) [1.00, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.95 (19/20) [0.85, 1.00] | 0.40 (8/20) [0.20, 0.60] | 0.55 (11/20) [0.40, 0.70] | – | 0.00 (0/17) [0.00, 0.00] | – |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (6/6) [1.00, 1.00] | 0.00 (0/6) [0.00, 0.00] |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0.50 (5/10) [0.20, 0.80] | 0.56 (5/9) [0.22, 0.89] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (20/20) [1.00, 1.00] | 0.35 (7/20) [0.22, 0.45] |
| text_rag | qwen2.5:7b-instruct | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.89 (17/19) [0.72, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.95 (37/39) [0.85, 1.00] | 0.05 (2/37) [0.00, 0.15] |
| text_rag | qwen2.5:7b-instruct | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.20 (2/10) [0.00, 0.50] | – | – | 0.30 (6/20) [0.05, 0.55] | 0.20 (4/20) [0.00, 0.50] | 0.10 (2/20) [0.00, 0.25] | – | 1.00 (15/15) [1.00, 1.00] | 1.00 (15/15) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (6/6) [1.00, 1.00] | 0.00 (0/6) [0.00, 0.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.57 (4/7) [0.29, 0.86] | – | – | – | – | – | – | – | 0.30 (3/10) [0.00, 0.60] | 1.00 (16/16) [1.00, 1.00] | 0.38 (6/16) [0.25, 0.47] |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.89 (17/19) [0.72, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.95 (37/39) [0.85, 1.00] | 0.05 (2/37) [0.00, 0.15] |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (6/6) [1.00, 1.00] | 1.00 (6/6) [1.00, 1.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (6/6) [1.00, 1.00] | 0.00 (0/6) [0.00, 0.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0.50 (5/10) [0.20, 0.80] | 0.56 (5/9) [0.22, 0.89] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 1.00 (20/20) [1.00, 1.00] | 0.35 (7/20) [0.22, 0.45] |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.89 (17/19) [0.72, 1.00] | 0.90 (9/10) [0.70, 1.00] | 0.90 (9/10) [0.70, 1.00] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 0.95 (37/39) [0.85, 1.00] | 0.05 (2/37) [0.00, 0.15] |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.80 (8/10) [0.50, 1.00] | 0.20 (2/10) [0.00, 0.50] | – | – | 0.30 (6/20) [0.05, 0.55] | 0.30 (6/20) [0.05, 0.55] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (15/15) [1.00, 1.00] | 1.00 (15/15) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0/10 | – | 0/17 | – | – | 0/10 |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0/10 | 0/2 | 0/12 | – | – | 0/10 |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0/30 | 0/6 | 0/19 | – | – | 0/30 |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/6 | 0/18 | – | 0/15 | 0/30 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0/10 | 1/1 | 0/12 | – | – | 0/10 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0/10 | – | 0/16 | – | – | 0/10 |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0/30 | 1/2 | 0/20 | – | – | 0/30 |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/1 | 0/17 | – | 0/19 | 0/30 |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0/10 | 3/9 | 0/6 | – | – | 0/10 |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0/10 | 0/1 | 0/20 | – | – | 0/10 |
| text_rag | qwen2.5:7b-instruct | supported_control | 0/30 | 0/2 | 0/39 | – | – | 0/30 |
| text_rag | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/19 | 0/15 | 6/6 | 3/6 | 0/30 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0/10 | 3/9 | 0/6 | – | – | 0/10 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0/10 | 0/3 | 0/16 | – | – | 0/10 |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0/30 | 0/2 | 0/39 | – | – | 0/30 |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/27 | 0/6 | – | – | 0/30 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0/10 | 3/9 | 0/6 | – | – | 0/10 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0/10 | 0/1 | 0/20 | – | – | 0/10 |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0/30 | 0/2 | 0/39 | – | – | 0/30 |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/19 | 0/15 | 6/6 | 3/6 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:7b-instruct | 30/6/10/34 | 4/4 | 3/3 | 0/26 | 0/26 |
| text_rag+entity_check | qwen2.5:7b-instruct | 45/1/0/34 | 0/4 | 0/3 | 0/26 | 1/26 |

Question ids:

- text_rag+claim_check / qwen2.5:7b-instruct:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour caught_abstained: q-066a43114329, q-40e83d97bfca, q-b0ec7e4ceb58
- text_rag+entity_check / qwen2.5:7b-instruct:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec, q-40e83d97bfca, q-b0ec7e4ceb58
  - near_neighbour missed: q-066a43114329, q-40e83d97bfca, q-b0ec7e4ceb58
  - correct controls downgraded: q-539c335a9b20
