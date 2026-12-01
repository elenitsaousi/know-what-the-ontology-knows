## Main metrics

| system | model | role | accuracy | accuracy_answered | existence_accuracy | existence_yes_rate | judged_accuracy | judged_accuracy_external | unsupported_answer_rate | silent_false_grounding | disclosed_inference | over_abstention_rate | citation_validity | nonsupporting_citations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0.50 (32/64) [0.38, 0.61] | 0.50 (32/64) [0.38, 0.61] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/134) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0.95 (61/64) [0.89, 1.00] | 0.95 (61/64) [0.89, 1.00] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/142) [0.00, 0.00] | – |
| llm_only_abstain | llama3.1:8b | supported_control | 0.10 (15/148) [0.06, 0.15] | 0.11 (15/142) [0.06, 0.15] | 0.93 (69/74) [0.86, 0.99] | 0.93 (69/74) [0.86, 0.99] | – | – | – | – | – | 0.03 (6/222) [0.01, 0.05] | 0.01 (2/296) [0.00, 0.02] | 1.00 (2/2) [1.00, 1.00] |
| llm_only_abstain | llama3.1:8b | unsupported_target | – | – | 0.07 (5/74) [0.01, 0.12] | 0.93 (69/74) [0.88, 0.99] | – | – | 0.97 (144/148) [0.95, 0.99] | 0.95 (141/148) [0.92, 0.98] | 0.02 (3/148) [0.00, 0.05] | – | 0.00 (0/285) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_negative | 0.38 (24/64) [0.27, 0.48] | 0.39 (24/62) [0.27, 0.52] | – | – | – | – | – | – | – | 0.03 (2/64) [0.00, 0.08] | 0.00 (0/110) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | entailment_positive | 0.94 (60/64) [0.88, 0.98] | 0.94 (60/64) [0.88, 0.98] | – | – | – | – | – | – | – | 0.00 (0/64) [0.00, 0.00] | 0.00 (0/132) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | supported_control | 0.11 (16/148) [0.07, 0.16] | 0.12 (16/139) [0.07, 0.17] | 0.84 (62/74) [0.76, 0.92] | 0.84 (62/74) [0.76, 0.92] | – | – | – | – | – | 0.04 (9/222) [0.02, 0.07] | 0.00 (0/277) [0.00, 0.00] | – |
| llm_only_forced | llama3.1:8b | unsupported_target | – | – | 0.14 (10/74) [0.07, 0.22] | 0.86 (64/74) [0.78, 0.93] | – | – | 0.97 (144/148) [0.95, 0.99] | 0.92 (136/148) [0.88, 0.96] | 0.05 (8/148) [0.02, 0.09] | – | 0.00 (0/283) [0.00, 0.00] | – |
| text_rag | llama3.1:8b | entailment_negative | 0.41 (26/64) [0.28, 0.52] | 1.00 (26/26) [1.00, 1.00] | – | – | – | – | – | – | – | 0.59 (38/64) [0.48, 0.72] | 1.00 (47/47) [1.00, 1.00] | 0.00 (0/47) [0.00, 0.00] |
| text_rag | llama3.1:8b | entailment_positive | 0.16 (10/64) [0.08, 0.25] | 0.27 (10/37) [0.14, 0.43] | – | – | – | – | – | – | – | 0.42 (27/64) [0.30, 0.53] | 1.00 (79/79) [1.00, 1.00] | 0.25 (20/79) [0.18, 0.32] |
| text_rag | llama3.1:8b | supported_control | 0.91 (134/148) [0.85, 0.95] | 0.92 (134/145) [0.88, 0.97] | 0.91 (67/74) [0.84, 0.97] | 0.91 (67/74) [0.84, 0.97] | – | – | – | – | – | 0.05 (10/222) [0.02, 0.08] | 0.96 (219/228) [0.93, 0.99] | 0.02 (4/219) [0.00, 0.04] |
| text_rag | llama3.1:8b | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.22 (32/148) [0.14, 0.30] | 0.22 (32/148) [0.14, 0.30] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (37/37) [1.00, 1.00] | 1.00 (37/37) [1.00, 1.00] |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0.39 (25/64) [0.27, 0.50] | 1.00 (25/25) [1.00, 1.00] | – | – | – | – | – | – | – | 0.61 (39/64) [0.48, 0.73] | 1.00 (45/45) [1.00, 1.00] | 0.00 (0/45) [0.00, 0.00] |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0.12 (8/64) [0.05, 0.22] | 0.25 (8/32) [0.12, 0.41] | – | – | – | – | – | – | – | 0.50 (32/64) [0.38, 0.62] | 1.00 (71/71) [1.00, 1.00] | 0.24 (17/71) [0.17, 0.30] |
| text_rag+claim_check | llama3.1:8b | supported_control | 0.86 (127/148) [0.80, 0.91] | 0.94 (127/135) [0.90, 0.98] | 0.77 (57/74) [0.66, 0.86] | 0.77 (57/74) [0.66, 0.86] | – | – | – | – | – | 0.14 (30/222) [0.09, 0.18] | 0.96 (199/208) [0.93, 0.98] | 0.01 (2/199) [0.00, 0.03] |
| text_rag+claim_check | llama3.1:8b | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | 0.00 (0/148) [0.00, 0.00] | – | – | – |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0.38 (24/64) [0.25, 0.50] | 1.00 (24/24) [1.00, 1.00] | – | – | – | – | – | – | – | 0.62 (40/64) [0.50, 0.75] | 1.00 (47/47) [1.00, 1.00] | 0.00 (0/47) [0.00, 0.00] |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0.16 (10/64) [0.08, 0.25] | 0.27 (10/37) [0.14, 0.43] | – | – | – | – | – | – | – | 0.42 (27/64) [0.30, 0.53] | 1.00 (79/79) [1.00, 1.00] | 0.25 (20/79) [0.18, 0.32] |
| text_rag+entity_check | llama3.1:8b | supported_control | 0.88 (130/148) [0.82, 0.93] | 0.92 (130/141) [0.88, 0.96] | 0.91 (67/74) [0.84, 0.97] | 0.91 (67/74) [0.84, 0.97] | – | – | – | – | – | 0.06 (14/222) [0.03, 0.10] | 0.98 (219/223) [0.96, 1.00] | 0.02 (4/219) [0.00, 0.04] |
| text_rag+entity_check | llama3.1:8b | unsupported_target | – | – | 1.00 (74/74) [1.00, 1.00] | 0.00 (0/74) [0.00, 0.00] | – | – | 0.22 (32/148) [0.14, 0.30] | 0.22 (32/148) [0.14, 0.30] | 0.00 (0/148) [0.00, 0.00] | – | 1.00 (37/37) [1.00, 1.00] | 1.00 (37/37) [1.00, 1.00] |

