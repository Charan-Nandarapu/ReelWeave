# ReelWeave

**Weaving ideas into stories.**

ReelWeave is an open-source, configurable workflow for turning research-backed ideas into short-form videos. It combines AI-assisted scriptwriting, narration-aware visual storyboards, text-to-speech, contextual stock-media retrieval, subtitle generation, FFmpeg rendering, and an optional publishing adapter.

The goal is to provide a reusable foundation—not a locked-down video editor or a hosted service. Clone it, change the providers, customize the visual identity, and build a workflow that fits your own content operation.

> **Safety by default:** the included workflow generates local preview videos. Publishing is an explicit, separately configured step and defaults to private visibility.

## What it does

- **Research-to-script:** creates a concise narration from facts supplied by the operator. It is instructed not to invent factual claims.
- **Narration-aware storyboards:** divides narration into ordered scene excerpts and associates each scene with a visual search query.
- **Contextual visual storytelling:** supports literal, comparative, and metaphorical imagery when the visual meaning remains relevant to the narration.
- **Voice generation:** creates narration with Kokoro TTS.
- **Contextual media:** searches Pixabay for scene-specific video and image assets, records source-page metadata, and keeps a fallback path.
- **Video rendering:** creates vertical 9:16 videos, subtitles, overlays, and a final H.264/AAC MP4 using FFmpeg.
- **Topic discovery:** includes an RSS-based discovery module that filters recent articles and extracts candidate supporting statements. Human review is still required before treating extracted text as verified facts.
- **Queue processing:** reads a simple CSV file with user-defined content IDs.
- **Optional publishing:** includes a YouTube upload adapter. It is disabled unless explicitly configured and defaults to private uploads.

## Workflow overview

```mermaid
flowchart TD
    A[Topic and source material] --> B[Operator review of facts]
    B --> C[AI script generation]
    C --> D[Narration-aligned storyboard]
    D --> E[Scene-specific media retrieval]
    E --> F[Kokoro text-to-speech]
    F --> G[FFmpeg video rendering]
    G --> H[Preview MP4]
    H --> I{Explicit publish step?}
    I -->|No| J[Review and revise]
    I -->|Yes| K[Configured publishing adapter]
```

## Project structure

```text
ReelWeave/
├── .github/workflows/
│   ├── validate.yml
│   └── preview.yml
├── config/
│   ├── branding.example.json
│   └── settings.example.env
├── data/
│   ├── input/
│   ├── output/
│   └── temp/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── SETUP.md
│   ├── CONTENT_QUEUE.md
│   └── STORYBOARD_GUIDE.md
├── examples/
│   ├── content_queue.example.csv
│   └── script.example.json
├── src/
│   ├── ai/
│   ├── audio/
│   ├── discovery/
│   ├── media/
│   ├── publishing/
│   ├── queue/
│   ├── video/
│   └── workflow/
├── tests/
├── .env.example
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Quick start

See **[docs/SETUP.md](docs/SETUP.md)** for operating-system dependencies, Ollama setup, Python installation, provider configuration, and first preview.

At a glance:

1. Install Python 3.11+, FFmpeg/ffprobe, and Ollama.
2. Clone the repository and create a virtual environment.
3. Install `requirements.txt`.
4. Copy `.env.example` to `.env` and add your own provider settings.
5. Copy `config/branding.example.json` to `config/branding.json`.
6. Add a reviewed item to `data/content_queue.csv`.
7. Run the workflow in preview mode.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
cp config/branding.example.json config/branding.json
```

## Content IDs are yours to choose

ReelWeave does not require a numbered sequence or a particular prefix. Use any unique ID containing letters, digits, underscores, or hyphens, for example:

- `sample-ai-explainer-001`
- `robotics_story_march`
- `how-llms-work`

The same ID ties together script, narration, media, and rendered output files. Keep IDs stable once an item enters the queue.

## Visual storytelling philosophy

ReelWeave uses **Contextual Metaphorical Visual Storytelling**:

1. **Literal:** show the subject being discussed.
2. **Comparative:** use two contrasting visuals when the narration compares outcomes, quality, scale, or behaviour.
3. **Metaphorical:** use an understandable analogy when it makes an abstract idea easier to grasp.

A visual does not have to be a literal depiction of every spoken word. It must, however, support the meaning of the narration and avoid misleading viewers. See [the storyboard guide](docs/STORYBOARD_GUIDE.md).

## Providers and current scope

| Capability | Included implementation | Notes |
|---|---|---|
| Script generation | Ollama local API | Model configurable through environment |
| Storyboard normalization | Python | Keeps scene excerpts in narration order |
| Text-to-speech | Kokoro | English pipeline supplied in this starter |
| Stock media | Pixabay | API key required; observe provider terms |
| Rendering | FFmpeg | Vertical 720 × 1280 output |
| Queue | CSV | Local and easy to replace |
| Topic discovery | RSS + article extraction | Review extracted statements before use |
| Publishing | YouTube adapter | Optional; private by default |
| Instagram publishing | Not included | Add an adapter using the platform's current official API |

The public starter intentionally does not include any personal channel, mascot, spreadsheet, cloud credential, or deployment schedule. A private deployment may use additional integrations; those are not assumed here.

## Responsible use

- Supply sources you are entitled to access and use.
- Review facts, dates, names, numbers, claims, and generated scripts before publication.
- Verify that every media asset is licensed for your intended use. The media manifest records the provider page where available; it is not a legal determination.
- Do not remove creator attribution or violate media-provider terms.
- Review platform policies and current API requirements before enabling uploads.
- Keep tokens, OAuth files, API keys, service-account files, and private datasets out of Git.
- Do not automatically publish unreviewed content.

## Development

Compile and run the tests:

```bash
python -m compileall -q src tests
python -m unittest discover -s tests -v
```

GitHub Actions runs lightweight validation on pull requests and pushes. The manual preview workflow is opt-in and does not publish videos.

## Contributing

Issues and pull requests are welcome. Please include reproducible steps, expected behaviour, actual behaviour, and logs with secrets removed. For provider integrations, prefer small adapters behind clear interfaces.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).

---

**ReelWeave — Weaving ideas into stories.**
