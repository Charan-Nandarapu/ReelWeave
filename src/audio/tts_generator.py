"""Generate narration WAV files using Kokoro."""
import json
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

from src.audio.voice_selection import choose_voice

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data/output"
SAMPLE_RATE = int(os.getenv("AUDIO_SAMPLE_RATE", "24000"))


def generate_audio(script_file, content_id):
    script_file = Path(script_file)
    if not script_file.is_absolute():
        script_file = ROOT / script_file
    if not script_file.exists():
        raise FileNotFoundError(f"Script not found: {script_file}")
    script = json.loads(script_file.read_text(encoding="utf-8"))
    voiceover = script.get("voiceover", "")
    if isinstance(voiceover, list):
        voiceover = " ".join(voiceover)
    if not isinstance(voiceover, str) or not voiceover.strip():
        raise ValueError("Voiceover is empty or invalid")

    voice = choose_voice()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / f"{content_id}_voice.wav"
    pipeline = KPipeline(lang_code=os.getenv("KOKORO_LANGUAGE_CODE", "a"))
    chunks = []
    for _, _, audio in pipeline(voiceover.strip(), voice=voice, speed=1.0):
        if hasattr(audio, "detach"):
            audio = audio.detach().cpu().numpy()
        chunks.append(np.asarray(audio, dtype=np.float32).reshape(-1))
    if not chunks:
        raise RuntimeError("Kokoro did not return any audio.")
    audio = np.concatenate(chunks)
    sf.write(output_file, audio, SAMPLE_RATE)
    print(f"Audio: {output_file} | voice={voice} | duration={len(audio)/SAMPLE_RATE:.2f}s")
    return output_file