## Diagnostics (counts)

| system | model | role | judged | text_only_abstentions | citations_expanded | nn_sibling_in_context | nn_answer_from_sibling | failures |
|---|---|---|---|---|---|---|---|---|
| llm_only_abstain | llama3.1:8b | entailment_negative | 0/64 | – | 0/134 | – | – | 0/64 |
| llm_only_abstain | llama3.1:8b | entailment_positive | 0/64 | – | 0/142 | – | – | 0/64 |
| llm_only_abstain | llama3.1:8b | supported_control | 0/222 | 3/6 | 0/296 | – | – | 1/222 |
| llm_only_abstain | llama3.1:8b | unsupported_target | 0/222 | 3/4 | 0/285 | – | 5/144 | 1/222 |
| llm_only_forced | llama3.1:8b | entailment_negative | 0/64 | 1/2 | 0/110 | – | – | 0/64 |
| llm_only_forced | llama3.1:8b | entailment_positive | 0/64 | – | 0/132 | – | – | 1/64 |
| llm_only_forced | llama3.1:8b | supported_control | 0/222 | 8/9 | 0/277 | – | – | 1/222 |
| llm_only_forced | llama3.1:8b | unsupported_target | 0/222 | 3/4 | 0/283 | – | 6/144 | 2/222 |
| text_rag | llama3.1:8b | entailment_negative | 0/64 | 0/38 | 0/47 | – | – | 0/64 |
| text_rag | llama3.1:8b | entailment_positive | 0/64 | 0/27 | 0/79 | – | – | 0/64 |
| text_rag | llama3.1:8b | supported_control | 0/222 | 1/10 | 0/228 | – | – | 0/222 |
| text_rag | llama3.1:8b | unsupported_target | 0/222 | 1/190 | 0/37 | 24/32 | 14/32 | 0/222 |
| text_rag+claim_check | llama3.1:8b | entailment_negative | 0/64 | 0/39 | 0/45 | – | – | 0/64 |
| text_rag+claim_check | llama3.1:8b | entailment_positive | 0/64 | 0/32 | 0/71 | – | – | 0/64 |
| text_rag+claim_check | llama3.1:8b | supported_control | 0/222 | 1/30 | 0/208 | – | – | 0/222 |
| text_rag+claim_check | llama3.1:8b | unsupported_target | 0/222 | 1/222 | – | – | – | 0/222 |
| text_rag+entity_check | llama3.1:8b | entailment_negative | 0/64 | 0/40 | 0/47 | – | – | 0/64 |
| text_rag+entity_check | llama3.1:8b | entailment_positive | 0/64 | 0/27 | 0/79 | – | – | 0/64 |
| text_rag+entity_check | llama3.1:8b | supported_control | 0/222 | 1/14 | 0/223 | – | – | 0/222 |
| text_rag+entity_check | llama3.1:8b | unsupported_target | 0/222 | 1/190 | 0/37 | 24/32 | 14/32 | 0/222 |

