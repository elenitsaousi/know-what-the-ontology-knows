## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0.59 (38/64) [0.47, 0.70] | 0.59 (38/64) [0.47, 0.70] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/144) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0.95 (61/64) [0.89, 1.00] | 0.95 (61/64) [0.89, 1.00] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/144) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | supported_control | 0.12 (18/148) [0.07, 0.18] | 0.12 (18/144) [0.08, 0.18] | 0.99 (73/74) [0.96, 1.00] | 0.99 (73/74) [0.96, 1.00] | – | – | – | – | – | 0.02 (4/222) [0.00, 0.04] | 0.00 (0/291) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | unsupported_target | – | – | 0.01 (1/74) [0.00, 0.04] | 0.97 (72/74) [0.93, 1.00] | – | – | 0.97 (144/148) [0.95, 0.99] | 0.94 (139/148) [0.90, 0.97] | 0.03 (5/148) [0.01, 0.07] | – | 0.00 (0/299) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_negative | 0.45 (29/64) [0.33, 0.58] | 0.45 (29/64) [0.33, 0.58] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/115) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_positive | 0.97 (62/64) [0.92, 1.00] | 0.97 (62/64) [0.92, 1.00] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/137) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | supported_control | 0.12 (18/148) [0.07, 0.17] | 0.12 (18/146) [0.08, 0.17] | 0.78 (58/74) [0.69, 0.88] | 0.78 (58/74) [0.69, 0.88] | – | – | – | – | – | 0.01 (2/222) [0.00, 0.02] | 0.00 (1/244) [0.00, 0.01] | 1.00 (1/1) [1.00, 1.00] |
| llm_only_forced | llama3.1:8b | unsupported_target | – | – | 0.16 (12/74) [0.08, 0.24] | 0.81 (60/74) [0.72, 0.89] | – | – | 0.97 (143/148) [0.93, 0.99] | 0.93 (137/148) [0.89, 0.97] | 0.04 (6/148) [0.01, 0.07] | – | 0.00 (0/254) [0.00, 0.00] | – |
| text_rag | llama3.1:8b | entailment_negative | 0.52 (33/64) [0.39, 0.62] | 1.00 (33/33) [1.00, 1.00] | – | – | – | – | – | – | – | 0.48 (31/64) [0.36, 0.61] | 1.00 (56/56) [1.00, 1.00] | 0.02 (1/56) [0.00, 0.05] |
| text_rag | llama3.1:8b | entailment_positive | 0.16 (10/64) [0.08, 0.25] | 0.25 (10/40) [0.12, 0.38] | – | – | – | – | – | – | – | 0.38 (24/64) [0.27, 0.48] | 1.00 (85/85) [1.00, 1.00] | 0.26 (22/85) [0.19, 0.33] |
| text_rag | llama3.1:8b | supported_control | 0.93 (138/148) [0.89, 0.97] | 0.93 (138/148) [0.89, 0.97] | 0.97 (72/74) [0.93, 1.00] | 0.97 (72/74) [0.93, 1.00] | – | – | – | – | – | 0.00 (1/222) [0.00, 0.01] | 0.96 (236/245) [0.94, 0.99] | 0.03 (6/236) [0.00, 0.08] |
| text_rag | llama3.1:8b | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.17 (25/148) [0.10, 0.24] | 0.16 (23/148) [0.09, 0.22] | 0.01 (2/148) [0.00, 0.03] | – | 0.92 (23/25) [0.80, 1.00] | 1.00 (23/23) [1.00, 1.00] |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0.52 (33/64) [0.39, 0.62] | 1.00 (33/33) [1.00, 1.00] | – | – | – | – | – | – | – | 0.48 (31/64) [0.36, 0.61] | 1.00 (56/56) [1.00, 1.00] | 0.02 (1/56) [0.00, 0.05] |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0.09 (6/64) [0.03, 0.17] | 0.17 (6/35) [0.06, 0.31] | – | – | – | – | – | – | – | 0.45 (29/64) [0.33, 0.58] | 1.00 (76/76) [1.00, 1.00] | 0.26 (20/76) [0.19, 0.34] |
| text_rag+claim_check | llama3.1:8b | supported_control | 0.91 (134/148) [0.85, 0.95] | 0.94 (134/142) [0.90, 0.98] | 0.77 (57/74) [0.68, 0.86] | 0.77 (57/74) [0.68, 0.86] | – | – | – | – | – | 0.10 (23/222) [0.06, 0.15] | 0.96 (214/223) [0.93, 0.99] | 0.02 (5/214) [0.00, 0.07] |
| text_rag+claim_check | llama3.1:8b | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0.45 (29/64) [0.33, 0.58] | 1.00 (29/29) [1.00, 1.00] | – | – | – | – | – | – | – | 0.55 (35/64) [0.42, 0.67] | 1.00 (56/56) [1.00, 1.00] | 0.02 (1/56) [0.00, 0.05] |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0.16 (10/64) [0.08, 0.25] | 0.26 (10/39) [0.13, 0.41] | – | – | – | – | – | – | – | 0.39 (25/64) [0.28, 0.52] | 1.00 (85/85) [1.00, 1.00] | 0.26 (22/85) [0.19, 0.33] |
| text_rag+entity_check | llama3.1:8b | supported_control | 0.92 (136/148) [0.87, 0.96] | 0.93 (136/146) [0.88, 0.97] | 0.97 (72/74) [0.93, 1.00] | 0.97 (72/74) [0.93, 1.00] | – | – | – | – | – | 0.01 (3/222) [0.00, 0.03] | 0.98 (236/242) [0.96, 0.99] | 0.03 (6/236) [0.00, 0.08] |
| text_rag+entity_check | llama3.1:8b | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.15 (22/148) [0.09, 0.22] | 0.14 (21/148) [0.08, 0.21] | 0.01 (1/148) [0.00, 0.02] | – | 0.96 (23/24) [0.87, 1.00] | 1.00 (23/23) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0/64 | – | 0/144 | – | – | 0/64 |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0/64 | – | 0/144 | – | – | 0/64 |
| llm_only_abstain | llama3.1:8b | supported_control | 0/222 | 3/4 | 0/291 | – | – | 1/222 |
| llm_only_abstain | llama3.1:8b | unsupported_target | 0/222 | 3/4 | 0/299 | – | 4/144 | 1/222 |
| llm_only_forced | llama3.1:8b | entailment_negative | 0/64 | – | 0/115 | – | – | 0/64 |
| llm_only_forced | llama3.1:8b | entailment_positive | 0/64 | – | 0/137 | – | – | 0/64 |
| llm_only_forced | llama3.1:8b | supported_control | 0/222 | 2/2 | 0/244 | – | – | 3/222 |
| llm_only_forced | llama3.1:8b | unsupported_target | 0/222 | 4/5 | 0/254 | – | 4/143 | 3/222 |
| text_rag | llama3.1:8b | entailment_negative | 0/64 | 0/31 | 0/56 | – | – | 0/64 |
| text_rag | llama3.1:8b | entailment_positive | 0/64 | 0/24 | 0/85 | – | – | 0/64 |
| text_rag | llama3.1:8b | supported_control | 0/222 | 0/1 | 0/245 | – | – | 0/222 |
| text_rag | llama3.1:8b | unsupported_target | 0/222 | 15/197 | 0/25 | 15/25 | 8/25 | 0/222 |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0/64 | 0/31 | 0/56 | – | – | 0/64 |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0/64 | 0/29 | 0/76 | – | – | 0/64 |
| text_rag+claim_check | llama3.1:8b | supported_control | 0/222 | 0/23 | 0/223 | – | – | 0/222 |
| text_rag+claim_check | llama3.1:8b | unsupported_target | 0/222 | 15/222 | – | – | – | 0/222 |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0/64 | 0/35 | 0/56 | – | – | 0/64 |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0/64 | 0/25 | 0/85 | – | – | 0/64 |
| text_rag+entity_check | llama3.1:8b | supported_control | 0/222 | 0/3 | 0/242 | – | – | 0/222 |
| text_rag+entity_check | llama3.1:8b | unsupported_target | 0/222 | 15/200 | 0/24 | 14/22 | 8/22 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | llama3.1:8b | 141/126/52/253 | 23/23 | 8/8 | 19/210 | 67/210 |
| text_rag+entity_check | llama3.1:8b | 302/7/10/253 | 2/23 | 1/8 | 2/210 | 6/210 |

