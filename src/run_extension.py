"""Sealed runner: BASIL bias heads with and without NewsDiscourse role probabilities, cohort rounds 0 to 8."""
import json
import os
import sys
import time

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = "../../toolkit"
sys.path.insert(0, os.path.join(PKG, "src"))
import basil_features as bf  # noqa: E402

OUT = os.path.join(PKG, "results/extension-run-1")


def guard(pkg=PKG, out=OUT):
    """Problems that block a run: missing or broken seal, or an existing output directory."""
    sys.path.insert(0, TOOLKIT)
    from prt import integrity
    if not os.path.exists(os.path.join(pkg, "results/freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(out):
        problems.append(f"output exists, refusing to overwrite: {out}")
    return problems


def role_probabilities(encoder, articles, shuffle_seed=None):
    docs = bf.load_newsdiscourse("train")
    x = np.vstack([bf.context_features(np.asarray(encoder.encode(s), dtype=np.float64)) for s, _ in docs])
    y = np.array([bf.ROLE_LABELS.index(r) for _, roles in docs for r in roles])
    if shuffle_seed is not None:
        y = np.random.default_rng(shuffle_seed).permutation(y)
    scaler = StandardScaler().fit(x)
    clf = LogisticRegression(C=1.0, max_iter=3000).fit(scaler.transform(x), y)
    probs = []
    for _, _, sents, _ in articles:
        p = clf.predict_proba(scaler.transform(bf.context_features(np.asarray(encoder.encode(sents), dtype=np.float64))))
        full = np.zeros((len(sents), len(bf.ROLE_LABELS)))
        full[:, clf.classes_] = p
        probs.append(full)
    return probs, len(y)


def main():
    problems = guard()
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    os.makedirs(OUT, exist_ok=False)
    progress = os.path.join(OUT, "progress.jsonl")
    t0 = time.time()
    articles = bf.load_basil()
    enc = bf.load_encoder()
    ctx = bf.embed_articles(enc, articles, with_context=True)
    roles, n_role = role_probabilities(enc, articles)
    shuffled, _ = role_probabilities(enc, articles, shuffle_seed=0)
    arms = {"A_context": ctx,
            "B_context_roles": [np.hstack([c, r]) for c, r in zip(ctx, roles)],
            "S_context_shuffled_roles": [np.hstack([c, r]) for c, r in zip(ctx, shuffled)]}
    recs = {}
    for arm, feats in arms.items():
        recs[arm] = []
        for k in bf.COHORT_ROUNDS:
            recs[arm] += bf.run_round(k, articles, feats, seed=0)
            with open(progress, "a") as f:
                f.write(json.dumps({"arm": arm, "round": k, "seconds": round(time.time() - t0, 1)}) + "\n")
        with open(os.path.join(OUT, f"{arm}-predictions.jsonl"), "x") as f:
            for rec in recs[arm]:
                f.write(json.dumps(rec) + "\n")
    summary = {"rounds": list(bf.COHORT_ROUNDS), "role_training_sentences": n_role}
    for arm in arms:
        p, r, f1 = bf.pooled(recs[arm])
        summary[arm] = {"precision": p, "recall": r, "f1": f1}
    a = {x["article"]: x for x in recs["A_context"]}
    b = {x["article"]: x for x in recs["B_context_roles"]}
    summary["discordant_sentences_A_B"] = int(sum(np.sum(np.array(a[k]["pred"]) != np.array(b[k]["pred"])) for k in a))
    for name, lo_arm, hi_arm in (("B_minus_A_f1", "A_context", "B_context_roles"),
                                 ("B_minus_S_f1", "S_context_shuffled_roles", "B_context_roles")):
        d, lo, hi, se = bf.paired_bootstrap(recs[lo_arm], recs[hi_arm], n_boot=2000, seed=0)
        summary[name] = {"diff": d, "ci95": [lo, hi], "bootstrap_se": se}
    summary["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
