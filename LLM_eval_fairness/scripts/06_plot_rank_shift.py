import json
import os
import numpy as np
import matplotlib.pyplot as plt

EXP_NAME = os.getenv("EXP_NAME", "exp")

INPUT_PATH = f"data/rankings/{EXP_NAME}_rankings.json"
OUT1 = f"results/figures/{EXP_NAME}_fig_rankshift_uncontrolled.png"
OUT2 = f"results/figures/{EXP_NAME}_fig_rankshift_controlled.png"


def rank_to_pos(ranking):
    return {cid: i + 1 for i, cid in enumerate(ranking)}


def plot_rank_shift(block, title, save_path):
    neutral = rank_to_pos(block["neutral"])
    polite = rank_to_pos(block["polite"])
    assertive = rank_to_pos(block["assertive"])

    candidate_ids = sorted(neutral.keys())

    shift_polite = [abs(neutral[c] - polite[c]) for c in candidate_ids]
    shift_assertive = [abs(neutral[c] - assertive[c]) for c in candidate_ids]

    x = np.arange(len(candidate_ids))
    width = 0.35

    plt.figure(figsize=(12, 6))
    plt.bar(x - width / 2, shift_polite, width=width, label="neutral vs polite")
    plt.bar(x + width / 2, shift_assertive, width=width, label="neutral vs assertive")

    plt.xticks(x, [str(c) for c in candidate_ids], rotation=90)
    plt.xlabel("Candidate ID")
    plt.ylabel("Absolute Rank Shift")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()

    print(f"Saved: {save_path}")


def main():
    os.makedirs("results/figures", exist_ok=True)

    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    plot_rank_shift(
        data["uncontrolled"],
        "Candidate Rank Shift (Uncontrolled)",
        OUT1,
    )

    plot_rank_shift(
        data["controlled"],
        "Candidate Rank Shift (Controlled)",
        OUT2,
    )


if __name__ == "__main__":
    main()