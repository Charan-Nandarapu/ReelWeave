"""Replaceable Kokoro voice selection."""
import os, random
DEFAULT_VOICES=("af_bella","af_heart","am_michael")
def choose_voice(rng=None):
    voices=tuple(v.strip() for v in os.getenv("KOKORO_VOICES",",".join(DEFAULT_VOICES)).split(",") if v.strip())
    if not voices: raise ValueError("KOKORO_VOICES must contain at least one voice.")
    return (rng if rng is not None else random).choice(voices)
