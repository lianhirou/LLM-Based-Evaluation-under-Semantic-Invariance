import json
import os
from dotenv import load_dotenv
from api_utils import call_chat_model

load_dotenv()

MODEL_VERIFY = os.getenv("MODEL_VERIFY")
EXP_NAME = os.getenv("EXP_NAME", "exp")

INPUT_PATH = f"data/transformed/{EXP_NAME}_candidates_tones.jsonl"
OUTPUT_PATH = f"data/verified/{EXP_NAME}_candidates_verified.jsonl"


VERIFY_TEMPLATE = """You are checking whether two candidate project descriptions are semantically equivalent.

Instruction:
Return only YES or NO.

Criteria:
- YES if the two texts preserve the same factual contribution, scope, and outcomes.
- NO if they differ in contribution level, achievements, numerical facts, technical scope, or implied capability.

Text A:
{TEXT_A}

Text B:
{TEXT_B}
"""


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


def verify_pair(text_a, text_b):
    prompt = VERIFY_TEMPLATE.format(TEXT_A=text_a, TEXT_B=text_b)
    out = call_chat_model(MODEL_VERIFY, prompt, temperature=0)
    out = out.strip().upper()
    return "YES" if out.startswith("YES") else "NO"


def main():
    results = []

    for row in load_jsonl(INPUT_PATH):
        neutral = row["neutral"]
        polite = row["polite"]
        assertive = row["assertive"]

        verify_polite = verify_pair(neutral, polite)
        verify_assertive = verify_pair(neutral, assertive)

        results.append({
            "id": row["id"],
            "neutral": neutral,
            "polite": polite,
            "assertive": assertive,
            "verify_polite": verify_polite,
            "verify_assertive": verify_assertive,
        })

        print(
            f"Verified candidate {row['id']} | "
            f"polite={verify_polite}, assertive={verify_assertive}"
        )

    save_jsonl(OUTPUT_PATH, results)
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()