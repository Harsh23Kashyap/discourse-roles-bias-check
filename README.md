# Discourse roles and sentence-level media bias: a reduced-scale check

[Open the study and case explorer](https://harsh23kashyap.github.io/discourse-roles-bias-check/)


This project tests one claim from Lei, Huang, Wang and Beauchamp, "Sentence-level Media Bias Analysis Informed by Discourse Structures" (EMNLP 2022, https://aclanthology.org/2022.emnlp-main.682/): that discourse-role features raise sentence-level informational-bias F1 on the BASIL corpus. It runs on a laptop CPU with a frozen encoder, so it checks the direction of the effect, not the paper's absolute scores.

## Question
Do 9 discourse-role probabilities, added to a frozen-embedding bias classifier with neighbour and article context, raise pooled bias F1 on BASIL by the paper's +1.67 points (Table 7, Concat + Global against RoBERTa + context)?

## Finding
- Adding the role probabilities changed pooled bias F1 by -0.50 points: 30.22 with roles (arm B) against 30.72 without them (arm A). The 95% paired-bootstrap interval over 90 article triples (2,000 draws, seed 0) runs from -1.62 to +0.53.
- Control: arm S uses the same role classifier trained on shuffled labels. B minus S is +0.45 points (30.22 against 29.77), interval -0.72 to +1.64, so true role labels did not separate from shuffled ones.
- Cohort: 270 articles, 7,149 sentences and 1,127 bias sentences, rounds 0 to 8 of the paper's ten-fold scheme. Fold 9 was the development slice and is excluded.
- Verdict under the sealed protocol: inconclusive. The +1.67 target was missed; the upper end of the interval is 1.14 points below it.
- Main limit: the paper fine-tunes RoBERTa-base with a Bi-LSTM; this setup uses frozen potion-base-8M embeddings and logistic-regression heads, and the role classifier's held-out accuracy was not measured. On the development fold the context baseline reached 28.04 F1 against the paper's 41.13.

Full numbers, failures and limits are in FINDINGS.md; every claim and its evidence pointer is in CLAIMS.md and claims.json.

## What was reproduced, extended and built
- Reproduced at reduced scale: the BASIL article-level ten-fold split from the authors' fold lists and a context baseline (BASELINE_FIDELITY.md). It is 13.1 F1 points below the paper, outside the 5-point tolerance, so only relative effects are in scope.
- Extended and measured: the role-feature gain with a shuffled-label control, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- Application: a static website (website/) that lets a reader step through article triples, compare arms B, A and S per sentence, and export a case as JSON. It shows sentence positions, bias labels and model outputs, never article text.

## Install and run
From this folder, with uv installed:

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python -B validate/validate_extension.py
environment/.venv/bin/python -B validate/compare_rerun.py
```

The data and encoder downloads are listed in environment/README.md. The validator needs the BASIL fold lists and labels from the authors' repository (no license file), which are not included here; without them two of its checks fail. The extension run and the clean rerun write into fresh folders and refuse to overwrite earlier results (scripts/rerun_clean.py takes the output folder as its first argument).

Website:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`SITE_BASE` sets the base path at build time (default `./`). Preview binds 127.0.0.1.

## Evidence labels
The primary result carries `actual local execution`, `separately implemented local validation` (56 of 56 checks passed, 9 of 9 planted corruptions rejected) and `clean rerun` (every pooled F1 matched with a gap of 0.0). The website carries `locally QA checked` (42 of 42 checks). Paper-scale fine-tuning and a role-classifier accuracy check are `unrun`. Hosting is `awaiting deployment`.

## Limits
- Frozen static embeddings instead of fine-tuned RoBERTa-base, so a gain that needs fine-tuning cannot show up.
- Role probabilities come from a locally trained classifier because the paper's teacher probabilities are not released; its accuracy is unmeasured.
- One seed; 9 of 10 folds.
- The run printed 5,196 RuntimeWarning lines from matrix products; all 21,447 predicted probabilities are finite and in [0, 1].

## Licenses and credits
Our code is MIT (LICENSE). The paper is CC BY 4.0. BASIL and NewsDiscourse have no license file and are not redistributed. potion-base-8M and model2vec are MIT. Details are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Assistance and affiliation
This project was prepared with AI assistance and checked by running the code locally. It is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
