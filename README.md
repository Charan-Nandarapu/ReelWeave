# ReelWeave

**Weaving ideas into stories.**

ReelWeave is an open-source, configurable workflow for turning research-backed ideas into short-form videos. It combines AI-assisted scriptwriting, narration-aware visual storyboards, text-to-speech, contextual stock-media retrieval, subtitle generation, FFmpeg rendering, and an optional publishing adapter.

It is a reusable foundation—not a locked-down editor or hosted service. Clone it, replace providers, customize your visual identity, and build a workflow for your own content operation.

> **Safe by default:** GitHub Actions validates code and builds preview videos only. Publishing is a separate, deliberate action and defaults to private visibility.

## What it does

- Generates scripts from operator-reviewed facts using a local Ollama model.
- Creates ordered storyboards whose narration excerpts align with the voiceover.
- Supports literal, comparative, and metaphorical visual storytelling.
- Generates narration with Kokoro TTS.
- Retrieves contextual video and image assets from Pixabay and records a media manifest.
- Renders vertical 9:16 video with subtitles and configurable overlays using FFmpeg.
- Discovers candidate topics from RSS feeds. Human review is required; discovery is not fact verification.
- Reads a CSV queue with user-defined content IDs.
- Includes an optional YouTube upload adapter. It defaults to private.

## Workflow

```mermaid
flowchart TD
 A[Topic and source material] --> B[Operator reviews facts]
 B --> C[AI script generation]
 C --> D[Narration-aligned storyboard]
 D --> E[Scene media retrieval]
 E --> F[FFmpeg rendering]
 C --> G[Kokoro narration]
 G --> F
 F --> H[Preview MP4]
 H --> I{Explicit publish action?}
 I -->|No| J[Review and revise]
 I -->|Yes| K[Configured publishing adapter]
```

## Project structure

```text
ReelWeave/
├── .github/workflows/       # validation and manual preview
├── config/                  # branding and environment examples
├── data/                    # local queue, inputs, outputs and temp files
├── docs/                    # setup, architecture, queue and storyboard guide
├── examples/                # sample queue row and script JSON
├── src/
│   ├── ai/                  # Ollama script generation
│   ├── audio/               # Kokoro narration
│   ├── discovery/           # RSS topic candidates
│   ├── media/               # Pixabay retrieval
│   ├── publishing/          # optional YouTube adapter
│   ├── queue/               # CSV queue reader
│   ├── video/               # storyboard, branding, rendering
│   └── workflow/            # preview orchestration
├── tests/
├── .env.example
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Quick start

See [docs/SETUP.md](docs/SETUP.md) for detailed installation instructions.

```bash
git clone https://github.com/Charan-Nandarapu/ReelWeave.git
cd ReelWeave
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
cp config/branding.example.json config/branding.json
cp examples/content_queue.example.csv data/content_queue.csv
```

Install Python 3.11+, FFmpeg/ffprobe, and Ollama first. Pull a compatible model, add your Pixabay API key to `.env`, and edit the branding configuration.

Generate a local preview:

```bash
python -m src.workflow.generate_preview --content-id sample-ai-explainer-001
```

## Flexible content IDs

There is no required numbering pattern or prefix. Examples:

- `sample-ai-explainer-001`
- `robotics_story_v2`
- `how-llms-work`

IDs must contain only letters, digits, underscores or hyphens and must be unique in the queue. The same ID names the script, narration, visual assets and rendered file.

## Contextual visual storytelling

ReelWeave uses three visual modes:

1. **Literal:** depict the topic directly.
2. **Comparative:** use contrasting visuals to clarify a comparison.
3. **Metaphorical:** use an understandable analogy to make an abstract idea accessible.

Visuals need not literally depict every spoken phrase, but they must support the narration and must not mislead viewers. Read [the storyboard guide](docs/STORYBOARD_GUIDE.md).

## Included providers and scope

| Capability | Implementation | Notes |
|---|---|---|
| Script generation | Ollama local API | Model configurable |
| Storyboard | Python | Ordered narration excerpt validation |
| Narration | Kokoro | English pipeline in this starter |
| Stock media | Pixabay | API key and license review required |
| Rendering | FFmpeg | Vertical 720 × 1280 MP4 |
| Queue | CSV | Replaceable with another backend |
| Topic discovery | RSS | Human fact review required |
| Publishing | YouTube adapter | Optional, private by default |
| Instagram publishing | Not included | Add an adapter using the platform's current official API |

This public starter excludes personal channel branding, private spreadsheets, credentials, deployment identifiers and schedules.

## Responsible use

- Use source material you are entitled to access.
- Verify claims, numbers, dates, names and context before publication.
- Review each asset's license and suitability for your intended use.
- The media manifest is provenance metadata, not legal advice.
- Keep keys, OAuth tokens, service accounts and private datasets out of Git.
- Do not automatically publish unreviewed outputs.

## Validate

```bash
python -m compileall -q src tests
python -m unittest tests.test_storyboard tests.test_queue tests.test_discovery -v
```

GitHub Actions performs lightweight validation on pull requests and pushes. The manual preview workflow builds an artefact; it does not upload to social platforms.

## Contributing

Issues and pull requests are welcome. Include reproducible steps, expected and actual behaviour, and logs with secrets removed. Provider integrations should be isolated behind small, well-documented adapters.

## License

MIT. See [LICENSE](LICENSE).

---

**ReelWeave — Weaving ideas into stories.**
