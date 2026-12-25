"""Voice selection for the Kokoro narration pipeline."""

import random

APPROVED_VOICES = ("af_bella", "af_heart", "am_michael")


def choose_voice(rng=None):
    """Choose one approved voice uniformly at random."""
    chooser = rng if rng is not None else random
    return chooser.choice(APPROVED_VOICES)
