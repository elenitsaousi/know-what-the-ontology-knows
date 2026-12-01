Definition accuracy: string match vs human judgement

Sample: 50 answers (results/definition_judging.csv, seed 'definition-judging|2026-10-20|0').

| string match \ human | correct | incorrect |
|---|---|---|
| correct | 26 | 0 |
| incorrect | 20 | 4 |

Agreement 0.60, Cohen's kappa 0.17.

| ontology | answers | string-match accuracy | corrected accuracy |
|---|---|---|---|
| FIBO | 250 | 0.896 | 1.000 |
| IOF | 250 | 0.908 | 0.958 |
| SAREF | 240 | 0.833 | 0.946 |
| all | 740 | 0.880 | 0.968 |

Corrected accuracy: within each ontology, every answered string-match-correct answer counts with the human-correct rate of the sampled string-match-correct answers of that ontology, every answered string-match-incorrect answer with the human-correct rate of its stratum; abstentions count as incorrect.
