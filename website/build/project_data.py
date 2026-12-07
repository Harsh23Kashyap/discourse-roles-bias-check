"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension-run-1"
ARMS = {"A": "A_context", "B": "B_context_roles", "S": "S_context_shuffled_roles"}
OUTLETS = {"fox": "Fox News", "nyt": "The New York Times", "hpo": "HuffPost"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_rows(arm):
    with open(os.path.join(PKG, RUN, f"{ARMS[arm]}-predictions.jsonl")) as f:
        return [json.loads(line) for line in f]


def build_cases():
    """One case per article triple; probabilities kept in thousandths, which the viewer shows to three decimals."""
    rows = {arm: read_rows(arm) for arm in ARMS}
    cases = {}
    for i, a in enumerate(rows["A"]):
        art = {"id": a["article"], "outlet": OUTLETS[a["article"].split("_")[1]], "y": a["y"]}
        for arm in ARMS:
            r = rows[arm][i]
            assert r["article"] == a["article"] and r["y"] == a["y"], f"{arm} row {i} does not line up with arm A"
            art[arm] = {"pred": r["pred"], "p1000": [round(p * 1000) for p in r["prob"]], "threshold": r["threshold"]}
        case = cases.setdefault(a["triple"], {"triple": a["triple"], "round": a["round"], "articles": []})
        case["articles"].append(art)
    order = {"fox": 0, "nyt": 1, "hpo": 2}
    for case in cases.values():
        case["articles"].sort(key=lambda x: order[x["id"].split("_")[1]])
    return [cases[k] for k in sorted(cases)]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "source_run": RUN, "cases": build_cases()}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