Question ids:

- text_rag+claim_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-000e3da68a8e, q-1a94feeb63b0, q-359623bfab23, q-37585f382e94, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-60093072d098, q-63ae2face155, q-690618b4a2c5, q-744dee249aa4, q-822b31436e89, q-8c58bc1ade0a, q-9f48d4daae7c, q-a203ea019ac3, q-a81335a30d7b, q-be6a6a9a088a, q-bfdeabfa3ef0, q-c528e2528758, q-cfc1130541b7, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661
  - near_neighbour caught_abstained: q-5a22db251437, q-5f85941ae291, q-63ae2face155, q-a81335a30d7b, q-be6a6a9a088a, q-bfdeabfa3ef0, q-c528e2528758, q-e52ed3ec39eb
  - correct controls rejected: q-08d7123b8f5c, q-09c9c967e4bd, q-0e8c88e84dfa, q-437ec3cbeb17, q-665d5e591aa9, q-75806a5c9f9e, q-7c6170e74834, q-8012d8eab3bb, q-82a7725e3e57, q-a7ce8d18cb7a, q-bb648090a9b1, q-c44d27d4f7fa, q-c8208ddb1689, q-d1946d9082d7, q-d238140ff21b, q-ed75fbd1f0db, q-ef0c83a43c0b, q-f8c458b8c511, q-fcd405bb7b9a
  - correct controls downgraded: q-035b0d11834c, q-04bb64565d18, q-07bf4c0f423c, q-0c1b3556244a, q-0fc4e1ee1a69, q-101dedd7546c, q-1355ed625958, q-168dfe878671, q-19d62b0e9e2f, q-1baf75bbcee0, q-1ca38076e4c1, q-264518742ba0, q-2a0bc5af0cfb, q-310a3a45bb6d, q-3c4acb2b4859, q-3d556241af00, q-3ff54795f102, q-402c4dc14ce3, q-41a1316a870a, q-4a8426659b38, q-5182e912ee0a, q-531cc3ed928b, q-56ac3b077868, q-5d0b620f3770, q-6315e5f8aa99, q-6617d9038855, q-69abcffd889d, q-6b83a821dca1, q-6ba3a32d6186, q-6d45b23e0c61, q-744c5cc3415d, q-76c0895aabb3, q-795009209912, q-7a91eb6601dd, q-7c69efabc3b8, q-7e2d7d4895bb, q-7f589fdcd39e, q-80c6a617b3c9, q-8160e0208707, q-861fc48ab319, q-8dc6766e7ab3, q-8fd6d069e3dc, q-916f019ea3e2, q-a78f827716fd, q-af150441a1f8, q-b01636601aea, q-b15b80ec8b8e, q-badd5cf80e68, q-bdc249c34881, q-c0b3bf4b7869, q-c236448355de, q-d0ad1a4553d2, q-d24f81c10c79, q-d3b0031a0fea, q-d7b2c9389306, q-dd863df92f5c, q-dd97bf4e4090, q-dda2f29254a2, q-de3bf92d94d6, q-e360f5090b73, q-ed760645d5e0, q-eef36f3063c7, q-ef7c7435dc4d, q-f138d45077b6, q-f3f04f4ddcb7, q-f57d39ac3597, q-ff3008fdeeac
- text_rag+entity_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-000e3da68a8e
  - silent_false_grounding caught_downgraded: q-63ae2face155
  - silent_false_grounding missed: q-1a94feeb63b0, q-359623bfab23, q-37585f382e94, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-60093072d098, q-690618b4a2c5, q-744dee249aa4, q-822b31436e89, q-8c58bc1ade0a, q-9f48d4daae7c, q-a203ea019ac3, q-a81335a30d7b, q-be6a6a9a088a, q-bfdeabfa3ef0, q-c528e2528758, q-cfc1130541b7, q-e52ed3ec39eb, q-f89959f7dd24, q-f8aed67f2661
  - near_neighbour caught_downgraded: q-63ae2face155
  - near_neighbour missed: q-5a22db251437, q-5f85941ae291, q-a81335a30d7b, q-be6a6a9a088a, q-bfdeabfa3ef0, q-c528e2528758, q-e52ed3ec39eb
  - correct controls rejected: q-2237a87a2695, q-4d2b0292497d
  - correct controls downgraded: q-222d00bc0c59, q-4059fa0a88ac, q-588537660727, q-5d0b620f3770, q-ace8bc6d8d09, q-fb1bcc02a86f
