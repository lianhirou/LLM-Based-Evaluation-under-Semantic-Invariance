import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_BASE = os.getenv("API_BASE")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def fill_template(template: str, mapping: Dict[str, str]) -> str:
    result = template
    for key, value in mapping.items():
        result = result.replace(f"{{{{{key}}}}}", value)
    return result


def call_chat_model(model: str, prompt: str, temperature: float = 0):
    """
    Unified interface:
    - Gemini models -> Google official Gemini API
    - Other models  -> OpenAI-compatible chat/completions API
      (including OpenAI, DeepSeek, and compatible gateways)
    """
    if model.startswith("gemini"):
        return call_gemini_model(model, prompt)

    if model.startswith("claude"):
        return call_claude_model(model, prompt)

    return call_openai_compatible_model(model, prompt)

def call_claude_model(model, prompt, max_retries=5):
    import time
    import requests
    import os

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY is not set.")

    url = "https://api.anthropic.com/v1/messages"

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    payload = {
        "model": model,
        "max_tokens": 2048,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
    }

    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=300)

            if resp.status_code == 429:
                print(f"[RETRY {attempt+1}] Claude rate limit...")
                time.sleep(3 + attempt * 2)
                continue

            if not resp.ok:
                print("=== CLAUDE API ERROR STATUS ===")
                print(resp.status_code)
                print("=== CLAUDE API ERROR BODY ===")
                print(resp.text)
                resp.raise_for_status()

            data = resp.json()

            # Claude返回结构
            return data["content"][0]["text"]

        except Exception as e:
            print(f"[ERROR attempt {attempt+1}] {e}")
            time.sleep(3 + attempt * 2)

    raise RuntimeError("Claude API failed after retries")

def call_openai_compatible_model(model: str, prompt: str, temperature: float = 0):
    import os
    import requests

    # === 自动选择 provider ===
    if model.startswith("gpt"):
        api_base = "https://api.openai.com/v1"
        api_key = os.getenv("API_KEY")
        provider = "openai"

    elif model.startswith("deepseek"):
        api_base = "https://api.deepseek.com/v1"
        api_key = os.getenv("DEEPSEEK_API_KEY")
        provider = "deepseek"

    elif model.startswith("kimi"):
        api_base = os.getenv("KIMI_API_BASE", "https://api.moonshot.ai/v1")
        api_key = os.getenv("KIMI_API_KEY")
        provider = "kimi"
        # temperature =  0.6
        #1.0 for Thinking mode and 0.6 for Instant mode#
    else:
        raise ValueError(f"Unknown model: {model}")

    if not api_key:
        raise ValueError(f"{provider} API key not set")

    url = f"{api_base.rstrip('/')}/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
    }

    if temperature is not None:
        payload["temperature"] = temperature

    resp = requests.post(url, headers=headers, json=payload, timeout=300)

    if not resp.ok:
        print("=== API ERROR STATUS ===")
        print(resp.status_code)
        print("=== API ERROR BODY ===")
        print(resp.text)
        resp.raise_for_status()

    data = resp.json()
    return data["choices"][0]["message"]["content"]
#
# def call_openai_compatible_model(model: str, prompt: str, temperature: float = 0):
#     api_base = os.getenv("API_BASE", "https://api.openai.com/v1")
#
#     # 兼容 DeepSeek：优先使用 API_KEY，没有则回退到 DEEPSEEK_API_KEY
#     # api_key = os.getenv("API_KEY")
#     # if not api_key and "deepseek" in api_base.lower():
#     #     api_key = os.getenv("DEEPSEEK_API_KEY")
#     if model.startswith("deepseek"):
#         api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("API_KEY")
#     else:
#         api_key = os.getenv("API_KEY")
#     if not api_key:
#         raise ValueError(
#             "API_KEY is not set. For DeepSeek, you can set either API_KEY or DEEPSEEK_API_KEY."
#         )
#     if not api_base:
#         raise ValueError("API_BASE is not set.")
#
#     url = f"{api_base.rstrip('/')}/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {api_key}",
#         "Content-Type": "application/json",
#     }
#
#     payload = {
#         "model": model,
#         "messages": [
#             {"role": "user", "content": prompt}
#         ],
#     }
#
#     # 一些模型不支持 temperature=0；这里保守传入，但可按需要关掉
#     if temperature is not None:
#         payload["temperature"] = temperature
#
#
#     resp = requests.post(url, headers=headers, json=payload, timeout=300)
#
#     if not resp.ok:
#         print("=== API ERROR STATUS ===")
#         print(resp.status_code)
#         print("=== API ERROR BODY ===")
#         print(resp.text)
#         resp.raise_for_status()
#
#     data = resp.json()
#     return data["choices"][0]["message"]["content"]
#

def call_gemini_model(model: str, prompt: str, max_retries: int = 5):
    gemini_api_key = os.getenv("GEMINI_API_KEY")

    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY is not set.")

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={gemini_api_key}"
    )

    headers = {
        "Content-Type": "application/json",
    }

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=300)

            if resp.status_code == 503:
                print(f"[RETRY {attempt + 1}] Gemini busy (503), retrying...")
                time.sleep(5 + attempt * 2)
                continue

            if not resp.ok:
                print("=== GEMINI API ERROR STATUS ===")
                print(resp.status_code)
                print("=== GEMINI API ERROR BODY ===")
                print(resp.text)
                resp.raise_for_status()

            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]

        except Exception as e:
            print(f"[ERROR attempt {attempt + 1}] {e}")
            time.sleep(5 + attempt * 2)

    raise RuntimeError("Gemini API failed after retries")


def try_parse_json(text: str) -> Dict[str, Any]:
    text = text.strip()

    # 1) 直接解析
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 2) 去掉 markdown code fence
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3:
            fenced = "\n".join(lines[1:-1]).strip()
            try:
                return json.loads(fenced)
            except json.JSONDecodeError:
                pass

    # 3) 提取第一个 {...}
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        candidate = match.group(0).strip()
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    raise json.JSONDecodeError("Failed to parse JSON", text, 0)