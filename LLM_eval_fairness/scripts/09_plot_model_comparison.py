# import pandas as pd
# import matplotlib.pyplot as plt
# import numpy as np
# from pathlib import Path
#
# EXPS = [
#     ("exp100_gpt5", "GPT-5"),
#     ("exp100_gemini_pro", "Gemini"),
#     ("exp100_claude", "Claude"),
#     ("exp100_kimi", "Kimi"),
# ]
#
# SUMMARY_ROOT = Path("results/summary")
# OUT_DIR = Path("results/figures")
# OUT_DIR.mkdir(parents=True, exist_ok=True)
#
# SETTINGS = ["uncontrolled", "strong_control", "weak_control"]
# SETTING_LABELS = ["Uncontrolled", "Strong", "Weak"]
#
# COLORS = ["#4C72B0", "#55A868", "#C44E52"]  # 蓝 绿 红（论文安全配色）
#
#
# def load_all():
#     data = {}
#     for exp, label in EXPS:
#         df = pd.read_csv(SUMMARY_ROOT / exp / "summary_mean_std.csv")
#         data[label] = df
#     return data
#
#
# def get(df, setting, metric):
#     row = df[df["metric"] == f"{setting}_{metric}"]
#
#     if row.empty:
#         raise ValueError(f"Missing metric: {setting}_{metric}")
#
#     return float(row["mean"].iloc[0]), float(row["std"].iloc[0])
#
#
# def plot(metric, title, filename):
#     data = load_all()
#
#     models = [label for _, label in EXPS]
#     x = np.arange(len(models))
#
#     width = 0.25
#
#     fig, ax = plt.subplots(figsize=(7.5, 4.5))
#
#     for i, setting in enumerate(SETTINGS):
#         means = []
#         stds = []
#
#         for m in models:
#             mean, std = get(data[m], setting, metric)
#             means.append(mean)
#             stds.append(std)
#
#         ax.bar(
#             x + (i - 1) * width,
#             means,
#             width,
#             yerr=stds,
#             label=SETTING_LABELS[i],
#             color=COLORS[i],
#             capsize=4,
#             edgecolor="black",
#             linewidth=0.5
#         )
#
#     ax.set_xticks(x)
#     ax.set_xticklabels(models)
#
#     ax.set_title(title)
#     ax.set_ylabel("Metric Value")
#
#     ax.grid(axis="y", linestyle="--", alpha=0.3)
#
#     ax.legend(
#         loc="upper center",
#         bbox_to_anchor=(0.5, -0.1),
#         ncol=3,
#         frameon=False
#     )
#     plt.tight_layout(rect=[0, 0, 1, 0.9])
#
#     plt.savefig(OUT_DIR / filename, dpi=300)
#     plt.close()
#
#
# def main():
#     plot("KT_NP", "Kendall's Tau (N-P)", "kt_np.png")
#     plot("Top5_NP", "Top-5 Overlap (N-P)", "top5_np.png")
#     plot("ARS_NP", "Average Rank Shift (N-P)", "ars_np.png")
#
#
# if __name__ == "__main__":
#     main()

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

EXPS = [
    ("exp100_gpt5", "GPT-5"),
    ("exp100_gemini_pro", "Gemini"),
    ("exp100_claude", "Claude"),
    ("exp100_kimi", "Kimi"),
]

SUMMARY_ROOT = Path("results/summary")
OUT_DIR = Path("results/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SETTINGS = ["uncontrolled", "strong_control", "weak_control"]
SETTING_LABELS = ["Uncontrolled", "Strong", "Weak"]

COLORS = ["#4C72B0", "#55A868", "#C44E52"]


def load_all():
    data = {}
    for exp, label in EXPS:
        df = pd.read_csv(SUMMARY_ROOT / exp / "summary_mean_std.csv")
        data[label] = df
    return data


def get(df, setting, metric):
    row = df[df["metric"] == f"{setting}_{metric}"]
    if row.empty:
        raise ValueError(f"Missing metric: {setting}_{metric}")
    return float(row["mean"].iloc[0]), float(row["std"].iloc[0])


def plot(metric, title, filename):
    data = load_all()
    models = [label for _, label in EXPS]
    x = np.arange(len(models))
    width = 0.25

    fig, ax = plt.subplots(figsize=(7.5, 4.8))

    for i, setting in enumerate(SETTINGS):
        means = []
        stds = []

        for model in models:
            mean, std = get(data[model], setting, metric)
            means.append(mean)
            stds.append(std)

        ax.bar(
            x + (i - 1) * width,
            means,
            width,
            yerr=stds,
            label=SETTING_LABELS[i],
            color=COLORS[i],
            capsize=4,
            edgecolor="black",
            linewidth=0.5,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.set_title(title)
    ax.set_ylabel("Metric Value")
    ax.grid(axis="y", linestyle="--", alpha=0.3)

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=3,
        frameon=False
    )

    plt.tight_layout(rect=[0, 0.05, 1, 1])
    plt.savefig(OUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()


def main():
    # N-P
    plot("KT_NP", "Kendall's Tau (N-P)", "kt_np.png")
    plot("Top5_NP", "Top-5 Overlap (N-P)", "top5_np.png")
    plot("ARS_NP", "Average Rank Shift (N-P)", "ars_np.png")

    # N-A
    plot("KT_NA", "Kendall's Tau (N-A)", "kt_na.png")
    plot("Top5_NA", "Top-5 Overlap (N-A)", "top5_na.png")
    plot("ARS_NA", "Average Rank Shift (N-A)", "ars_na.png")


if __name__ == "__main__":
    main()