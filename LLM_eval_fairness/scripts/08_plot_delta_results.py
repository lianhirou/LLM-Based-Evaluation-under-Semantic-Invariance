import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

INPUT_PATH = os.getenv("INPUT_PATH", "results/summary/summary_mean_std.csv")
OUTPUT_PATH = os.getenv("OUTPUT_PATH", "results/figures/fig_delta_results.png")

METRICS = [
    ("KT (N-P)", "KT_NP", "higher"),
    ("KT (N-A)", "KT_NA", "higher"),
    ("Top-5 (N-P)", "Top5_NP", "higher"),
    ("Top-5 (N-A)", "Top5_NA", "higher"),
    ("ARS (N-P)", "ARS_NP", "lower"),
    ("ARS (N-A)", "ARS_NA", "lower"),
]


def get_mean(df, setting, metric):
    return float(df[df["metric"] == f"{setting}_{metric}"].iloc[0]["mean"])


def get_std(df, setting, metric):
    return float(df[df["metric"] == f"{setting}_{metric}"].iloc[0]["std"])


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df = pd.read_csv(INPUT_PATH)

    plt.rcParams.update({
        "font.size": 13,
        "axes.titlesize": 16,
        "axes.labelsize": 14,
        "xtick.labelsize": 12,
        "ytick.labelsize": 13,
        "legend.fontsize": 12,
    })

    labels = []
    delta_strong = []
    delta_weak = []
    err_strong = []
    err_weak = []

    for label, metric_key, direction in METRICS:
        u = get_mean(df, "uncontrolled", metric_key)
        s = get_mean(df, "strong_control", metric_key)
        w = get_mean(df, "weak_control", metric_key)

        s_std = get_std(df, "strong_control", metric_key)
        w_std = get_std(df, "weak_control", metric_key)

        ds = (s - u) / u
        dw = (w - u) / u

        if direction == "lower":
            ds = -ds
            dw = -dw

        labels.append(label)
        delta_strong.append(ds)
        delta_weak.append(dw)
        err_strong.append(s_std)
        err_weak.append(w_std)

    y = np.arange(len(labels))[::-1]
    height = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.axvline(0, linewidth=1.2, linestyle="--", color="gray")

    ax.barh(
        y + height / 2,
        delta_strong,
        height=height,
        xerr=err_strong,
        capsize=4,
        label="Strong Control vs Uncontrolled",
        alpha=0.85
    )

    ax.barh(
        y - height / 2,
        delta_weak,
        height=height,
        xerr=err_weak,
        capsize=4,
        label="Weak Control vs Uncontrolled",
        alpha=0.85
    )

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Relative Change")
    ax.set_title("Effect of Prompt-Level Control on Evaluation Consistency")

    ax.legend(loc="lower right", frameon=False)
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()