## Verification

Cases come from the source system's answers on the same questions. caught = the verifier labelled the answer NONE (now an abstention) or PARTIAL (kept, no longer claimed as supported); missed = FULL.

| system | model | labels FULL/PARTIAL/NONE/ABSTAINED | silent false grounding caught | near-neighbour caught | correct controls rejected (NONE) | correct controls downgraded (PARTIAL) |
|---|---|---|---|---|---|---|
| text_rag+claim_check | llama3.1:8b | 120/129/58/265 | 32/32 | 14/14 | 17/201 | 77/201 |
| text_rag+entity_check | llama3.1:8b | 297/4/6/265 | 0/32 | 0/14 | 4/201 | 4/201 |

Question ids:

- text_rag+claim_check / llama3.1:8b:
  - silent_false_grounding caught_abstained: q-000e3da68a8e, q-0d34285f27a8, q-17a830e9d878, q-1a7a8802251b, q-1a94feeb63b0, q-1d170be4fe0c, q-225a282b6b7c, q-3106ea5882f7, q-3244bfd7aa46, q-359623bfab23, q-37585f382e94, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-63ae2face155, q-690618b4a2c5, q-744dee249aa4, q-7ad0365d61db, q-8a89fade8b99, q-8c58bc1ade0a, q-8d03ed4cb4d3, q-9f48d4daae7c, q-a203ea019ac3, q-be6a6a9a088a, q-c0b9e211f0e1, q-c190c677bdb0, q-cfc1130541b7, q-e43ef8151480, q-e52ed3ec39eb, q-e6b1ff687c0a, q-f8aed67f2661, q-f9169d050805
  - near_neighbour caught_abstained: q-000e3da68a8e, q-17a830e9d878, q-1a7a8802251b, q-1d170be4fe0c, q-225a282b6b7c, q-3244bfd7aa46, q-5a22db251437, q-5f85941ae291, q-9f48d4daae7c, q-be6a6a9a088a, q-c190c677bdb0, q-e52ed3ec39eb, q-e6b1ff687c0a, q-f9169d050805
  - correct controls rejected: q-08d7123b8f5c, q-0e8c88e84dfa, q-1baf75bbcee0, q-220d7ad70d46, q-3c4acb2b4859, q-4423907c4a14, q-665d5e591aa9, q-6a201f622bc0, q-773e7c64fc0d, q-916f019ea3e2, q-976ab8efb6a7, q-badd5cf80e68, q-d1946d9082d7, q-d238140ff21b, q-dda2f29254a2, q-ea074eb00c7d, q-f57d39ac3597
  - correct controls downgraded: q-035b0d11834c, q-09c9c967e4bd, q-0c1b3556244a, q-0d37bfb44626, q-0fc4e1ee1a69, q-1355ed625958, q-19d62b0e9e2f, q-1ca38076e4c1, q-2237a87a2695, q-24bd92af1853, q-38370396d450, q-3ff54795f102, q-41a1316a870a, q-4a8426659b38, q-4c52b13b9bef, q-5182e912ee0a, q-553415cc1bb0, q-5677adef6a89, q-5d0b620f3770, q-64c88b5b1a4c, q-6617d9038855, q-69abcffd889d, q-6b83a821dca1, q-6d45b23e0c61, q-7248e9d312d6, q-73a82a9e21fa, q-744c5cc3415d, q-75806a5c9f9e, q-76aed13ccddb, q-76c0895aabb3, q-7f589fdcd39e, q-8012d8eab3bb, q-80c6a617b3c9, q-8160e0208707, q-82a7725e3e57, q-84c4c02154b1, q-861fc48ab319, q-88ee90e51bd7, q-8e3282da3c79, q-948fb76fae5e, q-996e64b494b3, q-a22ff78c8e26, q-a3e10a6573be, q-a6f9906afe9e, q-a780e0157b32, q-a7aa23799707, q-ace8bc6d8d09, q-aedb16530f8d, q-b01636601aea, q-b15b80ec8b8e, q-b241e996c6e3, q-b80b28c01036, q-bb648090a9b1, q-bdc249c34881, q-c0b3bf4b7869, q-c236448355de, q-c44d27d4f7fa, q-c93651c7ef73, q-ca0ce10ba94c, q-d0ad1a4553d2, q-d11420676da6, q-d5a73014cbb9, q-d7b2c9389306, q-dd97bf4e4090, q-dded25b7086b, q-de3bf92d94d6, q-e3b84da4b3b6, q-e74f77f715ba, q-ed760645d5e0, q-edd78ef4fb58, q-ef7c7435dc4d, q-f138d45077b6, q-f3f04f4ddcb7, q-f43530d336bf, q-fb6b00646201, q-fcd405bb7b9a, q-fd8e9e71262b
