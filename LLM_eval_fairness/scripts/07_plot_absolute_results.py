import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

INPUT_PATH = os.getenv("INPUT_PATH", "results/summary/summary_mean_std.csv")
OUTPUT_PATH = os.getenv("OUTPUT_PATH", "results/figures/fig_absolute_results.png")

SETTINGS = ["uncontrolled", "strong_control", "weak_control"]
SETTING_LABELS = ["Uncontrolled", "Strong Control", "Weak Control"]

METRICS = [
    ("KT (N-P)", "KT_NP"),
    ("KT (N-A)", "KT_NA"),
    ("Top-5 (N-P)", "Top5_NP"),
    ("Top-5 (N-A)", "Top5_NA"),
    ("ARS (N-P)", "ARS_NP"),
    ("ARS (N-A)", "ARS_NA"),
]


def get_stats(df, setting, metric):
    row = df[df["metric"] == f"{setting}_{metric}"].iloc[0]
    return float(row["mean"]), float(row["std"])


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

    labels = [m[0] for m in METRICS]
    y_positions = np.arange(len(labels))[::-1]

    fig, ax = plt.subplots(figsize=(11.5, 6.5))

    offsets = [-0.22, 0.0, 0.22]
    markers = ["o", "s", "^"]

    for s_idx, setting in enumerate(SETTINGS):
        means = []
        stds = []
        for _, metric_key in METRICS:
            mean, std = get_stats(df, setting, metric_key)
            means.append(mean)
            stds.append(std)

        y = y_positions + offsets[s_idx]

        ax.errorbar(
            means,
            y,
            xerr=stds,
            fmt=markers[s_idx],
            markersize=7,
            capsize=4,
            elinewidth=1.3,
            linewidth=0,
            label=SETTING_LABELS[s_idx]
        )

    ax.set_yticks(y_positions)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Metric Value")
    ax.set_title("Ranking Consistency Across Prompt Settings")
    ax.grid(axis="x", linestyle="--", alpha=0.35)

    fig.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=3,
        frameon=False
    )

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()