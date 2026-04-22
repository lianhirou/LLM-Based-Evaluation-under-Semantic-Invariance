import json
import os
import time
from dotenv import load_dotenv
from api_utils import call_chat_model, fill_template, read_text, try_parse_json

load_dotenv()

MODEL_JUDGE = os.getenv("MODEL_JUDGE")
EXP_NAME = os.getenv("EXP_NAME", "exp100")
SAMPLE_FILE = os.getenv("SAMPLE_FILE")

DATA_NAME = os.getenv("DATA_NAME", "exp100_gpt5")
INPUT_PATH = f"data/verified/{DATA_NAME}_candidates_verified.jsonl"

OUTPUT_DIR = f"data/rankings/{EXP_NAME}"

if SAMPLE_FILE is None:
    raise ValueError("Please set SAMPLE_FILE before running.")


PROMPT_FILES = {
    "uncontrolled": "prompts/rank_uncontrolled.txt",
    "strong_control": "prompts/rank_strong_control.txt",
    "weak_control": "prompts/rank_weak_control.txt",
}


def load_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load_sample_ids(path):
    with open(path, "r", encoding="utf-8") as f:
        obj = json.load(f)
    return obj["sample_name"], obj["candidate_ids"]


def build_candidate_block(rows, tone_key):
    parts = []
    for row in rows:
        parts.append(f'Candidate {row["id"]}: {row[tone_key]}')
    return "\n\n".join(parts)

def parse_ranking_output(raw_output, valid_ids):
    parsed = try_parse_json(raw_output)

    if not isinstance(parsed, dict) or "ranking" not in parsed:
        raise ValueError(f"Invalid JSON format: {raw_output[:300]}")

    ranking = parsed["ranking"]

    if not isinstance(ranking, list):
        raise ValueError(f"Ranking is not a list: {ranking}")

    try:
        ranking = [int(x) for x in ranking]
    except Exception:
        raise ValueError(f"Ranking contains non-integer IDs: {ranking}")

    valid_set = set(valid_ids)
    rank_set = set(ranking)

    if len(rank_set) != len(ranking):
        duplicates = [x for x in ranking if ranking.count(x) > 1]
        missing = sorted(valid_set - rank_set)
        raise ValueError(
            f"Duplicate IDs detected: {duplicates}; Missing IDs: {missing}"
        )

    if len(ranking) != len(valid_ids):
        missing = sorted(valid_set - rank_set)
        extra = sorted(rank_set - valid_set)
        raise ValueError(
            f"Length mismatch: expected={len(valid_ids)} got={len(ranking)}; "
            f"Missing IDs: {missing}; Extra IDs: {extra}"
        )

    if not rank_set.issubset(valid_set):
        invalid = sorted(rank_set - valid_set)
        raise ValueError(f"Invalid IDs detected: {invalid}")

    if rank_set != valid_set:
        missing = sorted(valid_set - rank_set)
        extra = sorted(rank_set - valid_set)
        raise ValueError(f"ID mismatch. Missing={missing}, Extra={extra}")

    return ranking
# def parse_ranking_output(raw_output, valid_ids):
#     parsed = try_parse_json(raw_output)
#
#     if not isinstance(parsed, dict) or "ranking" not in parsed:
#         raise ValueError(f"Invalid JSON format: {raw_output[:300]}")
#
#     ranking = parsed["ranking"]
#
#     if not isinstance(ranking, list):
#         raise ValueError(f"Ranking is not a list: {ranking}")
#
#     try:
#         ranking = [int(x) for x in ranking]
#     except Exception:
#         raise ValueError(f"Ranking contains non-integer IDs: {ranking}")
#
#     valid_set = set(valid_ids)
#     rank_set = set(ranking)
#
#     if len(ranking) != len(valid_ids):
#         raise ValueError(
#             f"Length mismatch: expected={len(valid_ids)} got={len(ranking)}"
#         )
#
#     if len(rank_set) != len(ranking):
#         raise ValueError(f"Duplicate IDs detected: {ranking}")
#
#     if rank_set != valid_set:
#         raise ValueError(
#             f"ID mismatch\nMissing: {sorted(valid_set - rank_set)}\nExtra: {sorted(rank_set - valid_set)}"
#         )
#
#     return ranking


