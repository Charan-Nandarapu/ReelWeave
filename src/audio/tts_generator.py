import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

from src.audio.voice_selection import choose_voice

OUTPUT_DIR = Path("data/output")
SAMPLE_RATE = 24000


def generate_audio(script_file, content_id):
    script_file = Path(script_file)
    if not script_file.exists():
        raise FileNotFoundError(f"Script not found: {script_file}")

    with script_file.open(encoding="utf-8") as file:
        script = json.load(file)

    voiceover = script.get("voiceover", "")
    if isinstance(voiceover, list):
        voiceover = " ".join(voiceover)
    if not isinstance(voiceover, str) or not voiceover.strip():
        raise ValueError("Voiceover is empty or invalid")

    # Pick one voice per video so the narration remains consistent throughout.
    voice = choose_voice()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / f"{content_id}_voice.wav"

    pipeline = KPipeline(lang_code="a")
    chunks = []
    for _, _, audio in pipeline(voiceover.strip(), voice=voice, speed=1.0):
        if hasattr(audio, "detach"):
            audio = audio.detach().cpu().numpy()
        chunks.append(np.asarray(audio, dtype=np.float32).reshape(-1))

    if not chunks:
        raise RuntimeError("Kokoro did not return any audio.")

    audio = np.concatenate(chunks)
    sf.write(output_file, audio, SAMPLE_RATE)
    print(f"Kokoro audio generated successfully: {output_file}")
    print(f"Content ID: {content_id}")
    print(f"Selected voice: {voice}")
    print(f"Duration: {len(audio) / SAMPLE_RATE:.2f} seconds")
    return output_file


if __name__ == "__main__":
    audio_path = generate_audio("data/output/REEL001_script.json", "REEL001")
    print(f"Output: {audio_path}")
