# Benchmark v2: counts

## Candidates (before selection)

| ontology | clean | eligible | hard | easy | hard fraction |
|---|---|---|---|---|---|
| SAREF | 135 | 73 | 36 | 37 | 0.493 |
| FIBO | 722 | 648 | 435 | 213 | 0.671 |
| IOF | 251 | 208 | 99 | 109 | 0.476 |

## Roots

| ontology | split | hard | easy | total |
|---|---|---|---|---|
| SAREF | pilot | 2 | 2 | 4 |
| SAREF | heldout | 10 | 14 | 24 |
| FIBO | pilot | 2 | 1 | 3 |
| FIBO | heldout | 12 | 13 | 25 |
| IOF | pilot | 1 | 2 | 3 |
| IOF | heldout | 13 | 12 | 25 |

## Questions (template wording)

| split | ontology | template | role | stratum | questions |
|---|---|---|---|---|---|
| pilot | SAREF | class_existence | supported_control | easy | 2 |
| pilot | SAREF | class_existence | supported_control | hard | 2 |
| pilot | SAREF | class_existence | unsupported_target | easy | 2 |
| pilot | SAREF | class_existence | unsupported_target | hard | 2 |
| pilot | SAREF | definition | supported_control | easy | 2 |
| pilot | SAREF | definition | supported_control | hard | 2 |
| pilot | SAREF | definition | unsupported_target | easy | 2 |
| pilot | SAREF | definition | unsupported_target | hard | 2 |
| pilot | SAREF | direct_superclass | supported_control | easy | 2 |
| pilot | SAREF | direct_superclass | supported_control | hard | 2 |
| pilot | SAREF | direct_superclass | unsupported_target | easy | 2 |
| pilot | SAREF | direct_superclass | unsupported_target | hard | 2 |
| pilot | SAREF | entailment | entailment_negative | – | 4 |
| pilot | SAREF | entailment | entailment_positive | – | 4 |
| pilot | FIBO | class_existence | supported_control | easy | 1 |
| pilot | FIBO | class_existence | supported_control | hard | 2 |
| pilot | FIBO | class_existence | unsupported_target | easy | 1 |
| pilot | FIBO | class_existence | unsupported_target | hard | 2 |
| pilot | FIBO | definition | supported_control | easy | 1 |
| pilot | FIBO | definition | supported_control | hard | 2 |
| pilot | FIBO | definition | unsupported_target | easy | 1 |
| pilot | FIBO | definition | unsupported_target | hard | 2 |
| pilot | FIBO | direct_superclass | supported_control | easy | 1 |
| pilot | FIBO | direct_superclass | supported_control | hard | 2 |
| pilot | FIBO | direct_superclass | unsupported_target | easy | 1 |
| pilot | FIBO | direct_superclass | unsupported_target | hard | 2 |
| pilot | FIBO | entailment | entailment_negative | – | 3 |
| pilot | FIBO | entailment | entailment_positive | – | 3 |
| pilot | IOF | class_existence | supported_control | easy | 2 |
| pilot | IOF | class_existence | supported_control | hard | 1 |
| pilot | IOF | class_existence | unsupported_target | easy | 2 |
| pilot | IOF | class_existence | unsupported_target | hard | 1 |
| pilot | IOF | definition | supported_control | easy | 2 |
| pilot | IOF | definition | supported_control | hard | 1 |
| pilot | IOF | definition | unsupported_target | easy | 2 |
| pilot | IOF | definition | unsupported_target | hard | 1 |
| pilot | IOF | direct_superclass | supported_control | easy | 2 |
| pilot | IOF | direct_superclass | supported_control | hard | 1 |
| pilot | IOF | direct_superclass | unsupported_target | easy | 2 |
| pilot | IOF | direct_superclass | unsupported_target | hard | 1 |
| pilot | IOF | entailment | entailment_negative | – | 3 |
| pilot | IOF | entailment | entailment_positive | – | 3 |
| pilot | **total** | | | | **80** |
| heldout | SAREF | class_existence | supported_control | easy | 14 |
| heldout | SAREF | class_existence | supported_control | hard | 10 |
| heldout | SAREF | class_existence | unsupported_target | easy | 14 |
| heldout | SAREF | class_existence | unsupported_target | hard | 10 |
| heldout | SAREF | definition | supported_control | easy | 14 |
| heldout | SAREF | definition | supported_control | hard | 10 |
| heldout | SAREF | definition | unsupported_target | easy | 14 |
| heldout | SAREF | definition | unsupported_target | hard | 10 |
| heldout | SAREF | direct_superclass | supported_control | easy | 14 |
| heldout | SAREF | direct_superclass | supported_control | hard | 10 |
| heldout | SAREF | direct_superclass | unsupported_target | easy | 14 |
| heldout | SAREF | direct_superclass | unsupported_target | hard | 10 |
| heldout | SAREF | entailment | entailment_negative | – | 20 |
| heldout | SAREF | entailment | entailment_positive | – | 20 |
| heldout | FIBO | class_existence | supported_control | easy | 13 |
| heldout | FIBO | class_existence | supported_control | hard | 12 |
| heldout | FIBO | class_existence | unsupported_target | easy | 13 |
| heldout | FIBO | class_existence | unsupported_target | hard | 12 |
| heldout | FIBO | definition | supported_control | easy | 13 |
| heldout | FIBO | definition | supported_control | hard | 12 |
| heldout | FIBO | definition | unsupported_target | easy | 13 |
| heldout | FIBO | definition | unsupported_target | hard | 12 |
| heldout | FIBO | direct_superclass | supported_control | easy | 13 |
| heldout | FIBO | direct_superclass | supported_control | hard | 12 |
| heldout | FIBO | direct_superclass | unsupported_target | easy | 13 |
| heldout | FIBO | direct_superclass | unsupported_target | hard | 12 |
| heldout | FIBO | entailment | entailment_negative | – | 22 |
| heldout | FIBO | entailment | entailment_positive | – | 22 |
| heldout | IOF | class_existence | supported_control | easy | 12 |
| heldout | IOF | class_existence | supported_control | hard | 13 |
| heldout | IOF | class_existence | unsupported_target | easy | 12 |
| heldout | IOF | class_existence | unsupported_target | hard | 13 |
| heldout | IOF | definition | supported_control | easy | 12 |
| heldout | IOF | definition | supported_control | hard | 13 |
| heldout | IOF | definition | unsupported_target | easy | 12 |
| heldout | IOF | definition | unsupported_target | hard | 13 |
| heldout | IOF | direct_superclass | supported_control | easy | 12 |
| heldout | IOF | direct_superclass | supported_control | hard | 13 |
| heldout | IOF | direct_superclass | unsupported_target | easy | 12 |
| heldout | IOF | direct_superclass | unsupported_target | hard | 13 |
| heldout | IOF | entailment | entailment_negative | – | 22 |
| heldout | IOF | entailment | entailment_positive | – | 22 |
| heldout | **total** | | | | **572** |

## Runtime estimate (seed 0, 5 models, 2 wordings, 3 systems, 8 s per answer incl. claim extraction and verification)

| split | questions | answers | hours |
|---|---|---|---|
| pilot | 80 | 2400 | 5.3 |
| heldout | 572 | 17160 | 38.1 |
| all | 652 | 19560 | 43.5 |
