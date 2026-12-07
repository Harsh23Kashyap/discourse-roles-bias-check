"""Frozen static sentence embeddings, context features and logistic-regression heads for BASIL bias detection."""
import json
import os
import zipfile

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = "../.."
BASIL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "private/upstream/bias_sentence_discourse_emnlp_2022/BASIL")
MODEL_DIR = os.path.join(ROOT, "cache/models/minishlab-potion-base-8M@bf8b056651a2c21b8d2565580b8569da283cab23")
NEWSDISCOURSE_DIR = os.path.join(ROOT, "cache/datasets/Discourse_Profiling@2005fe337d782bc98061bea6e66c11e7b7861915/data")

# Triple ids per fold, copied from the paper repository's train.py (commit cc3fbf26).
FOLDS = [
    [42, 49, 0, 78, 81, 53, 82, 79, 47, 24],
    [76, 16, 18, 62, 14, 22, 35, 5, 45, 74],
    [6, 43, 61, 30, 83, 8, 27, 29, 99, 2],
    [37, 67, 71, 12, 68, 65, 57, 51, 77, 11],
    [19, 84, 54, 92, 88, 89, 72, 28, 34, 52],
    [17, 1, 59, 33, 21, 93, 38, 46, 86, 7],
    [3, 87, 40, 66, 4, 15, 25, 13, 60, 75],
    [31, 10, 50, 91, 98, 90, 55, 70, 96, 26],
    [48, 94, 41, 85, 20, 36, 64, 23, 9, 58],
    [73, 80, 44, 69, 97, 95, 32, 39, 56, 63],
]
SOURCES = ("fox", "hpo", "nyt")
DEV_SLICE_ROUND = 9
COHORT_ROUNDS = tuple(range(9))
ROLE_LABELS = ("Main", "Main_Consequence", "Cause_Specific", "Cause_General", "Distant_Historical",
               "Distant_Anecdotal", "Distant_Evaluation", "Distant_Expectations_Consequences", "NA")


def round_split(test_fold):
    """The paper's scheme: test fold k uses fold k-1 as dev (fold 9 for k=0); the other eight train."""
    dev_fold = 9 if test_fold == 0 else test_fold - 1
    train = [f for f in range(10) if f not in (dev_fold, test_fold)]
    return train, dev_fold


def load_basil():
    """Returns a list of articles: (article_id, triple_id, sentences, informational-bias labels)."""
    articles = []
    for fold in FOLDS:
        for triple in fold:
            for src in SOURCES:
                with open(os.path.join(BASIL_DIR, f"{triple}_{src}.json")) as f:
                    art = json.load(f)
                sents = [s["sentence"] for s in art["body"]]
                labels = [int(any(a.get("bias") == "Informational" for a in s["annotations"])) for s in art["body"]]
                articles.append((f"{triple}_{src}", triple, sents, labels))
    return articles


def load_encoder():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from model2vec import StaticModel
    return StaticModel.from_pretrained(MODEL_DIR)


def context_features(emb, with_context=True):
    """Sentence embedding, optionally with previous, next and article-mean embeddings (stand-in for the Bi-LSTM)."""
    if not with_context:
        return emb
    zero = np.zeros((1, emb.shape[1]), dtype=emb.dtype)
    prev = np.vstack([zero, emb[:-1]])
    nxt = np.vstack([emb[1:], zero])
    mean = np.repeat(emb.mean(axis=0, keepdims=True), len(emb), axis=0)
    return np.hstack([emb, prev, nxt, mean])


def embed_articles(encoder, articles, with_context=True):
    return [context_features(np.asarray(encoder.encode(sents), dtype=np.float64), with_context)
            for _, _, sents, _ in articles]


def add_noise_features(feats, dim, seed):
    """Null control for the discriminating-power check: dim uninformative columns per sentence."""
    rng = np.random.default_rng(seed)
    return [np.hstack([x, rng.dirichlet(np.ones(dim), size=len(x))]) for x in feats]


C_GRID = (0.001, 0.01, 0.1)


def fit_head(x, y, seed, c):
    scaler = StandardScaler().fit(x)
    clf = LogisticRegression(C=c, max_iter=3000, random_state=seed).fit(scaler.transform(x), y)
    return scaler, clf


