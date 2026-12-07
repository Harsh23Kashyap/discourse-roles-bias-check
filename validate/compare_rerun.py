"""Compare a clean rerun with the sealed run by the PROTOCOL.md rule: every pooled F1 within 0.001 and the same B minus A sign."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARMS = ["A_context", "B_context_roles", "S_context_shuffled_roles"]
F1_TOL = 0.001


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(run_dir):
    d = ROOT / run_dir
    preds = {}
    for arm in ARMS:
        with open(d / f"{arm}-predictions.jsonl") as fh:
            preds[arm] = [json.loads(line) for line in fh if line.strip()]
    with open(d / "progress.jsonl") as fh:
        progress = [json.loads(line) for line in fh if line.strip()]
    return json.loads((d / "summary.json").read_text()), preds, progress


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sealed", default="results/extension-run-1")
    ap.add_argument("--rerun", default="results/rerun-1")
    ap.add_argument("--receipt", default="results/rerun-1-receipt.json.gz")
    ap.add_argument("--out", default="results/rerun.json")
    a = ap.parse_args()
    s0, p0, g0 = load(a.sealed)
    s1, p1, g1 = load(a.rerun)

    compared, differences, info = [], [], {}
    for arm in ARMS:
        path = f"summary.{arm}.f1"
        compared.append(path)
        gap = abs(s0[arm]["f1"] - s1[arm]["f1"])
        info[path] = gap
        if gap > F1_TOL:
            differences.append({"field": path, "sealed": s0[arm]["f1"], "rerun": s1[arm]["f1"], "gap": gap})
    compared.append("sign(summary.B_minus_A_f1.diff)")
    if (s0["B_minus_A_f1"]["diff"] > 0) != (s1["B_minus_A_f1"]["diff"] > 0):
        differences.append({"field": "sign(summary.B_minus_A_f1.diff)", "sealed": s0["B_minus_A_f1"]["diff"], "rerun": s1["B_minus_A_f1"]["diff"]})

    exact = {}
    for arm in ARMS:
        for k in ("precision", "recall", "f1"):
            exact[f"summary.{arm}.{k}"] = s0[arm][k] == s1[arm][k]
    for key in ("B_minus_A_f1", "B_minus_S_f1"):
        exact[f"summary.{key}"] = s0[key] == s1[key]
    for key in ("discordant_sentences_A_B", "role_training_sentences", "rounds"):
        exact[f"summary.{key}"] = s0[key] == s1[key]
    prob_gap = 0.0
    for arm in ARMS:
        a0, a1 = p0[arm], p1[arm]
        same_rows = [(r["article"], r["round"], r["triple"]) for r in a0] == [(r["article"], r["round"], r["triple"]) for r in a1]
        exact[f"{arm}-predictions.article_order"] = same_rows
        for key in ("y", "pred", "C", "threshold"):
            exact[f"{arm}-predictions.{key}"] = same_rows and all(x[key] == y[key] for x, y in zip(a0, a1))
        if same_rows:
            prob_gap = max(prob_gap, max(abs(u - v) for x, y in zip(a0, a1) for u, v in zip(x["prob"], y["prob"])))
    exact["progress.arm_round_rows"] = [(r["arm"], r["round"]) for r in g0] == [(r["arm"], r["round"]) for r in g1]

    rec = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from environment/uv.lock, no rebuild); python -B with "
                        "PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX set to an absent directory so no bytecode is read or written; "
                        "HF_HUB_OFFLINE=1, HOME=/tmp, PATH=/usr/bin:/bin; the runner keeps no computed caches"),
        "commands": [
            "cd <toolkit> && python3 -m prt heavy -- <package>/environment/.venv/bin/python -B -c \"from prt.integrity import run_with_receipt; "
            "r = run_with_receipt(['<package>/environment/.venv/bin/python', '-B', '<package>/scripts/rerun_clean.py', 'results/rerun-1'], "
            "'<package>/results/rerun-1-receipt.json.gz', timeout=3600, env={'HF_HUB_OFFLINE': '1', 'PATH': '/usr/bin:/bin', 'HOME': '/tmp', "
            "'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPYCACHEPREFIX': '<package>/.no-pycache'}); print(r['returncode'], r['seconds'])\"",
            "cd <package> && environment/.venv/bin/python -B validate/compare_rerun.py",
        ],
        "command_note": "<package> and <toolkit> stand for the local package and toolkit folders; the absolute paths are kept out of this file",
        "driver": "scripts/rerun_clean.py runs src/run_extension.py unchanged (seal check and overwrite refusal kept) with the output directory set to results/rerun-1",
        "sealed_run": a.sealed,
        "rerun_dir": a.rerun,
        "inputs": {f"{d}/{n}": sha256(ROOT / d / n) for d in (a.sealed, a.rerun)
                   for n in ["summary.json"] + [f"{arm}-predictions.jsonl" for arm in ARMS]},
        "receipt": {"path": a.receipt, "sha256": sha256(ROOT / a.receipt)},
        "compared": compared,
        "excluded_fields": ["summary.seconds", "progress.jsonl seconds", "receipt timings"],
        "tolerances": {"summary.<arm>.f1": F1_TOL, "sign(summary.B_minus_A_f1.diff)": "exact"},
        "pooled_f1_gaps": info,
        "exact_equality_beyond_protocol": exact,
        "max_abs_probability_gap": prob_gap,
        "matched": not differences,
        "differences": differences,
    }
    with open(ROOT / a.out, "x") as fh:
        fh.write(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"matched": rec["matched"], "differences": differences, "pooled_f1_gaps": info,
                      "all_exact": all(exact.values()), "max_abs_probability_gap": prob_gap}, indent=1))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
