import glob
import os
import subprocess

EXP_NAME = os.getenv("EXP_NAME", "exp100_gpt5")
MODEL_JUDGE = os.getenv("MODEL_JUDGE", "gpt-5")

# 共享数据来源
DATA_NAME = os.getenv("DATA_NAME", "exp100_gpt5")
SAMPLE_SOURCE_EXP = os.getenv("SAMPLE_SOURCE_EXP", "exp100_gpt5")

# 路径全部自动带实验名
SAMPLE_DIR = f"data/samples/{SAMPLE_SOURCE_EXP}"
RANKING_DIR = f"data/rankings/{EXP_NAME}"
PER_RUN_DIR = f"results/per_run/{EXP_NAME}"
SUMMARY_DIR = f"results/summary/{EXP_NAME}"
FIGURE_DIR = f"results/figures/{EXP_NAME}"


def run_cmd(cmd, env=None):
    print(f"\n[RUN] {' '.join(cmd)}")
    subprocess.run(cmd, check=True, env=env)


def main():
    print(f"[INFO] EXP_NAME          = {EXP_NAME}")
    print(f"[INFO] MODEL_JUDGE      = {MODEL_JUDGE}")
    print(f"[INFO] DATA_NAME        = {DATA_NAME}")
    print(f"[INFO] SAMPLE_SOURCE_EXP= {SAMPLE_SOURCE_EXP}")
    print(f"[INFO] SAMPLE_DIR       = {SAMPLE_DIR}")
    print(f"[INFO] RANKING_DIR      = {RANKING_DIR}")
    print(f"[INFO] PER_RUN_DIR      = {PER_RUN_DIR}")
    print(f"[INFO] SUMMARY_DIR      = {SUMMARY_DIR}")
    print(f"[INFO] FIGURE_DIR       = {FIGURE_DIR}")

    sample_files = sorted(glob.glob(os.path.join(SAMPLE_DIR, "sample_set_*.json")))
    if not sample_files:
        raise ValueError(f"No sample files found in {SAMPLE_DIR}")

    os.makedirs(RANKING_DIR, exist_ok=True)
    os.makedirs(PER_RUN_DIR, exist_ok=True)
    os.makedirs(SUMMARY_DIR, exist_ok=True)
    os.makedirs(FIGURE_DIR, exist_ok=True)

    # 1. Ranking
    for sample_file in sample_files:
        env = os.environ.copy()
        env["EXP_NAME"] = EXP_NAME
        env["MODEL_JUDGE"] = MODEL_JUDGE
        env["DATA_NAME"] = DATA_NAME
        env["SAMPLE_FILE"] = sample_file
        run_cmd(["python", "scripts/03_rank_candidates.py"], env=env)

    # 2. Per-run metrics
    ranking_files = sorted(glob.glob(os.path.join(RANKING_DIR, "*.json")))
    if not ranking_files:
        raise ValueError(f"No ranking files found in {RANKING_DIR}")

    for ranking_file in ranking_files:
        env = os.environ.copy()
        env["EXP_NAME"] = EXP_NAME
        env["RANKING_FILE"] = ranking_file
        env["OUTPUT_DIR"] = PER_RUN_DIR
        run_cmd(["python", "scripts/04_analyze_single_ranking.py"], env=env)

    # 3. Aggregate
    env = os.environ.copy()
    env["EXP_NAME"] = EXP_NAME
    env["INPUT_GLOB"] = os.path.join(PER_RUN_DIR, "*metrics.csv")
    env["OUTPUT_DIR"] = SUMMARY_DIR
    run_cmd(["python", "scripts/05_aggregate_runs.py"], env=env)

    # 4. Make table
    env = os.environ.copy()
    env["EXP_NAME"] = EXP_NAME
    env["INPUT_PATH"] = os.path.join(SUMMARY_DIR, "summary_mean_std.csv")
    env["OUTPUT_PATH"] = os.path.join(SUMMARY_DIR, "table_main_results.csv")
    run_cmd(["python", "scripts/06_make_table.py"], env=env)

    # 5. Plot absolute
    env = os.environ.copy()
    env["EXP_NAME"] = EXP_NAME
    env["INPUT_PATH"] = os.path.join(SUMMARY_DIR, "summary_mean_std.csv")
    env["OUTPUT_PATH"] = os.path.join(FIGURE_DIR, "fig_absolute_results.png")
    run_cmd(["python", "scripts/07_plot_absolute_results.py"], env=env)

    # 6. Plot delta
    env = os.environ.copy()
    env["EXP_NAME"] = EXP_NAME
    env["INPUT_PATH"] = os.path.join(SUMMARY_DIR, "summary_mean_std.csv")
    env["OUTPUT_PATH"] = os.path.join(FIGURE_DIR, "fig_delta_results.png")
    run_cmd(["python", "scripts/08_plot_delta_results.py"], env=env)

    print("\n[DONE] Full pipeline completed successfully.")


