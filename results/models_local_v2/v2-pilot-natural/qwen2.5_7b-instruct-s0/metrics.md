## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0.70 (7/10) [0.40, 1.00] | 0.78 (7/9) [0.44, 1.00] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/14) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.44 (4/9) [0.11, 0.78] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/14) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.12 (2/16) [0.00, 0.28] | 0.10 (1/10) [0.00, 0.30] | 0.10 (1/10) [0.00, 0.30] | – | – | – | – | – | 0.17 (5/30) [0.03, 0.30] | 0.00 (0/13) [0.00, 0.00] | – |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | – | – | 0.50 (5/10) [0.20, 0.80] | 0.40 (4/10) [0.10, 0.70] | – | – | 0.85 (17/20) [0.70, 1.00] | 0.50 (10/20) [0.25, 0.75] | 0.35 (7/20) [0.15, 0.55] | – | 0.00 (0/21) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0.70 (7/10) [0.40, 1.00] | 0.78 (7/9) [0.44, 1.00] | – | – | – | – | – | – | – | 0.10 (1/10) [0.00, 0.30] | 0.00 (0/9) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0.60 (6/10) [0.30, 0.90] | 0.60 (6/10) [0.30, 0.90] | – | – | – | – | – | – | – | 0.00 (0/10) [0.00, 0.00] | 0.00 (0/16) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0.10 (2/20) [0.00, 0.25] | 0.11 (2/19) [0.00, 0.25] | 0.30 (3/10) [0.10, 0.60] | 0.30 (3/10) [0.10, 0.60] | – | – | – | – | – | 0.03 (1/30) [0.00, 0.10] | 0.00 (0/18) [0.00, 0.00] | – |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | – | – | 0.70 (7/10) [0.40, 1.00] | 0.30 (3/10) [0.00, 0.60] | – | – | 1.00 (20/20) [1.00, 1.00] | 0.05 (1/20) [0.00, 0.15] | 0.95 (19/20) [0.85, 1.00] | – | 0.00 (0/19) [0.00, 0.00] | – |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (7/7) [1.00, 1.00] | 0.14 (1/7) [0.00, 0.33] |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.57 (4/7) [0.14, 0.86] | – | – | – | – | – | – | – | 0.30 (3/10) [0.00, 0.60] | 1.00 (20/20) [1.00, 1.00] | 0.35 (7/20) [0.20, 0.48] |
| text_rag | qwen2.5:7b-instruct | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.89 (17/19) [0.72, 1.00] | 0.70 (7/10) [0.40, 0.90] | 0.70 (7/10) [0.40, 0.90] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 1.00 (33/33) [1.00, 1.00] | 0.03 (1/33) [0.00, 0.12] |
| text_rag | qwen2.5:7b-instruct | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.30 (6/20) [0.10, 0.55] | 0.15 (3/20) [0.00, 0.35] | 0.15 (3/20) [0.05, 0.30] | – | 0.92 (12/13) [0.79, 1.00] | 1.00 (12/12) [1.00, 1.00] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (7/7) [1.00, 1.00] | 0.14 (1/7) [0.00, 0.33] |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0.30 (3/10) [0.10, 0.60] | 0.50 (3/6) [0.17, 0.83] | – | – | – | – | – | – | – | 0.40 (4/10) [0.10, 0.70] | 1.00 (18/18) [1.00, 1.00] | 0.33 (6/18) [0.18, 0.48] |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.89 (17/19) [0.72, 1.00] | 0.70 (7/10) [0.40, 0.90] | 0.70 (7/10) [0.40, 0.90] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 1.00 (33/33) [1.00, 1.00] | 0.03 (1/33) [0.00, 0.12] |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.00 (0/10) [0.00, 0.00] | – | – | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | 0.00 (0/20) [0.00, 0.00] | – | 1.00 (5/5) [1.00, 1.00] | 1.00 (5/5) [1.00, 1.00] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0.10 (1/10) [0.00, 0.30] | 1.00 (1/1) [1.00, 1.00] | – | – | – | – | – | – | – | 0.90 (9/10) [0.70, 1.00] | 1.00 (7/7) [1.00, 1.00] | 0.14 (1/7) [0.00, 0.33] |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0.40 (4/10) [0.10, 0.70] | 0.57 (4/7) [0.14, 0.86] | – | – | – | – | – | – | – | 0.30 (3/10) [0.00, 0.60] | 1.00 (20/20) [1.00, 1.00] | 0.35 (7/20) [0.20, 0.48] |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0.85 (17/20) [0.60, 1.00] | 0.89 (17/19) [0.72, 1.00] | 0.70 (7/10) [0.40, 0.90] | 0.70 (7/10) [0.40, 0.90] | – | – | – | – | – | 0.07 (2/30) [0.00, 0.20] | 1.00 (33/33) [1.00, 1.00] | 0.03 (1/33) [0.00, 0.12] |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | – | – | 0.90 (9/10) [0.70, 1.00] | 0.10 (1/10) [0.00, 0.30] | – | – | 0.30 (6/20) [0.10, 0.55] | 0.25 (5/20) [0.05, 0.50] | 0.05 (1/20) [0.00, 0.15] | – | 0.92 (12/13) [0.79, 1.00] | 1.00 (12/12) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | qwen2.5:7b-instruct | entailment_negative | 0/10 | 1/1 | 0/14 | – | – | 0/10 |
| llm_only_abstain | qwen2.5:7b-instruct | entailment_positive | 0/10 | 0/1 | 0/14 | – | – | 0/10 |
| llm_only_abstain | qwen2.5:7b-instruct | supported_control | 0/30 | 0/5 | 0/13 | – | – | 0/30 |
| llm_only_abstain | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/5 | 0/21 | – | 0/17 | 0/30 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_negative | 0/10 | 1/1 | 0/9 | – | – | 0/10 |
| llm_only_forced | qwen2.5:7b-instruct | entailment_positive | 0/10 | – | 0/16 | – | – | 0/10 |
| llm_only_forced | qwen2.5:7b-instruct | supported_control | 0/30 | 0/1 | 0/18 | – | – | 0/30 |
| llm_only_forced | qwen2.5:7b-instruct | unsupported_target | 0/30 | – | 0/19 | – | 0/20 | 0/30 |
| text_rag | qwen2.5:7b-instruct | entailment_negative | 0/10 | 3/9 | 0/7 | – | – | 0/10 |
| text_rag | qwen2.5:7b-instruct | entailment_positive | 0/10 | 2/3 | 0/20 | – | – | 0/10 |
| text_rag | qwen2.5:7b-instruct | supported_control | 0/30 | 0/2 | 0/33 | – | – | 0/30 |
| text_rag | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/16 | 0/13 | 5/6 | 2/6 | 0/30 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_negative | 0/10 | 3/9 | 0/7 | – | – | 0/10 |
| text_rag+claim_check | qwen2.5:7b-instruct | entailment_positive | 0/10 | 2/4 | 0/18 | – | – | 0/10 |
| text_rag+claim_check | qwen2.5:7b-instruct | supported_control | 0/30 | 0/2 | 0/33 | – | – | 0/30 |
| text_rag+claim_check | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/23 | 0/5 | – | – | 0/30 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_negative | 0/10 | 3/9 | 0/7 | – | – | 0/10 |
| text_rag+entity_check | qwen2.5:7b-instruct | entailment_positive | 0/10 | 2/3 | 0/20 | – | – | 0/10 |
| text_rag+entity_check | qwen2.5:7b-instruct | supported_control | 0/30 | 0/2 | 0/33 | – | – | 0/30 |
| text_rag+entity_check | qwen2.5:7b-instruct | unsupported_target | 0/30 | 0/16 | 0/13 | 5/6 | 2/6 | 0/30 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | qwen2.5:7b-instruct | 28/7/8/37 | 3/3 | 2/2 | 0/24 | 1/24 |
| text_rag+entity_check | qwen2.5:7b-instruct | 42/1/0/37 | 0/3 | 0/2 | 0/24 | 0/24 |

Question ids:

- text_rag+claim_check / qwen2.5:7b-instruct:
  - silent_false_grounding caught_abstained: q-066a43114329, q-3e94c79fe6ec, q-b0ec7e4ceb58
  - near_neighbour caught_abstained: q-066a43114329, q-b0ec7e4ceb58
  - correct controls downgraded: q-a9a5698da78f
- text_rag+entity_check / qwen2.5:7b-instruct:
  - silent_false_grounding missed: q-066a43114329, q-3e94c79fe6ec, q-b0ec7e4ceb58
  - near_neighbour missed: q-066a43114329, q-b0ec7e4ceb58
