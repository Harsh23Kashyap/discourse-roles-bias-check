# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointers. The machine copy is claims.json.

## C1
- Text: Adding 9 discourse-role probabilities changed pooled bias F1 by -0.50 points (30.22 against 30.72) over 90 BASIL article triples, with a 95% paired-bootstrap interval of -1.62 to +0.53.
- Label: clean rerun
- Evidence: results/extension-run-1/summary.json#/B_minus_A_f1, results/extension-validation.json#/recomputed/B_minus_A_f1, results/rerun.json#/pooled_f1_gaps
- Display values: 9, -0.50, 30.22, 30.72, 90, 95%, -1.62, +0.53

## C2
- Text: The cohort is 270 articles, 7,149 sentences and 1,127 bias sentences from rounds 0 to 8 of the paper's ten-fold scheme.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks/5, results/extension-validation.json#/checks/7, PROTOCOL.md#evaluation-cohort
- Display values: 270, 7,149, 1,127, 0, 8

## C3
- Text: The registered target was the paper's +1.67 F1 gain (Table 7); the upper end of the interval is 1.14 points below it.
- Label: clean rerun
- Evidence: PROTOCOL.md#primary-endpoint, results/extension-run-1/summary.json#/B_minus_A_f1/ci95/1
- Display values: +1.67, 7, 1.14

## C4
- Text: Under the registered rules the result is inconclusive: the interval crosses zero and its lower end lies outside the 0.80-point tie margin.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/verdict, PROTOCOL.md#analysis-plan
- Display values: 0.80

## C5
- Text: The minimum detectable effect, estimated on the development fold, was 0.80 F1 points.
- Label: locally frozen
- Evidence: PROTOCOL.md#analysis-plan, results/freeze.json
- Display values: 0.80

## C6
- Text: The two arms predict differently on 551 of 7,149 sentences, above the floor of 30.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/discordant_sentences_A_B
- Display values: 551, 7,149, 30

## C7
- Text: Against the shuffled-label control, role probabilities changed F1 by +0.45 points (30.22 against 29.77), interval -0.72 to +1.64.
- Label: clean rerun
- Evidence: results/extension-run-1/summary.json#/B_minus_S_f1, results/extension-validation.json#/recomputed/B_minus_S_f1
- Display values: +0.45, 30.22, 29.77, -0.72, +1.64

## C8
- Text: Pooled precision and recall were 22.23 and 49.69 for the context arm, 21.98 and 48.36 with roles, and 21.38 and 48.98 with shuffled roles.
- Label: clean rerun
- Evidence: results/extension-run-1/summary.json#/A_context, results/extension-run-1/summary.json#/B_context_roles, results/extension-run-1/summary.json#/S_context_shuffled_roles
- Display values: 22.23, 49.69, 21.98, 48.36, 21.38, 48.98, 30.72, 30.22, 29.77

## C9
- Text: Roles beat the context arm in 4 of 9 rounds (0, 3, 4 and 7); per-round F1 ranged from 26.81 to 36.81 for the context arm, 25.97 to 33.83 with roles and 21.09 to 34.98 with shuffled roles.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/per_round
- Display values: 4, 9, 0, 3, 4, 7, 26.81, 36.81, 25.97, 33.83, 21.09, 34.98

## C10
- Text: A separate validator passed 56 of 56 checks and rejected 9 of 9 planted corruptions.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/corruption_tests
- Display values: 56, 56, 9, 9

## C11
- Text: A clean rerun reproduced every pooled F1 with a gap of 0.0 against a tolerance of 0.001, and every prediction was identical.
- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/pooled_f1_gaps, results/rerun.json#/tolerances
- Display values: 0.0, 0.001

## C12
- Text: On the development fold (30 articles, 95 bias sentences) the frozen context baseline reached 28.04 F1 against the paper's 41.13, 13.1 points below, so only the relative effect is in scope.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict, results/dev-baseline-2-receipt.json.gz
- Display values: 30, 95, 28.04, 41.13, 13.1

## C13
- Text: The first development run, with C fixed at 1.0, gave 24.08 F1 with context against 29.92 without it and is kept as a failed attempt.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#verdict, results/dev-baseline-receipt.json.gz
- Display values: 1.0, 24.08, 29.92

## C14
- Text: The setup uses frozen potion-base-8M embeddings (256 dimensions) and logistic-regression heads instead of fine-tuned RoBERTa-base with a Bi-LSTM.
- Label: locally frozen
- Evidence: PROTOCOL.md#methods, BASELINE_FIDELITY.md#ours
- Display values: 8, 256

## C15
- Text: Role probabilities come from a classifier trained locally on the NewsDiscourse train split (502 documents, 10,621 sentences, 8 roles plus NA) because the paper's teacher probabilities are not released.
- Label: actual local execution
- Evidence: results/extension-run-1/summary.json#/role_training_sentences, PROTOCOL.md#data
- Display values: 502, 10,621, 8

## C16
- Text: The role classifier's held-out accuracy was not measured.
- Label: unrun
- Evidence: src/run_extension.py
- Display values: none

## C17
- Text: The cohort covers 9 of 10 folds; fold 9 was the development slice and is excluded.
- Label: locally frozen
- Evidence: PROTOCOL.md#evaluation-cohort
- Display values: 9, 10

## C18
- Text: The run printed 5,196 RuntimeWarning lines from matrix products out of 10,392 stderr lines, and all 21,447 predicted probabilities are finite and in [0, 1].
- Label: actual local execution
- Evidence: results/extension-run-1-receipt.json.gz, results/extension-validation.json#/checks/10
- Display values: 5,196, 10,392, 21,447, 0, 1

## C19
- Text: Paper-scale fine-tuning, BiasedSents, the distillation model and the PDTB local relation features were not run.
- Label: unrun
- Evidence: PROTOCOL.md#unrun
- Display values: none
