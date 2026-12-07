"""Check a case export from the viewer against the bundled data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Recomputes every count in the export from the per-sentence records and checks the provenance fields.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def counts(y, pred):
    tp = sum(1 for a, b in zip(y, pred) if a == 1 and b == 1)
    return {"flagged": sum(pred), "hits": tp, "missed": sum(y) - tp, "false_flags": sum(pred) - tp}


def main(argv):
    if len(argv) < 2:
        print("usage: check_export.py <export.json> [data.json]")
        return 2
    exp = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if data_path is None:
        print("FAIL no data.json found")
        return 1
    data = json.load(open(data_path))
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "triple", "comparison", "articles"):
        if key not in exp:
            problems.append(f"missing {key}")
    if problems:
        print("FAIL", "; ".join(problems))
        return 1
    if exp["data_sha256"] != data["data_sha256"] or exp["package_version"] != data["package_version"]:
        problems.append("provenance does not match the bundled data")
    known = {c["id"] for c in data["claims"]}
    problems += [f"unknown claim id {cid}" for cid in exp["claim_ids"] if cid not in known]
    case = next((c for c in data["cases"] if c["triple"] == exp["triple"]), None)
    if case is None:
        problems.append(f"triple {exp['triple']} not in the data")
    else:
        if exp.get("round") != case["round"]:
            problems.append("round differs")
        arms = exp["comparison"]
        if len(arms) != 2 or any(a not in ("A", "B", "S") for a in arms):
            problems.append(f"bad comparison {arms}")
        by_id = {a["id"]: a for a in case["articles"]}
        if sorted(a["id"] for a in exp["articles"]) != sorted(by_id):
            problems.append("article list differs from the case")
        for art in exp["articles"]:
            src = by_id.get(art["id"])
            if src is None:
                continue
            if art["sentences"] != len(src["y"]) or art["bias_sentences"] != sum(src["y"]):
                problems.append(f"{art['id']}: sentence or bias count differs")
            for arm in arms:
                if art["arms"].get(arm) != counts(src["y"], src[arm]["pred"]):
                    problems.append(f"{art['id']} arm {arm}: counts differ")
            disagree = [i + 1 for i, (p, q) in enumerate(zip(src[arms[0]]["pred"], src[arms[1]]["pred"])) if p != q]
            if art["disagreements"] != disagree:
                problems.append(f"{art['id']}: disagreeing sentences differ")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"(triple {exp['triple']}, {len(exp['articles'])} articles)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
