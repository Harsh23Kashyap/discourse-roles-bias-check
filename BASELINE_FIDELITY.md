# Baseline fidelity

Order of work, stated plainly: this file was written after both development runs had printed their numbers, not before. The Tolerance section is therefore not a pre-stated tolerance, and the verdict below is a recorded discrepancy, not a passed check.

## Reported
Table 7 (page 8), BASIL, bias class, pooled over 10 test folds: RoBERTa 40.10 precision / 40.43 recall / 40.26 F1; RoBERTa + context 40.71 / 41.57 / 41.13. Reported ordering: context above no context by 0.87 F1. No released outputs, logs or checkpoints exist, so no released-output replay is possible.

## Ours
- Frozen potion-base-8M static embeddings (256 dimensions) instead of fine-tuned RoBERTa-base.
- Context: previous, next and article-mean embeddings concatenated (1,024 inputs) instead of a Bi-LSTM.
- Logistic regression on standardized inputs; C picked from {0.001, 0.01, 0.1} and the decision threshold from 0.05 to 0.95 on the round's dev fold, both by bias F1.
- Development slice only: round 9 of the paper's scheme (train folds 0 to 7, dev fold 8, test fold 9: 30 articles, 828 sentences, 95 positives).

## Tolerance
Written after the runs (see the note above). Absolute level: within 5 F1 points of 41.13. Ordering: context minus no context resolved only if the triple-clustered 95% interval excludes zero.

## Verdict
Outside tolerance; discrepancy accepted for a relative-only design.
- Run 1 (results/dev-baseline/, C fixed at 1.0, float32 inputs, numpy matmul overflow warnings printed): no context 19.93 / 60.00 / 29.92; context 14.76 / 65.26 / 24.08; difference -5.84 F1, interval -11.58 to +2.91. Kept as a failed attempt.
- Run 2 (results/dev-baseline-2/, C grid, float64 inputs, RuntimeWarnings suppressed so their presence is unknown): no context 17.11 / 73.68 / 27.78; context 17.44 / 71.58 / 28.04; difference +0.26 F1, interval -1.97 to +4.01.
- Absolute F1 is 13.1 points below the paper's 41.13, so no claim about the paper's absolute numbers can be made from this setup. The reported ordering is not reversed but is unresolved at 30 articles.
- Decision: the protocol tests only a relative effect (role probabilities against the same frozen baseline) and says so in every claim.