def prf(y, pred):
    tp = int(np.sum((pred == 1) & (y == 1)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def best_threshold(y, prob):
    grid = np.round(np.arange(0.05, 0.96, 0.01), 2)
    scores = [prf(y, (prob >= t).astype(int))[2] for t in grid]
    return float(grid[int(np.argmax(scores))])


def run_round(test_fold, articles, feats, seed=0):
    """Train on eight folds, pick the threshold on the dev fold, predict the test fold. Returns per-article predictions."""
    fold_of = {t: i for i, fold in enumerate(FOLDS) for t in fold}
    train_folds, dev_fold = round_split(test_fold)
    idx = {"train": [], "dev": [], "test": []}
    for i, (_, triple, _, _) in enumerate(articles):
        f = fold_of[triple]
        key = "train" if f in train_folds else "dev" if f == dev_fold else "test" if f == test_fold else None
        if key:
            idx[key].append(i)
    stack = lambda ids: (np.vstack([feats[i] for i in ids]), np.concatenate([articles[i][3] for i in ids]))
    xtr, ytr = stack(idx["train"])
    xdv, ydv = stack(idx["dev"])
    best = None
    for c in C_GRID:
        scaler, clf = fit_head(xtr, ytr, seed, c)
        prob_dv = clf.predict_proba(scaler.transform(xdv))[:, 1]
        thr = best_threshold(ydv, prob_dv)
        f_dv = prf(ydv, (prob_dv >= thr).astype(int))[2]
        if best is None or f_dv > best[0]:
            best = (f_dv, c, thr, scaler, clf)
    _, c, thr, scaler, clf = best
    out = []
    for i in idx["test"]:
        prob = clf.predict_proba(scaler.transform(feats[i]))[:, 1]
        out.append({"article": articles[i][0], "triple": articles[i][1], "round": test_fold, "threshold": thr, "C": c,
                    "y": [int(v) for v in articles[i][3]], "pred": [int(v) for v in (prob >= thr)],
                    "prob": [round(float(v), 6) for v in prob]})
    return out


def pooled(records):
    y = np.concatenate([r["y"] for r in records])
    pred = np.concatenate([r["pred"] for r in records])
    return prf(y, pred)


def paired_bootstrap(rec_a, rec_b, n_boot=2000, seed=0, by="triple"):
    """F1(b) minus F1(a), resampling clusters (triples by default) with replacement. Returns (diff, lo, hi, se)."""
    a = {r["article"]: r for r in rec_a}
    b = {r["article"]: r for r in rec_b}
    keys = sorted(a)
    clusters = sorted({a[k][by] for k in keys})
    members = {c: [k for k in keys if a[k][by] == c] for c in clusters}

    def counts(rec, ks):
        y = np.concatenate([rec[k]["y"] for k in ks])
        p = np.concatenate([rec[k]["pred"] for k in ks])
        return np.array([np.sum((p == 1) & (y == 1)), np.sum((p == 1) & (y == 0)), np.sum((p == 0) & (y == 1))])

    ca = {c: counts(a, members[c]) for c in clusters}
    cb = {c: counts(b, members[c]) for c in clusters}
    f1 = lambda t: 2 * t[0] / (2 * t[0] + t[1] + t[2]) if t[0] else 0.0
    diff = f1(sum(cb.values())) - f1(sum(ca.values()))
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_boot):
        pick = rng.choice(len(clusters), size=len(clusters), replace=True)
        draws.append(f1(sum(cb[clusters[j]] for j in pick)) - f1(sum(ca[clusters[j]] for j in pick)))
    draws = np.array(draws)
    return diff, float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5)), float(draws.std(ddof=1))


def load_newsdiscourse(split="train"):
    """Sentences and one content-type role per sentence from the NewsDiscourse zips; unlabelled sentences get NA."""
    z = zipfile.ZipFile(os.path.join(NEWSDISCOURSE_DIR, f"{split}.zip"))
    names = [n for n in z.namelist() if "__MACOSX" not in n and not n.endswith("/")]
    docs = []
    for ann in sorted(n for n in names if n.endswith(".ann")):
        txt = ann[:-4] + ".txt"
        if txt not in names:
            continue
        sents = {}
        for line in z.read(txt).decode("utf-8", "replace").splitlines():
            head, _, body = line.partition(" ")
            if head.startswith("S") and head[1:].isdigit() and body.strip():
                sents[int(head[1:])] = body.strip()
        roles = {}
        for line in z.read(ann).decode("utf-8", "replace").splitlines():
            parts = line.split("\t")
            if len(parts) == 3 and parts[0].startswith("T"):
                label = parts[1].split(" ")[0]
                sid = parts[2].strip()
                if label in ROLE_LABELS and sid.startswith("S") and sid[1:].isdigit():
                    roles[int(sid[1:])] = label
        order = sorted(sents)
        if order:
            docs.append(([sents[k] for k in order], [roles.get(k, "NA") for k in order]))
    return docs
