# Offline evaluation of ANALOGICAL superclass prediction (offline-eval-v1)

Pre-registration: `docs/offline_eval_prereg.md` (sha256 72f4ca30a7e06d916cc3ff1000553e0534aa5bef94e6b8d115f2e689eac493b3). Code: {'commit': '9afcd1913e94ac5e461e822733e88523298fcd23', 'tag': 'offline-eval-v1', 'dirty': False}. Versions: {'rdflib': '7.1.4', 'owlrl': '7.1.4', 'python': '3.14.0'}. Roots: 414 scored, 0 errors.

## pooled

**Verdict: negative result.** (i) beats baselines: True; (ii) non-decreasing bins: False (testable: True); (iii) coverage 405/414.

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 405/414 | 0.978 | 0.395 | 0.538 |
| lobe_majority | 414/414 | 1.000 | 0.171 | 0.287 |
| nearest_k1 | 350/414 | 0.845 | 0.337 | 0.560 |
| random_parent | 395/414 | 0.954 | 0.058 | 0.099 |

Paired bootstrap (exact precision, ANALOGICAL minus baseline, 10000 resamples of roots):

- vs lobe_majority: +0.224 [+0.170, +0.277]
- vs nearest_k1: +0.058 [+0.022, +0.094]

Confidence bins (merged until n >= 30):

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 176 | 0.333 | 0.239 |
| 0.67–0.67 | 179 | 0.667 | 0.542 |
| 1.00–1.00 | 50 | 1.000 | 0.420 |

Reliability diagram: `reliability-pooled.svg`.

## FIBO

**Verdict: negative result.** (i) beats baselines: False; (ii) non-decreasing bins: False (testable: True); (iii) coverage 83/83.

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 83/83 | 1.000 | 0.325 | 0.542 |
| lobe_majority | 83/83 | 1.000 | 0.012 | 0.253 |
| nearest_k1 | 79/83 | 0.952 | 0.367 | 0.582 |
| random_parent | 83/83 | 1.000 | 0.012 | 0.024 |

Paired bootstrap (exact precision, ANALOGICAL minus baseline, 10000 resamples of roots):

- vs lobe_majority: +0.313 [+0.205, +0.422]
- vs nearest_k1: -0.042 [-0.122, +0.038]

Confidence bins (merged until n >= 30):

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 38 | 0.333 | 0.368 |
| 0.67–1.00 | 45 | 0.748 | 0.289 |

Reliability diagram: `reliability-FIBO.svg`.

## SAREF

**Verdict: negative result.** (i) beats baselines: True; (ii) non-decreasing bins: False (testable: True); (iii) coverage 322/331.

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 322/331 | 0.973 | 0.413 | 0.537 |
| lobe_majority | 331/331 | 1.000 | 0.211 | 0.296 |
| nearest_k1 | 271/331 | 0.819 | 0.328 | 0.554 |
| random_parent | 312/331 | 0.943 | 0.071 | 0.119 |

Paired bootstrap (exact precision, ANALOGICAL minus baseline, 10000 resamples of roots):

- vs lobe_majority: +0.202 [+0.139, +0.263]
- vs nearest_k1: +0.085 [+0.045, +0.125]

Confidence bins (merged until n >= 30):

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 138 | 0.333 | 0.203 |
| 0.67–0.67 | 145 | 0.667 | 0.593 |
| 1.00–1.00 | 39 | 1.000 | 0.487 |

Reliability diagram: `reliability-SAREF.svg`.

## Per lobe (descriptive; bins not merged; no criteria)

### FIBO / LOAN (83 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 83/83 | 1.000 | 0.325 | 0.542 |
| lobe_majority | 83/83 | 1.000 | 0.012 | 0.253 |
| nearest_k1 | 79/83 | 0.952 | 0.367 | 0.582 |
| random_parent | 83/83 | 1.000 | 0.012 | 0.024 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 38 | 0.333 | 0.368 |
| 0.67–0.67 | 34 | 0.667 | 0.324 |
| 1.00–1.00 | 11 | 1.000 | 0.182 |

