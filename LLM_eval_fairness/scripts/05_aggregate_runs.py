import glob
import os
import pandas as pd

INPUT_GLOB = os.getenv("INPUT_GLOB")
EXP_NAME = os.getenv("EXP_NAME", "exp")
OUTPUT_DIR = f"results/summary/{EXP_NAME}"
if INPUT_GLOB is None:
    raise ValueError("Please set INPUT_GLOB before running.")


SETTINGS = ["uncontrolled", "strong_control", "weak_control"]
METRICS = ["KT_NP", "KT_NA", "Top5_NP", "Top5_NA", "ARS_NP", "ARS_NA"]


def main():
    files = sorted(glob.glob(INPUT_GLOB))
    if not files:
        raise ValueError(f"No files matched: {INPUT_GLOB}")

    dfs = [pd.read_csv(f) for f in files]
    df = pd.concat(dfs, ignore_index=True)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    per_run_csv = os.path.join(OUTPUT_DIR, "all_runs_metrics.csv")
    df.to_csv(per_run_csv, index=False)

    summary_rows = []
    for setting in SETTINGS:
        for metric in METRICS:
            col = f"{setting}_{metric}"
            summary_rows.append({
                "metric": col,
                "mean": df[col].mean(),
                "std": df[col].std(ddof=1) if len(df) > 1 else 0.0,
            })

    summary = pd.DataFrame(summary_rows)
    summary["mean_std"] = summary.apply(
        lambda r: f"{r['mean']:.3f} ± {r['std']:.3f}", axis=1
    )

    summary_csv = os.path.join(OUTPUT_DIR, "summary_mean_std.csv")
    summary.to_csv(summary_csv, index=False)

    print("\n=== PER-RUN METRICS ===")
    print(df)

    print("\n=== SUMMARY (MEAN ± STD) ===")
    print(summary[["metric", "mean_std"]])

    print(f"\nSaved: {per_run_csv}")
    print(f"Saved: {summary_csv}")


if __name__ == "__main__":
    main()