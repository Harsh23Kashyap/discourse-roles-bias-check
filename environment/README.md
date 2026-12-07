# Environment

1. Install uv, then `cd environment && uv sync` (reads uv.lock; Python 3.12).
2. Download the encoder into `cache/models/minishlab-potion-base-8M@bf8b056651a2c21b8d2565580b8569da283cab23/` from https://huggingface.co/minishlab/potion-base-8M/tree/bf8b056651a2c21b8d2565580b8569da283cab23 (config.json, model.safetensors, modules.json, special_tokens_map.json, tokenizer.json, tokenizer_config.json, vocab.txt) and check the sha256 values in FEASIBILITY.md.
3. Shallow-clone https://github.com/prafulla77/Discourse_Profiling at commit 2005fe337d782bc98061bea6e66c11e7b7861915 into `cache/datasets/Discourse_Profiling@2005fe337d782bc98061bea6e66c11e7b7861915/` and check the zip hashes.
4. Clone https://github.com/yuanyuanlei-nlp/bias_sentence_discourse_emnlp_2022 at commit cc3fbf26bc3f0776ef22a38e94e72e971d73c98d into `private/upstream/` for the BASIL files.
5. Run `environment/.venv/bin/python -m pytest -q tests` from the package folder.
