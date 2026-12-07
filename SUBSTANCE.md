# Substance

## What an expert learns
With frozen static embeddings and logistic-regression heads, role probabilities from a locally trained NewsDiscourse classifier did not raise BASIL bias F1 (-0.50 points, 95% interval -1.62 to +0.53 over 90 article triples), so a gain of the paper's size (+1.67) falls outside what this setup shows, and whether that gain needs the fine-tuned encoder or the paper's teacher was not tested.

## Strongest objection
The role classifier's held-out accuracy was never measured, and the frozen context baseline sat 13.1 F1 points below the paper's on the development fold (28.04 against 41.13). A null here can come from weak role predictions or a weak encoder rather than from discourse roles carrying no bias signal, and the shuffled-label control (B minus S +0.45, interval -0.72 to +1.64) cannot separate those explanations.

## Auditor verdict
Accept, not parked as thin. The package answers one sealed question with a denominator (90 article triples), a shuffled-label control, a separately implemented validator (56 of 56 checks, 9 of 9 planted corruptions rejected) and an exact clean rerun. The strongest objection above stands: the null is weak evidence about discourse roles themselves, and the write-up says so. The finding should be read as "the gain did not appear in this frozen setup", not as "roles carry no bias signal".
