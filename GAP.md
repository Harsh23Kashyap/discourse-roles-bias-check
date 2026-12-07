# Gap analysis

## Demonstrated
On BASIL (300 articles, 7,977 sentences, 1,222 with informational bias) the paper reports that concatenating 8 discourse-role probabilities from a NewsDiscourse teacher onto fine-tuned RoBERTa plus Bi-LSTM context embeddings raises bias-class precision from 40.71 to 42.65 and recall from 41.57 to 42.96 (Table 7, F1 41.13 to 42.80). Ten-fold cross validation split by article triple, pooled over the test folds, one training run per fold. The teacher probabilities are not released.

## Reproducible here
Only a reduced form: frozen static sentence embeddings (potion-base-8M), neighbour and article-mean embeddings in place of the Bi-LSTM, logistic-regression heads in place of the fine-tuned layers, and a role classifier trained here on NewsDiscourse with the same embeddings. The paper's fold lists are reused. Distillation and the PDTB local features cannot be reproduced (fine-tuning cost; PDTB 2.0 is LDC licensed).

## Weakness
- The paper does not separate role knowledge from extra capacity: the concatenation adds 8 inputs and the comparison has no control with the same number of uninformative inputs.
- One run per fold and a t-test with no stated unit; a gain of 1.67 F1 on 1,222 positives has no reported interval.
- Its text and tables disagree on two gains (recall 8.62 against 7.93; "up to 1.35%" against 1.94 in Table 7).

## Prior work
Feature concatenation and distillation of discourse roles are both in the paper itself (Sections 4.4 and 3). No later work was searched at this depth. The closest paper met in reading is the same authors' NAACL 2024 follow-up on event relation graphs, which changes the auxiliary structure, not the control.

## Outcomes
- Useful: role probabilities beat both the plain baseline and a shuffled-label role control by intervals that exclude zero.
- Tie: the role arm and the baseline differ by less than the equivalence margin (0.8 F1 points).
- Failure: the role arm is below the baseline with an interval that excludes zero, or beats the baseline but not the shuffled-label control (capacity, not discourse knowledge).
