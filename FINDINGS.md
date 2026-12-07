# Findings

Reduced-scale test of one claim from Lei, Huang, Wang and Beauchamp, "Sentence-level Media Bias Analysis Informed by Discourse Structures" (EMNLP 2022): that discourse-role features raise sentence-level informational-bias F1 on BASIL. Unless a line says otherwise, every number below comes from the sealed run, was recomputed by a separately written validator and was matched exactly by a clean rerun.

## Primary result
Adding 9 discourse-role probabilities to a frozen-embedding bias classifier changed pooled bias F1 by -0.50 points: 30.22 with roles (arm B) against 30.72 without them (arm A). The 95% paired-bootstrap interval over 90 article triples (2,000 draws, seed 0) runs from -1.62 to +0.53. The cohort is 270 articles, 7,149 sentences and 1,127 bias sentences from rounds 0 to 8 of the paper's ten-fold scheme.

The registered target was the paper's +1.67 F1 (Table 7, Concat + Global against RoBERTa + context). The run missed it; the upper end of the interval is 1.14 points below the target.

Under the registered rules the verdict is inconclusive. The interval crosses zero, so it is not a failure. Its lower end lies outside the 0.80-point tie margin, so it is not a tie. It does not sit above zero, so a gain is not supported. The run cleared the precision floor: the minimum detectable effect was 0.80 F1 points, and the two arms predict differently on 551 of 7,149 sentences (floor 30).

## Control
Arm S adds 9 probabilities from the same role classifier trained on shuffled labels (seed 0). B minus S is +0.45 F1 points (30.22 against 29.77), interval -0.72 to +1.64, so true role labels did not separate from shuffled ones.

| Arm | Precision | Recall | F1 |
|---|---|---|---|
| A, context | 22.23 | 49.69 | 30.72 |
| B, context plus roles | 21.98 | 48.36 | 30.22 |
| S, context plus shuffled roles | 21.38 | 48.98 | 29.77 |

B beat A in 4 of 9 rounds (0, 3, 4 and 7). Per-round F1 ranged from 26.81 to 36.81 for A, 25.97 to 33.83 for B and 21.09 to 34.98 for S.

## Checks
- The separate validator (validate/validate_extension.py) recomputed pooled precision, recall and F1, the discordant count, both intervals and the verdict from the prediction files. It passed 56 of 56 checks and rejected 9 of 9 planted corruptions.
- The clean rerun reproduced every pooled F1 with a gap of 0.0 (tolerance 0.001) and the same sign. Every prediction and probability was identical.

## What failed
- The paper-sized gain did not appear in this setup.
- Baseline fidelity: on the development fold (30 articles, 95 bias sentences) the context baseline reached 28.04 F1 against the paper's 41.13. That is 13.1 points below, outside the 5-point tolerance, so only the relative effect is in scope.
- The first development run (C fixed at 1.0) gave 24.08 F1 with context against 29.92 without it. It is kept as a failed attempt.
- The baseline fidelity file was written after the development runs printed, so its tolerance was not stated in advance.

## Limits
- The setup differs from the paper. It uses frozen static embeddings (potion-base-8M, 256 dimensions) with neighbour and article-mean embeddings and logistic-regression heads, where the paper fine-tunes RoBERTa-base with a Bi-LSTM. A gain that needs fine-tuning cannot show up here.
- The role probabilities come from a classifier trained locally on the NewsDiscourse train split (502 documents, 10,621 sentences, 8 roles plus NA), because the paper's teacher probabilities are not released. Its held-out accuracy was not measured, so a weak role classifier and an uninformative role signal cannot be told apart.
- The cohort covers 9 of 10 folds. Fold 9 was the development slice and is excluded.
- One seed. The heads are deterministic given the data.
- The run printed 5,196 RuntimeWarning lines from matrix products, out of 10,392 stderr lines. All 21,447 predicted probabilities are finite and in [0, 1]. An authored diagnostic raised the same warnings with finite results on random matrices of the run's shapes, which points to spurious BLAS flags; that is not proven for every fit.
- The validator reads the fold lists and BASIL labels from the unlicensed upstream repository at run time. Without that local copy, two of its checks fail instead of passing.

## Unrun
- Paper-scale fine-tuning of RoBERTa-base. No command was written; it does not fit this CPU budget.
- A held-out accuracy check of the role classifier on NewsDiscourse. No command was written.
- BiasedSents, the distillation model and the PDTB local relation features. Out of scope; no command was written.
