# Paper selection

Checked 2026-12-02. Speed-first rule for this package: shortlist at most 2 papers, take the first that passes the feasibility gate (CPU-only Apple laptop, free pip tools, public data, primary experiment plus its clean rerun in about 30 minutes, so about 15 minutes per run). Candidates came from the professor's public GitHub repositories (https://github.com/yuanyuanlei-nlp) and their ACL Anthology entries. Candidate 1 passed at reduced scale, so candidate 2 was only checked for authorship, license and pipeline shape.

## Candidate 1: Sentence-level Media Bias Analysis Informed by Discourse Structures

- Venue and year: EMNLP 2022 (main conference), pages 10040 to 10050
- Authors and affiliations (from the PDF first page): Yuanyuan Lei (first author, Texas A&M University), Ruihong Huang (Texas A&M University), Lu Wang (University of Michigan), Nick Beauchamp (Northeastern University). The work predates her UF appointment.
- Open access: https://aclanthology.org/2022.emnlp-main.682.pdf (11 pages). The Anthology states that material published in or after 2016 is under CC BY 4.0.
- Code: https://github.com/yuanyuanlei-nlp/bias_sentence_discourse_emnlp_2022 at commit cc3fbf26bc3f0776ef22a38e94e72e971d73c98d. No LICENSE file in the repository. The code stays in private/ and any experiment reimplements the mechanism.
- Data:
  - BASIL (Fan et al., 2019): 300 articles in 100 event triples (Fox News, New York Times, HuffPost). A processed copy ships in the code repository. I recounted it: 7,977 sentences, of which 1,222 carry an informational-bias annotation. Both counts match the paper's Table 4. Upstream https://github.com/launchnlp/BASIL has no LICENSE file and its README states no terms.
  - BiasedSents (Lim et al., 2020): 46 article files in the repository; 842 sentences per the paper's Table 4 (not recounted). Upstream https://github.com/skymoonlight/biased-sents-annotation has no LICENSE file.
  - NewsDiscourse (Choubey et al., 2020), the training data for the discourse-role teacher: https://github.com/prafulla77/Discourse_Profiling, no LICENSE file.
  - PDTB 2.0 trains the local relation teachers. It is an LDC corpus; the repository's processed copy is not used here.
  - The teacher soft labels that train.py reads (BASIL_discourse_probability, BASIL_comp_probability, BASIL_cont_probability) are not in the repository.
- Feasibility gate:
  - Authorship: pass (first author, verified on the PDF).
  - Access: pass (open PDF, sha256 recorded in READ_COVERAGE.json).
  - Artifact: partial. Code is public but unlicensed, so it is private use only and the mechanism gets reimplemented. Teacher outputs are missing.
  - Data: pass with a caveat. All corpora are publicly downloadable but carry no license, so they are used locally and never redistributed.
  - Compute fit at paper scale: fail. Section 4.5 reports about two hours of ten-fold cross validation for the full model and one hour for the baselines on an RTX 3090, with RoBERTa-base fine-tuned for 5 epochs per fold.
  - Compute fit at reduced scale: pass (estimate, unrun). Plan: a frozen small encoder embeds each sentence once; logistic-regression heads replace the fine-tuned layers; article-level ten-fold cross validation reuses the repository's fold lists. The global discourse-role features come from a role classifier trained on NewsDiscourse with the same frozen embeddings. Estimated under 15 minutes per run on this CPU, not yet measured; the design stage must time a one-fold pilot first. All tools are pip installable (scikit-learn, a small sentence encoder).
  - Scale: partial. The reduced setup can test the paper's feature-concatenation claim (Table 7, BASIL: "+ Global News Discourse Structure" features raise precision from 40.71 to 42.65 and recall from 41.57 to 42.96 over "RoBERTa + context"). It cannot test the distillation headline (recall 41.57 to 49.84), which needs encoder fine-tuning. A frozen encoder may also give a weaker baseline in which the gain does not show; that risk is stated, not assumed away.
- Substance scores: scientific value 21/30, centrality 23/25, headroom 14/20, scale invariance 7/15, application and fit 8/10. Total 73/100.
  - Centrality: first-author paper on sentence-level media bias. Her EMNLP 2023 and NAACL 2024 papers on discourse structures and event relation graphs continue the same news line (her site news and GitHub repositories).
  - Headroom: the reported gains have small denominators (1,222 bias sentences out of 7,977 on BASIL, 290 out of 842 on BiasedSents). The abstract's BiasedSents recall gain (8.62) matches the local-only distillation row, not the full model (7.93 in Table 7 and Table 8).
  - Scale invariance is low because the headline mechanism is fine-tuning based.

## Candidate 2: Sentence-level Media Bias Analysis with Event Relation Graph

- Venue and year: NAACL 2024 (long papers), https://aclanthology.org/2024.naacl-long.292/
- Authors (from the Anthology citation metadata): Yuanyuan Lei (first author), Ruihong Huang. I did not check affiliations in this paper's PDF.
- Code: https://github.com/yuanyuanlei-nlp/sentence_level_media_bias_naacl_2024 at commit b3679f97b2175336e0d1076438bff4ca60521acb. No LICENSE file.
- Data: the same BASIL and BiasedSents copies as candidate 1. The event relation stage uses MAVEN-ERE labels (file mavenere_event_relation_label.py); I did not check that dataset's license.
- Feasibility gate: not evaluated past authorship and license, because candidate 1 passed first. The repository trains an event relation graph model before the bias model (build_event_relation_graph.py, training_event_relation_graph.py), which points to a heavier CPU cost than candidate 1.
- Substance scores: not scored (gate not run).

## Chosen paper

Chosen paper: Sentence-level Media Bias Analysis Informed by Discourse Structures (Lei, Huang, Wang, Beauchamp, EMNLP 2022).

Why it won:
- It is the first shortlisted paper to pass the gate at reduced scale.
- It analyses a released, annotated news dataset (BASIL, 300 articles, 7,977 sentences) that fits frozen small-encoder and classical methods on this CPU.
- It needs no LLM generation and no paid API.

The experiment targets the paper's feature-concatenation comparison on BASIL, not its distillation headline. That limit carries into every later claim.