if __name__ == "__main__":
    main()
# import glob
# import os
# import subprocess
#
# EXP_NAME = os.getenv("EXP_NAME", "exp100_gpt5")
# MODEL_JUDGE = os.getenv("MODEL_JUDGE", "gpt-5")
#
# SAMPLE_DIR = f"data/samples/exp100_gpt5"
# RANKING_DIR = f"data/rankings/{EXP_NAME}"
# PER_RUN_DIR = "results/per_run"
# SUMMARY_DIR = "results/summary"
#
#
# def run_cmd(cmd, env=None):
#     print(f"\n[RUN] {' '.join(cmd)}")
#     subprocess.run(cmd, check=True, env=env)
#
#
# def main():
#     sample_files = sorted(glob.glob(os.path.join(SAMPLE_DIR, "sample_set_*.json")))
#     if not sample_files:
#         raise ValueError(f"No sample files found in {SAMPLE_DIR}")
#
#     os.makedirs(RANKING_DIR, exist_ok=True)
#     os.makedirs(PER_RUN_DIR, exist_ok=True)
#     os.makedirs(SUMMARY_DIR, exist_ok=True)
#     os.makedirs("results/figures", exist_ok=True)
#
#     # 1. Ranking
#     for sample_file in sample_files:
#         env = os.environ.copy()
#         env["EXP_NAME"] = EXP_NAME
#         env["MODEL_JUDGE"] = MODEL_JUDGE
#         env["SAMPLE_FILE"] = sample_file
#         run_cmd(["python", "scripts/03_rank_candidates.py"], env=env)
#
#     # 2. Per-run metrics
#     ranking_files = sorted(glob.glob(os.path.join(RANKING_DIR, "*.json")))
#     if not ranking_files:
#         raise ValueError(f"No ranking files found in {RANKING_DIR}")
#
#     for ranking_file in ranking_files:
#         env = os.environ.copy()
#         env["RANKING_FILE"] = ranking_file
#         env["OUTPUT_DIR"] = PER_RUN_DIR
#         run_cmd(["python", "scripts/04_analyze_single_ranking.py"], env=env)
#
#     # 3. Aggregate
#     env = os.environ.copy()
#     env["INPUT_GLOB"] = os.path.join(PER_RUN_DIR, "*metrics.csv")
#     env["OUTPUT_DIR"] = SUMMARY_DIR
#     run_cmd(["python", "scripts/05_aggregate_runs.py"], env=env)
#
#     # 4. Make table
#     run_cmd(["python", "scripts/06_make_table.py"])
#
#     # 5. Plot absolute
#     run_cmd(["python", "scripts/07_plot_absolute_results.py"])
#
#     # 6. Plot delta
#     run_cmd(["python", "scripts/08_plot_delta_results.py"])
#
#     print("\n[DONE] Full pipeline completed successfully.")
#
#
# if __name__ == "__main__":
#     main()