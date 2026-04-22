# import pandas as pd
# from pathlib import Path
#
# EXPS = [
#     ("exp100_gpt5", "GPT-5"),
#     ("exp100_gemini_pro", "Gemini"),
#     ("exp100_claude", "Claude"),
#     ("exp100_kimi", "Kimi"),
# ]
#
# SETTINGS = ["uncontrolled", "strong_control", "weak_control"]
#
# SUMMARY_ROOT = Path("results/summary")
#
# rows = []
#
# for exp, name in EXPS:
#     df = pd.read_csv(SUMMARY_ROOT / exp / "summary_mean_std.csv")
#
#     for setting in SETTINGS:
#         kt = df[df["metric"] == f"{setting}_KT_NA"].iloc[0]
#         top5 = df[df["metric"] == f"{setting}_Top5_NA"].iloc[0]
#         ars = df[df["metric"] == f"{setting}_ARS_NA"].iloc[0]
#
#         rows.append({
#             "Model": name,
#             "Setting": setting.replace("_", " ").title(),
#             "KT": f"{kt['mean']:.3f}",
#             "Top5": f"{top5['mean']:.3f}",
#             "ARS": f"{ars['mean']:.3f}"
#         })
#
# out_df = pd.DataFrame(rows)
#
# out_path = Path("results/summary/table_na_results.csv")
# out_df.to_csv(out_path, index=False)
#
#
# latex = out_df.to_latex(index=False, float_format="%.3f")
# with open("results/summary/table_na_results.tex", "w") as f:
#     f.write(latex)
#
#
# print("Saved to:", out_path)
# print(out_df)

import pandas as pd
from pathlib import Path

EXPS = [
    ("exp100_gpt5", "GPT-5"),
    ("exp100_gemini_pro", "Gemini"),
    ("exp100_claude", "Claude"),
    ("exp100_kimi", "Kimi"),
]

SETTINGS = [
    ("uncontrolled", "Uncontrolled"),
    ("strong_control", "Strong Control"),
    ("weak_control", "Weak Control"),
]

SUMMARY_ROOT = Path("results/summary")
OUT_DIR = SUMMARY_ROOT
OUT_DIR.mkdir(parents=True, exist_ok=True)


def build_table(suffix: str) -> pd.DataFrame:
    rows = []

    for exp, model_name in EXPS:
        df = pd.read_csv(SUMMARY_ROOT / exp / "summary_mean_std.csv")

        for setting_key, setting_label in SETTINGS:
            kt = df[df["metric"] == f"{setting_key}_KT_{suffix}"].iloc[0]
            top5 = df[df["metric"] == f"{setting_key}_Top5_{suffix}"].iloc[0]
            ars = df[df["metric"] == f"{setting_key}_ARS_{suffix}"].iloc[0]

            rows.append({
                "Model": model_name,
                "Setting": setting_label,
                "KT": float(kt["mean"]),
                "Top5": float(top5["mean"]),
                "ARS": float(ars["mean"]),
            })

    return pd.DataFrame(rows)


def save_outputs(df: pd.DataFrame, prefix: str):
    csv_path = OUT_DIR / f"{prefix}.csv"
    tex_path = OUT_DIR / f"{prefix}.tex"

    df_rounded = df.copy()
    for col in ["KT", "Top5", "ARS"]:
        df_rounded[col] = df_rounded[col].map(lambda x: f"{x:.3f}")

    df_rounded.to_csv(csv_path, index=False)

    latex = df_rounded.to_latex(index=False, escape=False)
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(latex)

    print(f"Saved CSV: {csv_path}")
    print(f"Saved TeX: {tex_path}")
    print(df_rounded)
    print("-" * 60)


def main():
    df_np = build_table("NP")
    save_outputs(df_np, "table_np_results")

    df_na = build_table("NA")
    save_outputs(df_na, "table_na_results")


if __name__ == "__main__":
    main()