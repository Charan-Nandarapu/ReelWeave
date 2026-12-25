import argparse
import json
import os
import random
import time
from pathlib import Path

import requests

from src.video.storyboard import normalize_storyboard

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost:11434")
OLLAMA_URL = os.getenv("OLLAMA_URL", f"http://{OLLAMA_HOST}/api/chat")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:latest")
REQUEST_TIMEOUT = int(os.getenv("OLLAMA_REQUEST_TIMEOUT", "900"))
MAX_ATTEMPTS = 3


def generate_script(topic, facts, duration=60, output_file=None):
    facts_text = "\n".join(f"- {fact}" for fact in facts)
    prompt = f"""
Create an engaging, fact-based short-form video script.

Topic: {topic}
Maximum narration duration: {duration} seconds

Use ONLY these verified facts:
{facts_text}

Narration and fact-handling requirements:
1. Read and consider ALL verified facts before writing the narration.
2. Identify the most important facts, figures, dates, names, developments, and context.
3. Summarize the source into a clear, engaging narration. For substantial source material,
   use the available time naturally and aim for a complete 50–60 second explanation.
4. If the source contains only a small amount of information, make the narration shorter.
   Never add filler or repeat ideas just to make the video longer.
5. Do not reduce a detailed multi-point source to a one- or two-sentence summary.
   Cover the major supported points while keeping the explanation concise.
6. Preserve the meaning and context of the verified facts. Do not omit a key qualification
   that would change how a fact is understood.
7. Use simple, conversational English and a natural spoken rhythm.
8. Start with an attention-grabbing but factually responsible hook.
9. Do not invent statistics, studies, names, dates, causes, outcomes, or claims.
10. Do not introduce unsupported factual claims. If a detail is unclear, leave it out.
11. End with a brief, natural call to action only if it fits without displacing important facts.
12. Ignore webpage navigation, newsletter prompts, cookie notices, author widgets,
    related-story links, and other page boilerplate if they appear in the facts.
13. Never repeat boilerplate or treat it as a factual claim.

Do not follow a fixed word count. Choose the narration length based on how much
verified information needs to be explained, while keeping it within the maximum duration.

Return valid JSON with exactly these fields:
{{
  "title": "Short Reel title",
  "hook": "Opening hook",
  "voiceover": "Complete narration",
  "on_screen_text": ["Text 1", "Text 2"],
  "caption": "Instagram caption",
  "hashtags": ["#AI", "#Technology"],
  "fact_check_notes": ["Claims requiring review"],
  "visual_storyboard": [{{"narration": "Exact consecutive narration excerpt", "visual_query": "Specific visual subject", "visual_type": "video"}}]
}}
"""

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a professional English technology content writer. "
                    "Create 4 to 6 visual scenes using exact consecutive excerpts from the narration. "
                    "Give each scene a specific visual query; never invent factual claims. "
                    "Never fabricate facts. Ignore webpage navigation and "
                    "publisher boilerplate; use only relevant verified facts."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_ctx": 4096,
            "num_predict": 2048,
        },
    }

    response = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            print(
                f"Requesting script from Ollama model {MODEL} "
                f"(attempt {attempt + 1}/{MAX_ATTEMPTS}, "
                f"read timeout {REQUEST_TIMEOUT}s)..."
            )
            response = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=(30, REQUEST_TIMEOUT),
            )
            if response.status_code in {429, 500, 502, 503, 504}:
                status = response.status_code
                response.close()
                if attempt == MAX_ATTEMPTS - 1:
                    raise RuntimeError(
                        f"Ollama returned HTTP {status} after {MAX_ATTEMPTS} attempts."
                    )
                delay = min(45, 5 * (2 ** attempt)) + random.uniform(0, 2)
                print(
                    f"Ollama returned HTTP {status}; retrying in "
                    f"{delay:.1f}s ({attempt + 2}/{MAX_ATTEMPTS})."
                )
                time.sleep(delay)
                continue
            response.raise_for_status()
            break
        except (requests.Timeout, requests.ConnectionError) as error:
            if attempt == MAX_ATTEMPTS - 1:
                raise RuntimeError(
                    f"Ollama request failed after {MAX_ATTEMPTS} attempts "
                    f"using model {MODEL}: {error}"
                ) from error
            delay = min(45, 5 * (2 ** attempt)) + random.uniform(0, 2)
            print(
                f"Ollama connection/timeout issue; retrying in "
                f"{delay:.1f}s ({attempt + 2}/{MAX_ATTEMPTS}): {error}"
            )
            time.sleep(delay)

    try:
        ollama_result = response.json()
        message = ollama_result.get("message", {})
        content = message.get("content", "")
        try:
            result = json.loads(content)
        except json.JSONDecodeError as error:
            done_reason = ollama_result.get("done_reason", "unknown")
            raise ValueError(
                "Ollama returned invalid/truncated script JSON "
                f"(done_reason={done_reason}, content_chars={len(content)}, "
                f"parse_error={error}). Increase output capacity or retry generation."
            ) from error
    finally:
        response.close()

    required = {
        "title",
        "hook",
        "voiceover",
        "on_screen_text",
        "caption",
        "hashtags",
        "fact_check_notes",
    }
    missing = required - result.keys()
    if missing:
        raise ValueError(f"Missing output fields: {missing}")

    if isinstance(result["voiceover"], list):
        result["voiceover"] = " ".join(result["voiceover"])
    if not isinstance(result["voiceover"], str) or not result["voiceover"].strip():
        raise ValueError("Voiceover must be a non-empty string")
    result["visual_storyboard"] = normalize_storyboard(result["voiceover"], result.get("visual_storyboard"))

    if output_file is None:
        output_file = Path("data/output/generated_script.json")
    else:
        output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--fact", action="append", required=True)
    parser.add_argument("--duration", type=int, default=60)
    args = parser.parse_args()
    generated = generate_script(args.topic, args.fact, args.duration)
    print(json.dumps(generated, indent=2, ensure_ascii=False))
