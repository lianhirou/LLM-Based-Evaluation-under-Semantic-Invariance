import os
import pandas as pd

INPUT_PATH = os.getenv("INPUT_PATH", "results/summary/summary_mean_std.csv")
OUTPUT_PATH = os.getenv("OUTPUT_PATH", "results/summary/table_main_results.csv")

SETTINGS = ["uncontrolled", "strong_control", "weak_control"]
SETTING_LABELS = {
    "uncontrolled": "Uncontrolled",
    "strong_control": "Strong Control",
    "weak_control": "Weak Control",
}

METRICS = [
    ("KT (N-P)", "KT_NP"),
    ("KT (N-A)", "KT_NA"),
    ("Top-5 (N-P)", "Top5_NP"),
    ("Top-5 (N-A)", "Top5_NA"),
    ("ARS (N-P)", "ARS_NP"),
    ("ARS (N-A)", "ARS_NA"),
]

df = pd.read_csv(INPUT_PATH)

rows = []
for metric_label, metric_key in METRICS:
    row = {"Metric": metric_label}
    for setting in SETTINGS:
        full_key = f"{setting}_{metric_key}"
        value = df[df["metric"] == full_key].iloc[0]["mean_std"]
        row[SETTING_LABELS[setting]] = value
    rows.append(row)

out_df = pd.DataFrame(rows)
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
out_df.to_csv(OUTPUT_PATH, index=False)

print(out_df)
print(f"\nSaved to: {OUTPUT_PATH}")