Reliability diagram: `reliability-FIBO-LOAN.svg`.

### SAREF / CORE (7 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 7/7 | 1.000 | 0.429 | 0.429 |
| lobe_majority | 7/7 | 1.000 | 0.000 | 0.000 |
| nearest_k1 | 6/7 | 0.857 | 0.500 | 0.500 |
| random_parent | 7/7 | 1.000 | 0.286 | 0.286 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 1 | 0.333 | 1.000 |
| 0.67–0.67 | 5 | 0.667 | 0.400 |
| 1.00–1.00 | 1 | 1.000 | 0.000 |

Reliability diagram: `reliability-SAREF-CORE.svg`.

### SAREF / SAREF4AGRI (19 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 19/19 | 1.000 | 0.421 | 0.474 |
| lobe_majority | 19/19 | 1.000 | 0.316 | 0.316 |
| nearest_k1 | 17/19 | 0.895 | 0.294 | 0.471 |
| random_parent | 0/19 | 0.000 | – | – |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 9 | 0.333 | 0.111 |
| 0.67–0.67 | 10 | 0.667 | 0.700 |

Reliability diagram: `reliability-SAREF-SAREF4AGRI.svg`.

### SAREF / SAREF4AUTO (36 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 34/36 | 0.944 | 0.559 | 0.559 |
| lobe_majority | 36/36 | 1.000 | 0.361 | 0.361 |
| nearest_k1 | 30/36 | 0.833 | 0.333 | 0.567 |
| random_parent | 36/36 | 1.000 | 0.056 | 0.167 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 8 | 0.333 | 0.250 |
| 0.67–0.67 | 24 | 0.667 | 0.708 |
| 1.00–1.00 | 2 | 1.000 | 0.000 |

Reliability diagram: `reliability-SAREF-SAREF4AUTO.svg`.

### SAREF / SAREF4BLDG (45 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 44/45 | 0.978 | 0.295 | 0.545 |
| lobe_majority | 45/45 | 1.000 | 0.356 | 0.356 |
| nearest_k1 | 41/45 | 0.911 | 0.244 | 0.610 |
| random_parent | 45/45 | 1.000 | 0.067 | 0.244 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 18 | 0.333 | 0.278 |
| 0.67–0.67 | 22 | 0.667 | 0.318 |
| 1.00–1.00 | 4 | 1.000 | 0.250 |

Reliability diagram: `reliability-SAREF-SAREF4BLDG.svg`.

### SAREF / SAREF4CITY (8 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 8/8 | 1.000 | 0.000 | 0.000 |
| lobe_majority | 8/8 | 1.000 | 0.000 | 0.250 |
| nearest_k1 | 7/8 | 0.875 | 0.000 | 0.000 |
| random_parent | 8/8 | 1.000 | 0.250 | 0.250 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 7 | 0.333 | 0.000 |
| 0.67–0.67 | 1 | 0.667 | 0.000 |

Reliability diagram: `reliability-SAREF-SAREF4CITY.svg`.

### SAREF / SAREF4EHAW (16 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 16/16 | 1.000 | 0.438 | 0.438 |
| lobe_majority | 16/16 | 1.000 | 0.000 | 0.062 |
| nearest_k1 | 13/16 | 0.812 | 0.231 | 0.308 |
| random_parent | 16/16 | 1.000 | 0.188 | 0.250 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 11 | 0.333 | 0.273 |
| 0.67–0.67 | 5 | 0.667 | 0.800 |

Reliability diagram: `reliability-SAREF-SAREF4EHAW.svg`.

### SAREF / SAREF4ENER (38 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 35/38 | 0.921 | 0.486 | 0.657 |
| lobe_majority | 38/38 | 1.000 | 0.000 | 0.000 |
| nearest_k1 | 29/38 | 0.763 | 0.310 | 0.724 |
| random_parent | 38/38 | 1.000 | 0.000 | 0.026 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 15 | 0.333 | 0.267 |
| 0.67–0.67 | 12 | 0.667 | 0.667 |
| 1.00–1.00 | 8 | 1.000 | 0.625 |

