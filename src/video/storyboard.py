"""Narration-aligned storyboard normalization and timing helpers."""
import re


def _sentences(text):
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def normalize_storyboard(voiceover, storyboard=None, max_scenes=6):
    """Keep exact, ordered narration excerpts; otherwise make fallback scenes."""
    voiceover = " ".join(str(voiceover or "").split())
    if not voiceover:
        return []
    scenes, cursor = [], 0
    if isinstance(storyboard, list):
        for item in storyboard[:max_scenes]:
            if not isinstance(item, dict):
                continue
            narration = " ".join(str(item.get("narration", "")).split())
            query = " ".join(str(item.get("visual_query", "")).split())
            if not narration or not query:
                continue
            position = voiceover.lower().find(narration.lower(), cursor)
            if position < 0:
                continue
            scenes.append({
                "narration": narration,
                "visual_query": query[:100],
                "visual_type": "video" if str(item.get("visual_type", "video")).lower() == "video" else "image",
            })
            cursor = position + len(narration)
        if scenes and sum(len(s["narration"].split()) for s in scenes) >= max(1, int(len(voiceover.split()) * .65)):
            return scenes

    sentences = _sentences(voiceover) or [voiceover]
    count = min(max_scenes, len(sentences))
    groups = [[] for _ in range(count)]
    for i, sentence in enumerate(sentences):
        groups[min(count - 1, i * count // len(sentences))].append(sentence)
    return [{
        "narration": " ".join(group),
        "visual_query": " ".join(re.findall(r"[A-Za-z0-9]+", " ".join(group))[:8]) + " concept",
        "visual_type": "video",
    } for group in groups]


def allocate_scene_durations(scenes, total_duration):
    weights = [max(1, len(str(scene.get("narration", "")).split())) for scene in scenes]
    total = sum(weights) or 1
    values = [total_duration * weight / total for weight in weights]
    if values:
        values[-1] = max(.1, total_duration - sum(values[:-1]))
    return values
