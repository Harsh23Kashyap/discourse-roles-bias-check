# validate

- validate_extension.py: separate validator. Recomputes pooled precision, recall and F1, the discordant count, both paired-bootstrap intervals and the verdict from the prediction files, PROTOCOL.md and the BASIL labels. It imports no runner module. `--run-dir`, `--out`, `--dry-run`.
- compare_rerun.py: compares a rerun folder with the sealed run (tolerance 0.001 on every pooled F1, same sign of B minus A) and writes results/rerun.json.

The validator reads the BASIL fold lists and labels from private/upstream at run time. Without that local copy, two checks fail.
