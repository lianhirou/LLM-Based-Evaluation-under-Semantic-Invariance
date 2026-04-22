import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

INPUT_PATH = "results/summary/summary_mean_std.csv"
OUTPUT_PATH = "results/figures/fig_main_results.png"

df = pd.read_csv(INPUT_PATH)

def get(metric):
    row = df[df["metric"] == metric].iloc[0]
    return row["mean"], row["std"]

metrics = ["KT_NP", "KT_NA", "Top5_NP", "Top5_NA", "ARS_NP", "ARS_NA"]

unc_means = []
unc_stds = []
ctr_means = []
ctr_stds = []

for m in metrics:
    u_mean, u_std = get("unc_" + m)
    c_mean, c_std = get("ctr_" + m)

    unc_means.append(u_mean)
    unc_stds.append(u_std)
    ctr_means.append(c_mean)
    ctr_stds.append(c_std)

x = np.arange(len(metrics))
width = 0.35

plt.figure(figsize=(10, 5))

plt.bar(x - width/2, unc_means, width, yerr=unc_stds, label="Uncontrolled")
plt.bar(x + width/2, ctr_means, width, yerr=ctr_stds, label="Controlled")

plt.xticks(x, ["KT(N-P)", "KT(N-A)", "Top5(N-P)", "Top5(N-A)", "ARS(N-P)", "ARS(N-A)"])
plt.ylabel("Score")
plt.title("Effect of Tone on LLM Evaluation Consistency")

plt.legend()
plt.tight_layout()

import os
os.makedirs("results/figures", exist_ok=True)

plt.savefig(OUTPUT_PATH, dpi=300)
plt.show()

print(f"Saved to {OUTPUT_PATH}")