Reliability diagram: `reliability-SAREF-SAREF4ENER.svg`.

### SAREF / SAREF4ENVI (50 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 50/50 | 1.000 | 0.480 | 0.560 |
| lobe_majority | 50/50 | 1.000 | 0.280 | 0.560 |
| nearest_k1 | 42/50 | 0.840 | 0.381 | 0.524 |
| random_parent | 50/50 | 1.000 | 0.080 | 0.080 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 18 | 0.333 | 0.167 |
| 0.67–0.67 | 22 | 0.667 | 0.682 |
| 1.00–1.00 | 10 | 1.000 | 0.600 |

Reliability diagram: `reliability-SAREF-SAREF4ENVI.svg`.

### SAREF / SAREF4GRID (25 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 25/25 | 1.000 | 0.600 | 0.720 |
| lobe_majority | 25/25 | 1.000 | 0.160 | 0.240 |
| nearest_k1 | 17/25 | 0.680 | 0.588 | 0.765 |
| random_parent | 25/25 | 1.000 | 0.080 | 0.080 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 10 | 0.333 | 0.500 |
| 0.67–0.67 | 14 | 0.667 | 0.714 |
| 1.00–1.00 | 1 | 1.000 | 0.000 |

Reliability diagram: `reliability-SAREF-SAREF4GRID.svg`.

### SAREF / SAREF4INMA (19 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 18/19 | 0.947 | 0.278 | 0.444 |
| lobe_majority | 19/19 | 1.000 | 0.316 | 0.316 |
| nearest_k1 | 15/19 | 0.789 | 0.333 | 0.467 |
| random_parent | 19/19 | 1.000 | 0.105 | 0.105 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 7 | 0.333 | 0.000 |
| 0.67–0.67 | 4 | 0.667 | 0.000 |
| 1.00–1.00 | 7 | 1.000 | 0.714 |

Reliability diagram: `reliability-SAREF-SAREF4INMA.svg`.

### SAREF / SAREF4LIFT (19 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 19/19 | 1.000 | 0.316 | 0.526 |
| lobe_majority | 19/19 | 1.000 | 0.368 | 0.474 |
| nearest_k1 | 15/19 | 0.789 | 0.267 | 0.600 |
| random_parent | 19/19 | 1.000 | 0.000 | 0.000 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 8 | 0.333 | 0.125 |
| 0.67–0.67 | 8 | 0.667 | 0.500 |
| 1.00–1.00 | 3 | 1.000 | 0.333 |

Reliability diagram: `reliability-SAREF-SAREF4LIFT.svg`.

### SAREF / SAREF4WATR (31 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 31/31 | 1.000 | 0.355 | 0.516 |
| lobe_majority | 31/31 | 1.000 | 0.000 | 0.161 |
| nearest_k1 | 28/31 | 0.903 | 0.393 | 0.536 |
| random_parent | 31/31 | 1.000 | 0.065 | 0.097 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 18 | 0.333 | 0.167 |
| 0.67–0.67 | 11 | 0.667 | 0.636 |
| 1.00–1.00 | 2 | 1.000 | 0.500 |

Reliability diagram: `reliability-SAREF-SAREF4WATR.svg`.

### SAREF / SAREF4WEAR (18 roots)

| method | predictions | coverage | exact precision | ancestor precision |
|---|---|---|---|---|
| analogical | 16/18 | 0.889 | 0.312 | 0.500 |
| lobe_majority | 18/18 | 1.000 | 0.222 | 0.333 |
| nearest_k1 | 11/18 | 0.611 | 0.273 | 0.545 |
| random_parent | 18/18 | 1.000 | 0.000 | 0.000 |

