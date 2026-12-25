# Architecture

ReelWeave uses file-based hand-offs between the main stages.

```mermaid
flowchart LR
 A[CSV queue] --> B[Script generator]
 B --> C[Storyboard normalizer]
 C --> D[Scene media retrieval]
 B --> E[Kokoro TTS]
 D --> F[FFmpeg renderer]
 E --> F
 F --> G[Preview MP4]
 G --> H[Optional publishing adapter]
```

- `src/queue`: loads queue items and validates stable content IDs.
- `src/ai`: uses Ollama to create structured scripts from reviewed facts.
- `src/video/storyboard.py`: preserves exact narration excerpts and scene order.
- `src/media`: retrieves contextual images/video and records a media manifest.
- `src/audio`: synthesizes narration with Kokoro.
- `src/video`: creates subtitles, overlays and vertical MP4 output.
- `src/discovery`: finds candidate topics through RSS; it does not fact-check them.
- `src/publishing`: optional YouTube upload adapter.

## Script contract

Generated JSON includes title, hook, voiceover, on-screen text, caption, hashtags,
fact-check notes and an ordered `visual_storyboard` array. Each scene contains the
exact narration excerpt, a visual query and a media type.

## Media contract

Assets and metadata are stored at `data/input/<content_id>/media_manifest.json`.
The manifest records local paths, provider page URL, creator metadata when returned,
and the provider license label.

## Review boundaries

The normalizer checks scene excerpts against the narration. RSS candidates and LLM
outputs are not proof of factual accuracy. Operators must verify source claims and
media rights. Visual metaphors must not be presented as documentary evidence.

## Publishing boundary

Generation is separate from publishing. GitHub Actions only validates code and
builds previews. The optional YouTube adapter defaults to private. Instagram
publishing is not included in this release.
