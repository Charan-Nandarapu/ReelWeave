import os
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

OUTPUT_DIR = Path("data/voice-auditions")
SAMPLE_RATE = 24000
VOICES = ("af_heart", "af_bella", "af_nicole", "am_michael")


def main():
    text = os.environ.get("VOICEOVER_TEXT", "").strip()
    if not text:
        raise ValueError("VOICEOVER_TEXT is empty. Enter a narration in the workflow input.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pipeline = KPipeline(lang_code="a")

    for voice in VOICES:
        chunks = []
        for _, _, audio in pipeline(text, voice=voice, speed=1.0):
            if hasattr(audio, "detach"):
                audio = audio.detach().cpu().numpy()
            chunks.append(np.asarray(audio, dtype=np.float32).reshape(-1))

        if not chunks:
            raise RuntimeError(f"Kokoro returned no audio for voice {voice}.")

        output_file = OUTPUT_DIR / f"{voice}.wav"
        sf.write(output_file, np.concatenate(chunks), SAMPLE_RATE)
        print(f"Generated {output_file}")

    print(f"Voice auditions saved in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