| confidence | n | mean confidence | exact precision |
|---|---|---|---|
| 0.33–0.33 | 8 | 0.333 | 0.000 |
| 0.67–0.67 | 7 | 0.667 | 0.714 |
| 1.00–1.00 | 1 | 1.000 | 0.000 |

Reliability diagram: `reliability-SAREF-SAREF4WEAR.svg`.


## 10 random ANALOGICAL failures in FIBO (exact superclass wrong; seed 0)

| root | label | predicted | gold | ancestor? | confidence | neighbours |
|---|---|---|---|---|---|---|
| Mortgage | mortgage | ReverseMortgageLoan | SecurityAgreement | False | 0.67 | open-end reverse mortgage; closed-end reverse mortgage; reverse mortgage loan |
| DebitCardAccount | debit card account | CustomerAccount | CardAccount | True | 1.00 | card account; credit card account; loan-specific customer account |
| TargetIndicatorValue | target indicator value | MagneticStripeVerificationCodeValue | DatedCollectionConstituent | False | 0.67 | observed indicator value; card verification value; card authentication value |
| IssuingFinancialInstitution | issuing financial institution | Principal | Issuer, FinancialServiceProvider | False | 0.33 | total outstanding principal; commercial loan; individual payment transaction |
| GuaranteedLoan | guaranteed loan | CreditAgreementRepaidPeriodically | SecuredLoan | True | 1.00 | transition loan; secured loan; loan |
| CardVerificationValue | card verification value | CardVerificationCodeValue | MagneticStripeVerificationCodeValue | True | 0.67 | card verification code or value; three-digit verification code or value; magnetic stripe verification code or value |
| CommercialLoan | commercial loan | ConsumerLoan | Loan | False | 0.67 | consumer loan; secured consumer loan; unsecured consumer loan |
| ThreeDigitVerificationCodeValue | three-digit verification code or value | CodeElement | CardVerificationCodeValue | True | 1.00 | card verification code or value; card verification value; magnetic stripe verification code or value |
| DebitCardProduct | debit card product | FinancialProduct | CardProduct | True | 0.67 | card product; credit card product; debit card |
| ConsumerCreditCardAgreement | consumer credit card agreement | CommittedCreditFacility | CreditCardAgreement, UnsecuredConsumerLoan | True | 0.67 | credit card agreement; commercial credit card agreement; payment card agreement |

## 10 random ANALOGICAL failures in SAREF (exact superclass wrong; seed 0)

| root | label | predicted | gold | ancestor? | confidence | neighbours |
|---|---|---|---|---|---|---|
| CommunicationInterface | Communication interface | FeatureOfInterest | ConnectionPoint | False | 0.33 | Communication Interface; Interface; Network Interface |
| Journey | Journey | ProcedureExecution | FeatureOfInterest | False | 0.67 | Burner; Cluster Join; Platoon Join |
| Platform | Platform | ProcedureExecution | Platform | False | 0.67 | Platoon; Platoon Join; Platoon Leave |
| Facility | Facility | WaterProperty | Feature | False | 0.33 | Acceptability property; Flexibility Profile; Accessibility concept |
| SelectiveAccess | Selective Access | Connection | OperationInput | False | 0.33 | Network Access; Accessibility concept; Protective device |
| GetOperationOutput | Get Operation Output | Operation | OperationOutput | False | 0.67 | Get Operation; Get Operation Property Input; Set Operation |
| FinalWaste | Final waste | Resource | FeatureOfInterest | False | 0.33 | Waste; Waste kind; Waste producer |
| User | User | FeatureOfInterest | HealthActor | False | 0.33 | User; Vulnerable Road User; Water use |
| GetOperationDataOutput | Get Operation Data Output | OperationOutput | GetOperationOutput | True | 0.67 | Get Operation Output; Get Operation Object Output; Set Operation Data Input |
| OperationMode | Operation Mode | FlexibilityProfile | State | False | 0.33 | Operation Mode Element; Operation mode control; Operation Mode Based Control Instruction |
