# Protocol: discourse-role probabilities as added inputs for BASIL bias detection, reduced scale

## Status at registration
UNRUN; locally frozen on 2026-12-02 by the seal in results/freeze.json. Only the development slice (round 9) has been seen, with baseline arms only (results/exposure-ledger.md).

## Question
With frozen static sentence embeddings and logistic-regression heads, do NewsDiscourse role probabilities raise sentence-level informational-bias F1 on BASIL, and does any gain come from role knowledge rather than from added inputs?

## Hypothesis
Role probabilities from a classifier trained on true NewsDiscourse labels (arm B) raise pooled bias F1 over the context baseline (arm A) and over the same classifier trained on shuffled labels (arm S). The paper's analogue is +1.67 F1 (Table 7, Concat + Global against RoBERTa + context).

## Data
BASIL from the paper repository at commit cc3fbf26bc3f0776ef22a38e94e72e971d73c98d (label 1 when any annotation is Informational). NewsDiscourse train split from Discourse_Profiling at commit 2005fe337d782bc98061bea6e66c11e7b7861915 (502 documents, 10,621 sentences; 9 content labels: 8 roles plus NA; unlabelled sentences count as NA). Encoder potion-base-8M at revision bf8b056651a2c21b8d2565580b8569da283cab23. Hashes in FEASIBILITY.md.

## Evaluation cohort
Rule fixed now: test folds of rounds 0 to 8 of the paper's fold scheme (test fold k, dev fold k-1 or 9 for k=0, train the other eight). That is 90 triples, 270 articles, 7,149 sentences, 1,127 positives. Round 9 (fold 9) was the development slice and is excluded. It is the smallest cohort available that keeps every unexposed article; the precision floor below is met at this size.

## Methods
Sentence embedding plus previous, next and article-mean embeddings (1,024 inputs) for all arms. Arm B adds 9 role probabilities from a multinomial logistic regression (C 1.0, standardized inputs) trained on NewsDiscourse train sentences with the same features. Arm S adds 9 probabilities from the same classifier trained on labels permuted with seed 0. Bias head per round: logistic regression, C from {0.001, 0.01, 0.1} and threshold from 0.05 to 0.95 (step 0.01), both chosen by dev-fold F1. Runner: src/run_extension.py (with src/basil_features.py).

## Control
Arm A (same inputs minus role probabilities) is the paper's comparison. Arm S is the strongest equally informed control: same dimension, same function class and training data, no role information. Mechanism check: B minus S.

## Primary endpoint
Pooled bias-class F1 of arm B minus arm A over the cohort. Numerical target: +1.67 F1 points.

## Analysis plan
- Independent unit: the article triple (90 clusters); paired bootstrap over triples, 2,000 draws, seed 0, 95% percentile interval.
- Minimum detectable effect: on the development slice, adding 9 uninformative columns to arm A gave a paired F1 standard error of 0.85 points over 10 triples; scaled by the square root of 10/90 that is 0.28 points at the cohort size, so the minimum detectable effect at 80% power and two-sided 0.05 is 2.8 x 0.28 = 0.80 F1 points. The target of 1.67 is above it.
- The same null pair moved F1 by +0.86 points on the development slice (interval -0.92 to +2.46), so threshold and C reselection alone can shift F1 by about the minimum detectable effect; B minus S decides the mechanism.
- Discordant floor: at least 30 cohort sentences where arms A and B predict differently, else inconclusive.
- Equivalence margin for a tie: 0.80 F1 points.
- Supported: B minus A and B minus S both have intervals above zero. Capacity only: B minus A above zero, B minus S interval includes zero. Tie: B minus A interval inside plus or minus 0.80. Failure: B minus A interval below zero. Anything else is inconclusive.
- Seeds: one (0); the heads are deterministic given the data.

## Secondary measures
Pooled precision and recall per arm; per-round F1; B minus S interval; the chosen C and threshold per round.

## Costs
Development runs took 3.2 s and 3.7 s of compute. The extension is untimed; the role classifier on NewsDiscourse train sentences is the largest step. Run it through the heavy queue.

## Rerun tolerance
A clean rerun must reproduce every pooled F1 to within 0.001 and the same B minus A sign; larger gaps are reported as a rerun discrepancy.

## Failure handling
The runner refuses to start if the seal is missing or changed, or if results/extension-run-1 exists. A failed run keeps its directory and logs; a correction is AMENDMENT-1.md plus a new run directory, never an overwrite.

## Validation scope
Pooled metrics and the bootstrap are recomputed by a separate validator from the prediction files and this protocol. Absolute F1 is not comparable to the paper (development F1 was 13.1 points below the paper's 41.13); only the relative effect is in scope.

## Unrun
- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -c "from prt.integrity import run_with_receipt; r = run_with_receipt(['./environment/.venv/bin/python', './src/run_extension.py'], './results/extension-run-1-receipt.json.gz', timeout=3600, env={'HF_HUB_OFFLINE': '1', 'PATH': '/usr/bin:/bin', 'HOME': '/tmp'}); print(r['returncode'], r['seconds'])"`
- The clean rerun and the separate validator.
- BiasedSents, distillation and PDTB local features (out of scope).
