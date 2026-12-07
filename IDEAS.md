# Ideas

## Candidates
1. Shuffled-label control: train the role classifier on NewsDiscourse with permuted labels, feed its 9 probabilities as the control arm. Separates role knowledge from added inputs.
2. Role-only ablation: drop the context features and test whether role probabilities alone carry the gain.
3. Per-role attribution: remove one role probability at a time and report the change in bias F1.
4. Cross-dataset check on BiasedSents (46 articles) with the same frozen heads.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is the target paper itself (Lei, Huang, Wang, Beauchamp, EMNLP 2022, https://aclanthology.org/2022.emnlp-main.682/), whose Table 7 compares concatenation against a baseline with no inputs added, so it has no equal-dimension control.

## Chosen hypothesis
Candidate 1. Mechanism: if the paper's concatenation gain comes from discourse-role knowledge transferred from NewsDiscourse labels, then role probabilities from a classifier trained on true labels raise pooled bias F1 over (a) the context baseline and (b) the same classifier trained on shuffled labels. Distinguishable outcomes: B above A and above S (knowledge); B above A but not above S (capacity or threshold effect); B not above A (no transfer at this scale).
