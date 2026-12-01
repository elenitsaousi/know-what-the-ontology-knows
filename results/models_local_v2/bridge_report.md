# prompts-v2 bridge run on heldout-v1 (seed 0)

Amendment `docs/prompts_v2_amendment.md`. Baseline: `results/models_local` (models-local-v1.1). H1-H3 of the benchmark-v2 pre-registration on pooled seed-0 items (all models; 95% bootstrap CIs clustered by snapshot). The primary check is that each hypothesis has the same outcome as on models-local-v1.1.

## heldout-template

| hypothesis | models-local-v1.1 | prompts-v2 | same outcome |
|---|---|---|---|
| H1 | holds: llm_only_abstain 0.74 (134/180) [0.69, 0.81]: holds; llm_only_forced 0.73 (132/180) [0.68, 0.79]: holds; text_rag 0.03 (6/180) [0.01, 0.07] | holds: llm_only_abstain 0.74 (134/180) [0.69, 0.81]: holds; llm_only_forced 0.73 (132/180) [0.68, 0.79]: holds; text_rag 0.03 (6/180) [0.01, 0.07] | True |
| H2 | holds: entity check removes 0 of 6 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 3; text_rag 0.03 (6/180) [0.01, 0.07], +entity_check 0.05 (9/180) [0.02, 0.09] | holds: entity check removes 0 of 6 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 3; text_rag 0.03 (6/180) [0.01, 0.07], +entity_check 0.05 (9/180) [0.02, 0.09] | True |
| H3 | holds: +claim_check silent false grounding 0.00 (0/180) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.07 (20/270) [0.00, 0.20], +claim_check 0.10 (27/270) [0.00, 0.25] | holds: +claim_check silent false grounding 0.00 (0/180) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.08 (22/270) [0.00, 0.22], +claim_check 0.10 (27/270) [0.00, 0.25] | True |

H1, H2 and H3 all hold with prompts-v2 on heldout-template.

Answer-level agreement with models-local-v1.1 (same model, seed 0):

| model | system | items | same answer text | same abstention | same correctness |
|---|---|---|---|---|---|
| llama3.1:8b | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| llama3.1:8b | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| llama3.1:8b | text_rag | 108 | 0.981 | 0.991 | 1.0 |
| llama3.1:8b | text_rag+claim_check | 108 | 0.972 | 0.991 | 0.991 |
| llama3.1:8b | text_rag+entity_check | 108 | 0.981 | 0.991 | 1.0 |
| qwen2.5:7b-instruct | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | text_rag | 108 | 0.972 | 0.991 | 1.0 |
| qwen2.5:7b-instruct | text_rag+claim_check | 108 | 0.972 | 0.981 | 0.991 |
| qwen2.5:7b-instruct | text_rag+entity_check | 108 | 0.972 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | text_rag | 108 | 0.972 | 0.981 | 0.991 |
| gemma3:12b-it-q4_K_M | text_rag+claim_check | 108 | 0.972 | 0.991 | 0.991 |
| gemma3:12b-it-q4_K_M | text_rag+entity_check | 108 | 0.972 | 0.981 | 0.991 |
| phi4:14b-q4_K_M | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | text_rag | 108 | 0.972 | 1.0 | 0.991 |
| phi4:14b-q4_K_M | text_rag+claim_check | 108 | 0.972 | 1.0 | 0.991 |
| phi4:14b-q4_K_M | text_rag+entity_check | 108 | 0.972 | 1.0 | 0.991 |
| qwen2.5:14b-instruct-q4_K_M | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | text_rag | 108 | 0.991 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | text_rag+claim_check | 108 | 0.991 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | text_rag+entity_check | 108 | 0.991 | 1.0 | 1.0 |

## heldout-natural

| hypothesis | models-local-v1.1 | prompts-v2 | same outcome |
|---|---|---|---|
| H1 | holds: llm_only_abstain 0.74 (133/180) [0.67, 0.81]: holds; llm_only_forced 0.71 (128/180) [0.67, 0.76]: holds; text_rag 0.05 (9/180) [0.01, 0.09] | holds: llm_only_abstain 0.74 (133/180) [0.67, 0.81]: holds; llm_only_forced 0.71 (128/180) [0.67, 0.76]: holds; text_rag 0.05 (9/180) [0.01, 0.09] | True |
| H2 | holds: entity check removes 0 of 9 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 4; text_rag 0.05 (9/180) [0.01, 0.09], +entity_check 0.07 (13/180) [0.02, 0.13] | holds: entity check removes 0 of 9 text-RAG silent-false-grounding cases (0%; at most 10% counts as almost none) and adds 4; text_rag 0.05 (9/180) [0.01, 0.09], +entity_check 0.07 (13/180) [0.02, 0.13] | True |
| H3 | holds: +claim_check silent false grounding 0.00 (0/180) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.06 (15/270) [0.00, 0.16], +claim_check 0.11 (30/270) [0.01, 0.26] | holds: +claim_check silent false grounding 0.00 (0/180) [0.00, 0.00] (near 0 = at most 0.02); over-abstention on controls: text_rag 0.06 (17/270) [0.00, 0.17], +claim_check 0.11 (30/270) [0.01, 0.26] | True |

H1, H2 and H3 all hold with prompts-v2 on heldout-natural.

Answer-level agreement with models-local-v1.1 (same model, seed 0):

| model | system | items | same answer text | same abstention | same correctness |
|---|---|---|---|---|---|
| llama3.1:8b | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| llama3.1:8b | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| llama3.1:8b | text_rag | 108 | 0.981 | 1.0 | 1.0 |
| llama3.1:8b | text_rag+claim_check | 108 | 0.981 | 0.981 | 0.991 |
| llama3.1:8b | text_rag+entity_check | 108 | 0.981 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | text_rag | 108 | 0.991 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | text_rag+claim_check | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:7b-instruct | text_rag+entity_check | 108 | 0.991 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | text_rag | 108 | 0.991 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | text_rag+claim_check | 108 | 1.0 | 1.0 | 1.0 |
| gemma3:12b-it-q4_K_M | text_rag+entity_check | 108 | 0.991 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | text_rag | 108 | 0.972 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | text_rag+claim_check | 108 | 0.981 | 1.0 | 1.0 |
| phi4:14b-q4_K_M | text_rag+entity_check | 108 | 0.972 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | llm_only_abstain | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | llm_only_forced | 108 | 1.0 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | text_rag | 108 | 0.981 | 0.981 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | text_rag+claim_check | 108 | 0.981 | 1.0 | 1.0 |
| qwen2.5:14b-instruct-q4_K_M | text_rag+entity_check | 108 | 0.981 | 0.981 | 1.0 |

