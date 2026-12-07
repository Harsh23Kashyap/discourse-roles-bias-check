"""Separate validator for the sealed extension run.

Recomputes pooled precision, recall and F1, the discordant count, both paired
bootstrap intervals and the protocol verdict from the three prediction files,
PROTOCOL.md and the BASIL source labels. It does not import the runner.
"""
import argparse
import copy
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ARMS = ["A_context", "B_context_roles", "S_context_shuffled_roles"]
C_GRID = {0.001, 0.01, 0.1}
THRESHOLDS = {round(0.05 + 0.01 * i, 2) for i in range(91)}
COHORT = {"triples": 90, "articles": 270, "sentences": 7149, "positives": 1127}
ROUNDS = list(range(9))
DRAWS, SEED = 2000, 0
TIE_MARGIN = 0.008
DISCORDANT_FLOOR = 30
# Monte Carlo allowance for an independently coded percentile interval at 2,000 draws
CI_TOL = 0.0015
EXACT_TOL = 1e-9
UPSTREAM = ROOT / "private/upstream/bias_sentence_discourse_emnlp_2022"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_run(run_dir):
    run_dir = Path(run_dir)
    arms = {}
    for arm in ARMS:
        with open(run_dir / f"{arm}-predictions.jsonl") as fh:
            arms[arm] = [json.loads(line) for line in fh if line.strip()]
    summary = json.loads((run_dir / "summary.json").read_text())
    with open(run_dir / "progress.jsonl") as fh:
        progress = [json.loads(line) for line in fh if line.strip()]
    return {"arms": arms, "summary": summary, "progress": progress}


def fold_lists():
    path = UPSTREAM / "train.py"
    if not path.exists():
        return None
    folds = {}
    for m in re.finditer(r"^folder(\d)\s*=\s*\[([0-9,\s]+)\]", path.read_text(), re.M):
        folds[int(m.group(1))] = [int(x) for x in m.group(2).split(",")]
    return folds if len(folds) == 10 else None


def source_labels(article):
    path = UPSTREAM / "BASIL" / f"{article}.json"
    if not path.exists():
        return None
    body = json.loads(path.read_text())["body"]
    return [int(any(a.get("bias") == "Informational" for a in s["annotations"])) for s in body]


def counts(rows):
    tp = fp = fn = tn = 0
    for r in rows:
        for y, p in zip(r["y"], r["pred"]):
            tp += y == 1 and p == 1
            fp += y == 0 and p == 1
            fn += y == 1 and p == 0
            tn += y == 0 and p == 0
    return tp, fp, fn, tn


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
    return p, r, f


def triple_counts(rows):
    out = {}
    for r in rows:
        c = out.setdefault(r["triple"], [0, 0, 0])
        for y, p in zip(r["y"], r["pred"]):
            c[0] += y == 1 and p == 1
            c[1] += y == 0 and p == 1
            c[2] += y == 1 and p == 0
    return out


def bootstrap(run, arm_x, arm_y):
    tx, ty = triple_counts(run["arms"][arm_x]), triple_counts(run["arms"][arm_y])
    keys = sorted(tx)
    cx = np.array([tx[k] for k in keys], dtype=float)
    cy = np.array([ty[k] for k in keys], dtype=float)
    rng = np.random.default_rng(SEED)
    diffs = np.empty(DRAWS)
    for i in range(DRAWS):
        idx = rng.integers(0, len(keys), len(keys))
        sx, sy = cx[idx].sum(0), cy[idx].sum(0)
        fx = 2 * sx[0] / (2 * sx[0] + sx[1] + sx[2])
        fy = 2 * sy[0] / (2 * sy[0] + sy[1] + sy[2])
        diffs[i] = fx - fy
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return float(lo), float(hi), float(diffs.std(ddof=1))


def verdict(ba_ci, bs_ci, discordant):
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive"
    if ba_ci[0] > 0 and bs_ci[0] > 0:
        return "supported"
    if ba_ci[0] > 0 and bs_ci[0] <= 0 <= bs_ci[1]:
        return "capacity only"
    if -TIE_MARGIN <= ba_ci[0] and ba_ci[1] <= TIE_MARGIN:
        return "tie"
    if ba_ci[1] < 0:
        return "failure"
    return "inconclusive"


