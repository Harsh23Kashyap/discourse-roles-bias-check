# src

- basil_features.py: shared helpers. Loads BASIL and NewsDiscourse, builds the round splits from the authors' fold lists, embeds sentences with frozen potion-base-8M plus neighbour and article-mean context, fits logistic-regression heads, picks thresholds, and computes pooled scores and the paired bootstrap.
- run_extension.py: the sealed extension. Trains the role classifier on true and on shuffled NewsDiscourse labels, runs arms A, B and S over rounds 0 to 8, picks C and the threshold inside each training round, and writes prediction files and summary.json. It checks the seal and refuses to overwrite an existing output folder.

Both files are sealed (results/freeze.json). Do not edit them; changes go through an amendment.
