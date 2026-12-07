# Third-party notices

## Design review
- Unslop skill and its signs list (references/signs.md) by Damir Sokolovsky, CC BY 4.0, commit 620163e. Used as a checklist when reviewing the website screenshots (website/UNSLOP_REVIEW.md). No text or code from it is copied into the site.

## Paper
- Yuanyuan Lei, Ruihong Huang, Lu Wang, Nick Beauchamp. Sentence-level Media Bias Analysis Informed by Discourse Structures. EMNLP 2022. ACL Anthology, CC BY 4.0: https://aclanthology.org/2022.emnlp-main.682/

## Data
- BASIL (Fan et al., EMNLP-IJCNLP 2019), https://github.com/launchnlp/BASIL. No license file. The website shows only sentence positions, the binary bias labels and our model outputs, never article text.
- NewsDiscourse (Choubey et al., ACL 2020), https://github.com/prafulla77/Discourse_Profiling. No license file. Used locally to train the role classifier; nothing from it is shipped.

## Model and software
- potion-base-8M by Minish Lab, MIT license, loaded through model2vec 0.6.0 (MIT).
- Python packages pinned in environment/uv.lock: numpy, scipy and scikit-learn (BSD-3-Clause), pytest (MIT).
- Website build: Vite (MIT) and TypeScript (Apache-2.0), development dependencies only.
