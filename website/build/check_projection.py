"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
ARMS = {"A": "A_context", "B": "B_context_roles", "S": "S_context_shuffled_roles"}


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    projected = {art["id"]: (case, art) for case in data["cases"] for art in case["articles"]}
    seen = 0
    for arm, name in ARMS.items():
        with open(os.path.join(PKG, data["source_run"], f"{name}-predictions.jsonl")) as f:
            for line in f:
                row = json.loads(line)
                case, art = projected.get(row["article"], (None, None))
                if art is None:
                    problems.append(f"{row['article']} missing from data.json")
                    continue
                seen += 1
                got = art[arm]
                if case["triple"] != row["triple"] or case["round"] != row["round"] or art["y"] != row["y"]:
                    problems.append(f"{row['article']}: triple, round or labels differ")
                if got["pred"] != row["pred"] or got["threshold"] != row["threshold"]:
                    problems.append(f"{row['article']} arm {arm}: predictions or threshold differ")
                if got["p1000"] != [round(p * 1000) for p in row["prob"]]:
                    problems.append(f"{row['article']} arm {arm}: probabilities differ")
    if seen != 3 * len(projected):
        problems.append(f"{seen} prediction rows matched for {len(projected)} projected articles")
    for p in problems[:20]:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(projected)} articles, {len(data['cases'])} cases)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