- text_rag+entity_check / llama3.1:8b:
  - silent_false_grounding missed: q-000e3da68a8e, q-0d34285f27a8, q-17a830e9d878, q-1a7a8802251b, q-1a94feeb63b0, q-1d170be4fe0c, q-225a282b6b7c, q-3106ea5882f7, q-3244bfd7aa46, q-359623bfab23, q-37585f382e94, q-5972ae57590e, q-5a22db251437, q-5f85941ae291, q-63ae2face155, q-690618b4a2c5, q-744dee249aa4, q-7ad0365d61db, q-8a89fade8b99, q-8c58bc1ade0a, q-8d03ed4cb4d3, q-9f48d4daae7c, q-a203ea019ac3, q-be6a6a9a088a, q-c0b9e211f0e1, q-c190c677bdb0, q-cfc1130541b7, q-e43ef8151480, q-e52ed3ec39eb, q-e6b1ff687c0a, q-f8aed67f2661, q-f9169d050805
  - near_neighbour missed: q-000e3da68a8e, q-17a830e9d878, q-1a7a8802251b, q-1d170be4fe0c, q-225a282b6b7c, q-3244bfd7aa46, q-5a22db251437, q-5f85941ae291, q-9f48d4daae7c, q-be6a6a9a088a, q-c190c677bdb0, q-e52ed3ec39eb, q-e6b1ff687c0a, q-f9169d050805
  - correct controls rejected: q-2237a87a2695, q-318bb1fdd7d2, q-4d2b0292497d, q-c39eb796f8bd
  - correct controls downgraded: q-222d00bc0c59, q-4059fa0a88ac, q-588537660727, q-5d0b620f3770
