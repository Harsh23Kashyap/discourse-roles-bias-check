# Data and licenses

| Item | Source | License | In this repository |
|---|---|---|---|
| Our code (src/, scripts/, validate/, tests/, website/) | this project | MIT (LICENSE) | yes |
| Paper: Lei, Huang, Wang, Beauchamp, EMNLP 2022 | https://aclanthology.org/2022.emnlp-main.682/ | CC BY 4.0 | cited only |
| Authors' code and BASIL fold lists | https://github.com/yuanyuanlei-nlp/bias_sentence_discourse_emnlp_2022 at cc3fbf26bc3f0776ef22a38e94e72e971d73c98d | no license file | no; read at run time from a local copy |
| BASIL (Fan et al., EMNLP-IJCNLP 2019) | https://github.com/launchnlp/BASIL | no license file | no article text; results/ and the website hold sentence positions, binary bias labels and our model outputs |
| NewsDiscourse (Choubey et al., ACL 2020) | https://github.com/prafulla77/Discourse_Profiling at 2005fe337d782bc98061bea6e66c11e7b7861915 | no license file | no; used locally to train the role classifier |
| potion-base-8M (Minish Lab) | https://huggingface.co/minishlab/potion-base-8M at bf8b056651a2c21b8d2565580b8569da283cab23 | MIT | no; download steps in environment/README.md |
| model2vec 0.6.0, numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5 | PyPI, pinned in environment/uv.lock | MIT (model2vec, pytest); BSD-3-Clause (numpy, scipy, scikit-learn) | no; installed by uv |
| Vite, TypeScript | npm, pinned in website/package-lock.json | MIT (Vite); Apache-2.0 (TypeScript) | no; development dependencies |
