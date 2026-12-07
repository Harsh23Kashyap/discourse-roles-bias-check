# Exposure ledger

| Date | Data seen | Arms | Purpose |
|---|---|---|---|
| 2026-12-02 | BASIL round 9 test fold (fold 9: 10 triples, 30 articles, 828 sentences, 95 positives) | no context, context (C 1.0) | development baseline run 1 |
| 2026-12-02 | same fold 9 | no context, context, context plus 9 uninformative columns | development baseline run 2 and the discriminating-power check |
| 2026-12-02 | NewsDiscourse label counts for train, validation and test zips | none | label set check |

Folds 0 to 8 were used only as training and dev data in these runs; no test prediction on them has been seen. No role-probability arm has been run.

## After the seal

| Date | Data seen | Arms | Purpose |
|---|---|---|---|
| 2026-12-02 | BASIL test folds of rounds 0 to 8 (90 triples, 270 articles, 7,149 sentences, 1,127 positives) | A context, B context plus roles, S context plus shuffled roles | sealed extension run 1 (results/extension-run-1) |
| 2026-12-02 | same cohort, read from the sealed prediction files and BASIL source labels; then the same cohort predicted again | A, B, S | separate validator (results/extension-validation.json) and clean rerun 1 (results/rerun-1), no change to the protocol, code or settings |

The note above describes the state before this run. From 09:35 +0530 on 2026-12-02 the evaluation cohort has been seen by all three arms.
