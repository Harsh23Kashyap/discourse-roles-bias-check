"""Pre-seal development run: baseline arms only (no discourse features) on the development slice, round 9."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import basil_features as bf  # noqa: E402

OUT = os.path.join(PKG, "results/dev-baseline-2")


def main():
    os.makedirs(OUT, exist_ok=False)
    t0 = time.time()
    articles = bf.load_basil()
    enc = bf.load_encoder()
    summary = {"round": bf.DEV_SLICE_ROUND, "articles": len(articles)}
    recs = {}
    ctx_feats = bf.embed_articles(enc, articles, with_context=True)
    arms = {"no_context": bf.embed_articles(enc, articles, with_context=False), "context": ctx_feats,
            "context_plus_9_noise": bf.add_noise_features(ctx_feats, 9, seed=0)}
    for arm, feats in arms.items():
        recs[arm] = bf.run_round(bf.DEV_SLICE_ROUND, articles, feats, seed=0)
        p, r, f = bf.pooled(recs[arm])
        summary[arm] = {"precision": p, "recall": r, "f1": f, "threshold": recs[arm][0]["threshold"], "C": recs[arm][0]["C"],
                        "test_articles": len(recs[arm]), "test_sentences": sum(len(x["y"]) for x in recs[arm]),
                        "test_positives": sum(sum(x["y"]) for x in recs[arm])}
        with open(os.path.join(OUT, f"{arm}-predictions.jsonl"), "x") as f_out:
            for rec in recs[arm]:
                f_out.write(json.dumps(rec) + "\n")
    cohort_triples = 10 * len(bf.COHORT_ROUNDS)
    for name, a, b in (("context_minus_no_context_f1", "no_context", "context"),
                       ("noise_minus_context_f1", "context", "context_plus_9_noise")):
        diff, lo, hi, se = bf.paired_bootstrap(recs[a], recs[b], n_boot=2000, seed=0)
        summary[name] = {"diff": diff, "ci95": [lo, hi], "bootstrap_se": se, "clusters": "triples",
                         "scaled_se_at_cohort": se * (10 / cohort_triples) ** 0.5}
    summary["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "summary.json"), "x") as f_out:
        json.dump(summary, f_out, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
