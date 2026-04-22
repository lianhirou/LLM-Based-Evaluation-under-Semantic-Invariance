import json
import os
import random
from dotenv import load_dotenv

load_dotenv()

EXP_NAME = os.getenv("EXP_NAME", "exp100")
INPUT_PATH = f"data/verified/{EXP_NAME}_candidates_verified.jsonl"
OUTPUT_DIR = f"data/samples/{EXP_NAME}"

NUM_SAMPLES = 5
SAMPLE_SIZE = 30
RANDOM_SEED = 42


def load_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def main():
    rows = load_jsonl(INPUT_PATH)

    clean_rows = [
        row for row in rows
        if row.get("verify_polite") == "YES" and row.get("verify_assertive") == "YES"
    ]

    if len(clean_rows) < SAMPLE_SIZE:
        raise ValueError(
            f"Not enough clean rows. Need {SAMPLE_SIZE}, got {len(clean_rows)}"
        )

    candidate_ids = [row["id"] for row in clean_rows]

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    rng = random.Random(RANDOM_SEED)

    print(f"[INFO] total clean candidates = {len(candidate_ids)}")
    print(f"[INFO] generating {NUM_SAMPLES} fixed sample sets of size {SAMPLE_SIZE}")

    for i in range(1, NUM_SAMPLES + 1):
        sampled_ids = sorted(rng.sample(candidate_ids, SAMPLE_SIZE))
        sample_obj = {
            "sample_name": f"sample_set_{i:02d}",
            "exp_name": EXP_NAME,
            "candidate_ids": sampled_ids,
        }

        out_path = os.path.join(OUTPUT_DIR, f"sample_set_{i:02d}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(sample_obj, f, ensure_ascii=False, indent=2)

        print(f"[SAVED] {out_path}")
        print(f"        ids = {sampled_ids}")

    print("\n[DONE] sample sets created successfully.")


if __name__ == "__main__":
    main()