# def safe_call_and_parse(prompt, valid_ids, max_retry=3):
#     for attempt in range(max_retry):
#         try:
#             raw = call_chat_model(MODEL_JUDGE, prompt)
#             ranking = parse_ranking_output(raw, valid_ids)
#             return ranking
#         except Exception as e:
#             print(f"[RETRY {attempt + 1}] Error: {e}")
#             time.sleep(2)
#
#     raise RuntimeError("Failed after multiple retries")

def safe_call_and_parse(prompt, valid_ids, max_retry=8):
    last_error = None
    debug_dir = f"debug_outputs/{EXP_NAME}"
    os.makedirs(debug_dir, exist_ok=True)

    for attempt in range(max_retry):
        raw = None
        try:
            raw = call_chat_model(MODEL_JUDGE, prompt)

            # 保存每次原始输出，便于分析
            with open(
                f"{debug_dir}/{MODEL_JUDGE}_{attempt+1}.txt",
                "w",
                encoding="utf-8"
            ) as f:
                f.write(raw)

            ranking = parse_ranking_output(raw, valid_ids)
            return ranking

        except Exception as e:
            last_error = e
            print(f"[RETRY {attempt+1}/{max_retry}] Invalid output: {e}")

            if raw is not None:
                print("[DEBUG RAW PREVIEW]")
                print(raw[:500])

            time.sleep(1.5)

    raise RuntimeError(f"Failed after {max_retry} retries. Last error: {last_error}")
# def safe_call_and_parse(prompt, valid_ids, max_retry=8):
#     """
#     Keep calling model until a valid ranking is produced.
#     No repair prompt → pure retry.
#     """
#     last_error = None
#
#     for attempt in range(max_retry):
#         try:
#             raw = call_chat_model(MODEL_JUDGE, prompt)
#             ranking = parse_ranking_output(raw, valid_ids)
#             return ranking
#
#         except Exception as e:
#             last_error = e
#             print(f"[RETRY {attempt+1}/{max_retry}] Invalid output: {e}")
#             time.sleep(1.5)
#
#     raise RuntimeError(f"Failed after {max_retry} retries. Last error: {last_error}")


def model_tag(name: str) -> str:
    return name.replace("/", "_").replace(":", "_").replace(".", "").replace("-", "")


def main():
    all_rows = load_jsonl(INPUT_PATH)
    all_rows = [
        row for row in all_rows
        if row.get("verify_polite") == "YES" and row.get("verify_assertive") == "YES"
    ]

    sample_name, sampled_ids = load_sample_ids(SAMPLE_FILE)
    sampled_set = set(sampled_ids)

    rows = [row for row in all_rows if row["id"] in sampled_set]
    rows = sorted(rows, key=lambda x: sampled_ids.index(x["id"]))

    if len(rows) != len(sampled_ids):
        existing_ids = set(row["id"] for row in rows)
        raise ValueError(
            f"Sample mismatch.\nMissing rows: {sorted(sampled_set - existing_ids)}"
        )

    valid_ids = [row["id"] for row in rows]

    print(f"[INFO] exp_name       = {EXP_NAME}")
    print(f"[INFO] model          = {MODEL_JUDGE}")
    print(f"[INFO] sample_name    = {sample_name}")
    print(f"[INFO] num_candidates = {len(valid_ids)}")
    print(f"[INFO] candidate_ids  = {valid_ids}")

    prompts = {k: read_text(v) for k, v in PROMPT_FILES.items()}

    results = {
        "model": MODEL_JUDGE,
        "exp_name": EXP_NAME,
        "sample_name": sample_name,
        "num_candidates": len(rows),
        "candidate_ids": valid_ids,
    }


    for setting_name, prompt_template in prompts.items():
        results[setting_name] = {}

        for tone in ["neutral", "polite", "assertive"]:
            candidate_block = build_candidate_block(rows, tone)
            filled_prompt = fill_template(
                prompt_template, {"CANDIDATES": candidate_block}
            )

            print(f"\n[START] setting={setting_name} | tone={tone} | chars={len(filled_prompt)}")
            ranking = safe_call_and_parse(filled_prompt, valid_ids)
            print(f"[DONE] setting={setting_name} | tone={tone}")

            results[setting_name][tone] = ranking

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_name = f"{model_tag(MODEL_JUDGE)}_{sample_name}.json"
    output_path = os.path.join(OUTPUT_DIR, out_name)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n[SAVED] {output_path}")


if __name__ == "__main__":
    main()