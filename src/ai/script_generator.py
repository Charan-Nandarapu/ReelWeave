"""Generate a structured short-form script from operator-reviewed facts."""
import argparse
import json
import os
import random
import time
from pathlib import Path

import requests
from src.video.storyboard import normalize_storyboard

ROOT = Path(__file__).resolve().parents[2]
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
REQUEST_TIMEOUT = int(os.getenv("OLLAMA_REQUEST_TIMEOUT", "600"))
MAX_ATTEMPTS = 3


def generate_script(topic, facts, duration=60, output_file=None):
    if not topic or not facts:
        raise ValueError("A topic and at least one reviewed fact are required.")
    facts_text = "\n".join(f"- {fact}" for fact in facts)
    prompt = f"""
Create an engaging, fact-based short-form video script.
Topic: {topic}
Maximum narration duration: {duration} seconds
Use ONLY these operator-reviewed facts:
{facts_text}

Write a natural spoken explanation. Preserve important qualifications and context.
Do not invent statistics, studies, names, dates, causes, outcomes, or claims.
Use a responsible hook. Do not add filler to reach a target duration.
Create 4 to 6 scenes with exact consecutive narration excerpts and specific visual
queries. Visuals may be literal, comparative, or metaphorical, but must support
the narrated meaning and must not mislead.

Return valid JSON with exactly these fields:
{{
 "title":"Short title",
 "hook":"Opening hook",
 "voiceover":"Complete narration",
 "on_screen_text":["Text 1","Text 2"],
 "caption":"Short caption",
 "hashtags":["#topic"],
 "fact_check_notes":["Claims an operator should verify"],
 "visual_storyboard":[{{"narration":"Exact consecutive excerpt","visual_query":"Specific visual description","visual_type":"video"}}]
}}
"""
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a careful short-form video writer. Use only supplied facts. Return valid JSON. Produce coherent narration-aligned scenes."},
            {"role": "user", "content": prompt},
        ],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.2, "num_ctx": 4096, "num_predict": 2048},
    }
    response = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = requests.post(OLLAMA_URL, json=payload, timeout=(30, REQUEST_TIMEOUT))
            if response.status_code in {429, 500, 502, 503, 504}:
                status = response.status_code
                response.close()
                if attempt == MAX_ATTEMPTS - 1:
                    raise RuntimeError(f"Ollama returned HTTP {status} after retries.")
                delay = min(45, 5 * 2 ** attempt) + random.uniform(0, 2)
                time.sleep(delay)
                continue
            response.raise_for_status()
            break
        except (requests.Timeout, requests.ConnectionError) as error:
            if attempt == MAX_ATTEMPTS - 1:
                raise RuntimeError(f"Ollama request failed after {MAX_ATTEMPTS} attempts: {error}") from error
            time.sleep(min(45, 5 * 2 ** attempt) + random.uniform(0, 2))

    try:
        payload_out = response.json()
        content = payload_out.get("message", {}).get("content", "")
        result = json.loads(content)
    finally:
        response.close()

    required = {"title", "hook", "voiceover", "on_screen_text", "caption", "hashtags", "fact_check_notes"}
    missing = required - result.keys()
    if missing:
        raise ValueError(f"Model output is missing fields: {sorted(missing)}")
    if isinstance(result["voiceover"], list):
        result["voiceover"] = " ".join(result["voiceover"])
    if not isinstance(result["voiceover"], str) or not result["voiceover"].strip():
        raise ValueError("Voiceover must be a non-empty string.")
    result["visual_storyboard"] = normalize_storyboard(result["voiceover"], result.get("visual_storyboard"))

    output_file = Path(output_file or ROOT / "data/output/generated_script.json")
    if not output_file.is_absolute():
        output_file = ROOT / output_file
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--fact", action="append", required=True)
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--output", default="data/output/generated_script.json")
    args = parser.parse_args()
    print(json.dumps(generate_script(args.topic, args.fact, args.duration, args.output), indent=2, ensure_ascii=False))