def content_checks(run, folds):
    """Every check that reads the run's content; used for both the real run and the planted corruptions."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    arms, summary = run["arms"], run["summary"]
    ref = arms["A_context"]
    for arm in ARMS:
        rows = arms[arm]
        arts = [r["article"] for r in rows]
        add(f"{arm}: {COHORT['articles']} unique articles", len(rows) == COHORT["articles"] and len(set(arts)) == len(arts),
            f"{len(rows)} rows, {len(set(arts))} unique")
        add(f"{arm}: article prefix equals triple id", all(r["article"].split("_")[0] == str(r["triple"]) for r in rows))
        lens_ok = all(len(r["y"]) == len(r["pred"]) == len(r["prob"]) for r in rows)
        add(f"{arm}: y, pred and prob lengths agree per article", lens_ok)
        n_sent = sum(len(r["y"]) for r in rows)
        n_pos = sum(sum(r["y"]) for r in rows)
        add(f"{arm}: {COHORT['sentences']} sentences and {COHORT['positives']} positives",
            n_sent == COHORT["sentences"] and n_pos == COHORT["positives"], f"{n_sent} sentences, {n_pos} positives")
        by_triple = {}
        for r in rows:
            by_triple.setdefault(r["triple"], set()).add((r["article"].split("_", 1)[1], r["round"]))
        ok = len(by_triple) == COHORT["triples"] and all(
            len(v) == 3 and {o for o, _ in v} == {"fox", "hpo", "nyt"} and len({k for _, k in v}) == 1 for v in by_triple.values())
        add(f"{arm}: 90 triples, each fox, hpo and nyt in one round", ok, f"{len(by_triple)} triples")
        per_round = {}
        for r in rows:
            per_round.setdefault(r["round"], []).append(r)
        add(f"{arm}: rounds 0 to 8 only, 30 articles each",
            sorted(per_round) == ROUNDS and all(len(v) == 30 for v in per_round.values()),
            str({k: len(v) for k, v in sorted(per_round.items())}))
        settings_ok = all(len({(r["C"], r["threshold"]) for r in v}) == 1 for v in per_round.values())
        add(f"{arm}: one C and one threshold per round", settings_ok)
        add(f"{arm}: C in the protocol grid and threshold on the 0.05 to 0.95 grid",
            all(r["C"] in C_GRID and round(r["threshold"], 2) in THRESHOLDS and abs(r["threshold"] - round(r["threshold"], 2)) < 1e-9 for r in rows))
        probs = [p for r in rows for p in r["prob"]]
        add(f"{arm}: probabilities finite and in [0, 1]", all(isinstance(p, (int, float)) and math.isfinite(p) and 0 <= p <= 1 for p in probs),
            f"{len(probs)} probabilities")
        # stored probabilities carry 6 decimals, so values within 1e-6 of the threshold are ambiguous
        bad = sum(1 for r in rows for p, q in zip(r["prob"], r["pred"])
                  if abs(p - r["threshold"]) > 1e-6 and q != int(p >= r["threshold"]))
        add(f"{arm}: pred equals prob >= threshold", bad == 0, f"{bad} sentences disagree")
        if folds is not None:
            split_ok = all({r["triple"] for r in per_round.get(k, [])} == set(folds[k]) for k in ROUNDS)
            add(f"{arm}: round k test articles are the upstream fold k triples, fold 9 absent",
                split_ok and not ({r["triple"] for r in rows} & set(folds[9])))
        if arm != "A_context":
            add(f"{arm}: same article order, rounds and triples as A_context",
                [(r["article"], r["round"], r["triple"]) for r in rows] == [(r["article"], r["round"], r["triple"]) for r in ref])
            add(f"{arm}: same gold labels as A_context, article by article",
                all(a["y"] == b["y"] for a, b in zip(rows, ref)) and len(rows) == len(ref))
    labels_ok, checked = True, 0
    for r in ref:
        src = source_labels(r["article"])
        if src is None:
            continue
        checked += 1
        labels_ok &= src == r["y"]
    add("A_context gold labels equal BASIL source labels (any Informational annotation)", labels_ok and checked == COHORT["articles"],
        f"{checked} of {COHORT['articles']} articles compared")

    recomputed = {}
    for arm in ARMS:
        tp, fp, fn, tn = counts(arms[arm])
        p, r, f = prf(tp, fp, fn)
        recomputed[arm] = {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": p, "recall": r, "f1": f}
        add(f"{arm}: identity tp + fn = positives, tp + fp + fn + tn = sentences",
            tp + fn == COHORT["positives"] and tp + fp + fn + tn == COHORT["sentences"])
        rep = summary.get(arm, {})
        diffs = {k: abs(rep.get(k, float("nan")) - v) for k, v in (("precision", p), ("recall", r), ("f1", f))}
        add(f"{arm}: pooled P, R, F1 match summary.json", all(d <= EXACT_TOL for d in diffs.values()),
            f"recomputed P {p:.6f} R {r:.6f} F1 {f:.6f}")
        add(f"{arm}: F1 equals 2PR/(P+R)", abs(f - (2 * p * r / (p + r) if p + r else 0.0)) <= EXACT_TOL)

    disc = sum(1 for a, b in zip(arms["A_context"], arms["B_context_roles"]) for x, y in zip(a["pred"], b["pred"]) if x != y)
    recomputed["discordant_sentences_A_B"] = disc
    add("discordant A against B matches summary.json", disc == summary.get("discordant_sentences_A_B"), f"{disc} recomputed")

    ba = recomputed["B_context_roles"]["f1"] - recomputed["A_context"]["f1"]
    bs = recomputed["B_context_roles"]["f1"] - recomputed["S_context_shuffled_roles"]["f1"]
    ba_ci = bootstrap(run, "B_context_roles", "A_context")
    bs_ci = bootstrap(run, "B_context_roles", "S_context_shuffled_roles")
    recomputed["B_minus_A_f1"] = {"diff": ba, "ci95": [ba_ci[0], ba_ci[1]], "bootstrap_se": ba_ci[2]}
    recomputed["B_minus_S_f1"] = {"diff": bs, "ci95": [bs_ci[0], bs_ci[1]], "bootstrap_se": bs_ci[2]}
    for key, d, ci in (("B_minus_A_f1", ba, ba_ci), ("B_minus_S_f1", bs, bs_ci)):
        rep = summary.get(key, {})
        add(f"{key}: point difference matches summary.json", abs(rep.get("diff", float("nan")) - d) <= EXACT_TOL, f"{d:.6f}")
        rci = rep.get("ci95", [float("nan")] * 2)
        gap = max(abs(rci[0] - ci[0]), abs(rci[1] - ci[1]))
        add(f"{key}: bootstrap interval matches summary.json within {CI_TOL}", gap <= CI_TOL,
            f"recomputed [{ci[0]:.6f}, {ci[1]:.6f}], reported [{rci[0]:.6f}, {rci[1]:.6f}], largest gap {gap:.6f}")
    v_re = verdict(ba_ci, bs_ci, disc)
    v_rep = verdict(summary["B_minus_A_f1"]["ci95"], summary["B_minus_S_f1"]["ci95"], summary["discordant_sentences_A_B"])
    recomputed["verdict"] = v_re
    add("protocol verdict from recomputed intervals equals verdict from reported intervals", v_re == v_rep, f"{v_re} against {v_rep}")

    per_round = {}
    for arm in ARMS:
        per_round[arm] = {}
        for k in ROUNDS:
            rows = [r for r in arms[arm] if r["round"] == k]
            tp, fp, fn, _ = counts(rows)
            per_round[arm][k] = {"f1": prf(tp, fp, fn)[2], "C": rows[0]["C"] if rows else None,
                                 "threshold": rows[0]["threshold"] if rows else None}
    recomputed["per_round"] = per_round
    recomputed["rounds_B_beats_A"] = [k for k in ROUNDS if per_round["B_context_roles"][k]["f1"] > per_round["A_context"][k]["f1"]]
    prog_ok = sorted((p["arm"], p["round"]) for p in run["progress"]) == sorted((a, k) for a in ARMS for k in ROUNDS)
    add("progress.jsonl has one row per arm and round (27)", prog_ok, f"{len(run['progress'])} rows")
    return checks, recomputed


def corrupt_reorder(run):
    rows = run["arms"]["B_context_roles"]
    rows[0], rows[1] = rows[1], rows[0]


def corrupt_sentence_reorder(run):
    r = next(r for r in run["arms"]["B_context_roles"] if 0 in r["y"] and 1 in r["y"])
    i, j = r["y"].index(0), r["y"].index(1)
    for key in ("y", "pred", "prob"):
        r[key][i], r[key][j] = r[key][j], r[key][i]


def corrupt_score(run):
    r = run["arms"]["B_context_roles"][0]
    i = r["pred"].index(0)
    r["prob"][i] = min(1.0, r["threshold"] + 0.2)


def corrupt_summary_f1(run):
    run["summary"]["B_context_roles"]["f1"] += 0.002


def corrupt_membership_round(run):
    for arm in ARMS:
        run["arms"][arm][0]["round"] = 1


def corrupt_membership_drop(run):
    for arm in ARMS:
        run["arms"][arm].pop()


def corrupt_label_flip(run):
    r = run["arms"]["B_context_roles"][5]
    r["y"][0] = 1 - r["y"][0]


def corrupt_label_flip_all_arms(run):
    for arm in ARMS:
        r = run["arms"][arm][5]
        r["y"][0] = 1 - r["y"][0]


def corrupt_prediction_flip(run):
    r = run["arms"]["A_context"][3]
    r["pred"][0] = 1 - r["pred"][0]
    r["prob"][0] = 1.0 if r["pred"][0] else 0.0


CORRUPTIONS = [
    ("reorder: swap two article rows in arm B", corrupt_reorder),
    ("reorder: swap two sentences inside one arm B article", corrupt_sentence_reorder),
    ("score change: raise one arm B probability above its threshold, prediction unchanged", corrupt_score),
    ("score change: add 0.002 to arm B F1 in summary.json", corrupt_summary_f1),
    ("membership change: move one triple's first article to round 1 in every arm", corrupt_membership_round),
    ("membership change: drop the last article from every arm", corrupt_membership_drop),
    ("label flip: one gold label in arm B", corrupt_label_flip),
    ("label flip: the same gold label in all three arms", corrupt_label_flip_all_arms),
    ("prediction flip: one arm A prediction with a matching probability", corrupt_prediction_flip),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="results/extension-run-1")
    ap.add_argument("--out", default="results/extension-validation.json")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run_dir = ROOT / a.run_dir
    inputs = [Path(a.run_dir) / f"{arm}-predictions.jsonl" for arm in ARMS] + [
        Path(a.run_dir) / "summary.json", Path(a.run_dir) / "progress.jsonl", Path("PROTOCOL.md"), Path("results/freeze.json")]
    hashes = {str(p): sha256(ROOT / p) for p in inputs}

    checks = []
    seal = json.loads((ROOT / "results/freeze.json").read_text())["files"]
    changed = [f for f, h in seal.items() if sha256(ROOT / f) != h]
    checks.append({"name": "sealed files (PROTOCOL.md, runner, lockfile) match results/freeze.json", "ok": not changed,
                   "detail": f"{len(seal) - len(changed)} of {len(seal)} unchanged"})
    folds = fold_lists()
    checks.append({"name": "upstream fold lists found (10 folds of 10 triples)", "ok": folds is not None and all(len(v) == 10 for v in folds.values()),
                   "detail": "read as data from the private upstream clone at the protocol's commit"})

    run = load_run(run_dir)
    body, recomputed = content_checks(run, folds)
    checks += body

    tests = []
    for name, fn in CORRUPTIONS:
        bad = copy.deepcopy(run)
        fn(bad)
        failed = [c["name"] for c in content_checks(bad, folds)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    rec = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": hashes,
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": recomputed["B_minus_A_f1"]["diff"], **recomputed},
        "not_recomputed": ["role_training_sentences (10,621) is read from summary.json, not recounted from NewsDiscourse"],
        "bootstrap": {"unit": "article triple", "draws": DRAWS, "seed": SEED, "rng": "numpy default_rng, percentile 2.5 and 97.5",
                      "interval_tolerance": CI_TOL},
    }
    text = json.dumps(rec, indent=1, default=str)
    if a.dry_run:
        print(json.dumps({"passed": passed, "failed": [c for c in checks if not c["ok"]],
                          "corruptions": [(t["name"], t["rejected"], len(t["failed_checks"])) for t in tests],
                          "primary": recomputed["B_minus_A_f1"], "bs": recomputed["B_minus_S_f1"], "verdict": recomputed["verdict"],
                          "rounds_B_beats_A": recomputed["rounds_B_beats_A"]}, indent=1, default=str))
        return 0 if passed else 1
    with open(ROOT / a.out, "x") as fh:
        fh.write(text + "\n")
    print(f"passed={passed} checks={len(checks)} corruption_tests={len(tests)} wrote {a.out}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
