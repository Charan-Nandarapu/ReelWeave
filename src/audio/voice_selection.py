"""Simple, replaceable Kokoro voice selection."""
import os
import random

DEFAULT_VOICES = ("af_bella", "af_heart", "am_michael")


def choose_voice(rng=None):
    voices = tuple(value.strip() for value in os.getenv("KOKORO_VOICES", ",".join(DEFAULT_VOICES)).split(",") if value.strip())
    if not voices:
        raise ValueError("KOKORO_VOICES must contain at least one voice.")
    chooser = rng if rng is not None else random
    return chooser.choice(voices)
