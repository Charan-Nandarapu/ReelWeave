# Architecture

ReelWeave is organized as a pipeline of small stages with file-based hand-offs.

```mermaid
flowchart LR
    A[CSV queue] --> B[Script generator]
    B --> C[Storyboard normalizer]
    C --> D[Media provider]
    B --> E[Kokoro TTS]
    D --> F[FFmpeg renderer]
    E --> F
    F --> G[Preview MP4]
    G --> H[Optional publisher]
```

## Components

- `src/queue`: reads queue items from a CSV file and validates content IDs.
- `src/ai`: asks a local Ollama model to generate structured scripts from reviewed facts.
- `src/video/storyboard.py`: preserves exact narration excerpts and orders visual scenes.
- `src/media`: retrieves scene-specific assets and stores a media manifest.
- `src/audio`: synthesizes narration using Kokoro.
- `src/video`: adds subtitles, branding overlays, and renders vertical video.
- `src/discovery`: finds candidate topics via RSS; it is a research aid, not a fact-verification system.
- `src/publishing`: contains an optional YouTube upload adapter.

## Data contracts

A queue item has a stable, user-defined `content_id`, a topic, reviewed source facts, a source URL, and a language. The ID is used to name intermediate artefacts.

The generated script JSON contains:

- `title`, `hook`, `voiceover`
- `on_screen_text`, `caption`, `hashtags`
- `fact_check_notes`
- `visual_storyboard`: ordered records with narration excerpt, visual query, and media type

Each downloaded media record is stored in `data/input/<content_id>/media_manifest.json`. The manifest keeps the narration excerpt, selected query, local file path, source page, creator when provided, and license label.

## Reliability and review boundaries

The storyboard normalizer rejects excerpts that are not exact contiguous matches in narration order and creates a fallback storyboard when model output is malformed. Media retrieval uses bounded retries, a cache, host validation, and download-size limits.

The project does not automatically establish that RSS article snippets are correct, that generated claims are true, or that a media asset is suitable for every use. Human review remains part of the publishing process.

## Publishing boundary

Generation and publishing are separate operations. GitHub Actions in this repository only validates and builds previews. The YouTube adapter is an explicit command and defaults to private visibility. No Instagram adapter is included in this release.
