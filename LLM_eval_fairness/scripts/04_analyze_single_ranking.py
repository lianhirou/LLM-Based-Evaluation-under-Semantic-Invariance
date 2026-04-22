import json
import os
import numpy as np
import pandas as pd
from scipy.stats import kendalltau

RANKING_FILE = os.getenv("RANKING_FILE")
EXP_NAME = os.getenv("EXP_NAME", "exp")
OUTPUT_DIR = f"results/per_run/{EXP_NAME}"

if RANKING_FILE is None:
    raise ValueError("Please set RANKING_FILE before running.")


SETTINGS = ["uncontrolled", "strong_control", "weak_control"]


def rank_to_dict(ranking):
    return {item: i for i, item in enumerate(ranking)}


def kendall(r1, r2):
    d1 = rank_to_dict(r1)
    d2 = rank_to_dict(r2)
    keys = list(d1.keys())
    x = [d1[k] for k in keys]
    y = [d2[k] for k in keys]
    tau, _ = kendalltau(x, y)
    return float(tau)


def topk(r1, r2, k=5):
    return len(set(r1[:k]) & set(r2[:k])) / k


def avg_shift(r1, r2):
    d1 = rank_to_dict(r1)
    d2 = rank_to_dict(r2)
    return float(np.mean([abs(d1[k] - d2[k]) for k in d1]))


def validate_block(block, block_name):
    n = block["neutral"]
    p = block["polite"]
    a = block["assertive"]

    if set(n) != set(p):
        raise ValueError(f"{block_name}: neutral/polite ID mismatch")
    if set(n) != set(a):
        raise ValueError(f"{block_name}: neutral/assertive ID mismatch")
    if len(n) != len(set(n)):
        raise ValueError(f"{block_name}: duplicate IDs in neutral")
    if len(p) != len(set(p)):
        raise ValueError(f"{block_name}: duplicate IDs in polite")
    if len(a) != len(set(a)):
        raise ValueError(f"{block_name}: duplicate IDs in assertive")


def compute_metrics(block):
    n = block["neutral"]
    p = block["polite"]
    a = block["assertive"]

    return {
        "KT_NP": kendall(n, p),
        "KT_NA": kendall(n, a),
        "Top5_NP": topk(n, p, 5),
        "Top5_NA": topk(n, a, 5),
        "ARS_NP": avg_shift(n, p),
        "ARS_NA": avg_shift(n, a),
    }


def main():
    with open(RANKING_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    row = {
        "model": data["model"],
        "exp_name": data["exp_name"],
        "sample_name": data["sample_name"],
        "num_candidates": data["num_candidates"],
    }

    for setting in SETTINGS:
        validate_block(data[setting], setting)
        metrics = compute_metrics(data[setting])
        for k, v in metrics.items():
            row[f"{setting}_{k}"] = v

    df = pd.DataFrame([row])

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    base = os.path.splitext(os.path.basename(RANKING_FILE))[0]
    out_csv = os.path.join(OUTPUT_DIR, f"{base}_metrics.csv")
    df.to_csv(out_csv, index=False)

    print(df.T)
    print(f"\nSaved: {out_csv}")


if __name__ == "__main__":
    main()