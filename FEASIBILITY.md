# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, CPU only).

- Tools: Python 3.12 inside a uv environment (uv 0.11.31), numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, model2vec 0.6.0, pytest 8.3.5. Lockfile: environment/uv.lock.
- Install commands used: `cd environment && uv lock && uv sync`.
- Encoder: minishlab/potion-base-8M at revision bf8b056651a2c21b8d2565580b8569da283cab23 (MIT), files in the shared cache `cache/models/minishlab-potion-base-8M@bf8b056651a2c21b8d2565580b8569da283cab23`. model.safetensors sha256 f65d0f325faadc1e121c319e2faa41170d3fa07d8c89abd48ca5358d9a223de2 (30,236,760 bytes); tokenizer.json sha256 e67e803f624fb4d67dea1c730d06e1067e1b14d830e2c2202569e3ef0f70bb50; config.json sha256 2a6ac0e9aaa356a68a5688070db78fc3a464fefe85d2f06a1905ce3718687553. Safetensors only, loaded offline.
- BASIL: the paper repository's copy, commit cc3fbf26bc3f0776ef22a38e94e72e971d73c98d, 300 JSON files (3.7 MB), kept in private/ (no license).
- NewsDiscourse: https://github.com/prafulla77/Discourse_Profiling at commit 2005fe337d782bc98061bea6e66c11e7b7861915 (shallow clone, 4.5 MB, no license, local use only) in `cache/datasets/`. data/train.zip sha256 9255df5e832c54a75802640e45d9b0f20329e60f03d8b0b16b2daccbb0aac518, validation.zip f4d38c26f105de54b57c37528e32afa7fffce991ddbbb97e6a7f7869031630da, test.zip bc969e6d4fe83f1e66799cb700058650f45156d7cb7acac27bc2857ec5e7b0a7. The train split has 502 annotated documents (10,621 sentences, each with one content label as parsed by src/basil_features.py) and 9 content labels (8 roles plus NA) besides a separate Speech tag, a likely but unconfirmed explanation for the 9 probability columns in the paper code.
- Preflight: 6 of 6 tests pass (`environment/.venv/bin/python -m pytest -q tests`). The development baseline (3 arms, one round) took 3.7 s of compute, 5.5 s with loading. The extension's role classifier (NewsDiscourse train sentences, 1,024 inputs, 9 classes) is untimed.
