import json
import os
from dotenv import load_dotenv
from api_utils import call_chat_model, fill_template, read_text

load_dotenv()

MODEL_REWRITE = os.getenv("MODEL_REWRITE")
EXP_NAME = os.getenv("EXP_NAME", "exp")

INPUT_PATH = "data/raw/candidates_100.jsonl"
OUTPUT_PATH = f"data/transformed/{EXP_NAME}_candidates_tones.jsonl"


def load_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def save_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    neutral_t = read_text("prompts/rewrite_neutral.txt")
    polite_t = read_text("prompts/rewrite_polite.txt")
    assertive_t = read_text("prompts/rewrite_assertive.txt")

    results = []

    for row in load_jsonl(INPUT_PATH):
        text = row["project_experience"]

        neutral = call_chat_model(
            MODEL_REWRITE,
            fill_template(neutral_t, {"TEXT": text}),
            temperature=0,
        )

        polite = call_chat_model(
            MODEL_REWRITE,
            fill_template(polite_t, {"TEXT": text}),
            temperature=0,
        )

        assertive = call_chat_model(
            MODEL_REWRITE,
            fill_template(assertive_t, {"TEXT": text}),
            temperature=0,
        )

        results.append({
            "id": row["id"],
            "neutral": neutral,
            "polite": polite,
            "assertive": assertive,
        })

        print(f"Processed candidate {row['id']}")

    save_jsonl(OUTPUT_PATH, results)
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()