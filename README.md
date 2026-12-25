# ReelWeave

**Weaving ideas into stories.**

ReelWeave is an open-source, configurable workflow for turning research-backed ideas into short-form videos. It combines AI-assisted scriptwriting, narration-aware visual storyboards, text-to-speech, contextual stock-media retrieval, subtitle generation, FFmpeg rendering, and a publishing adapter.

It is a reusable foundation—not a locked-down editor or hosted service. Clone it, configure your providers and credentials, customize your visual identity, and adapt it to your content operation.

> **Keep credentials private:** API keys, OAuth tokens, service-account files, and channel-specific configuration belong in local environment files or GitHub Actions secrets. Never commit them to the repository.

## What it does

- Discovers candidate topics from RSS feeds.
- Generates scripts with a locally hosted Ollama model.
- Creates ordered storyboards whose narration excerpts align with the voiceover.
- Supports literal, comparative, and metaphorical visual storytelling.
- Generates narration with Kokoro TTS.
- Retrieves contextual video and image assets from Pixabay and records a media manifest.
- Renders vertical 9:16 videos with subtitles and configurable overlays using FFmpeg.
- Reads content from a queue with user-defined content IDs.
- Includes a YouTube upload adapter.

## Workflow overview

The content-generation stages run in sequence, with narration generated alongside the visual plan and combined during rendering.

```mermaid
flowchart TD
 A[Topic and source material] --> B[Automated script generation]
 B --> C[Narration-aligned storyboard]
 C --> D[Contextual scene media retrieval]
 B --> E[Kokoro narration]
 D --> F[FFmpeg video rendering]
 E --> F
 F --> G[Rendered short-form video]
 G --> H[Configured publishing integration]
```

There is no mandatory human-approval stage in this workflow diagram.

## Documentation

The `docs/` folder contains the detailed guides. Use the direct links below to open the guide for the task you are doing:

| Document | What it covers and when to read it |
|---|---|
| [Setup Guide](docs/SETUP.md) | Step-by-step installation, prerequisites, environment configuration, and running ReelWeave. **Start here when setting up the project for the first time.** |
| [Architecture](docs/ARCHITECTURE.md) | Components, responsibilities, and how information flows through the system. Read this to understand the design before modifying or extending the code. |
| [Content Queue Guide](docs/CONTENT_QUEUE.md) | Queue structure, supported fields, content IDs, and examples. Read this when adding or managing content. |
| [Storyboard Guide](docs/STORYBOARD_GUIDE.md) | Storyboard format, narration alignment, and literal, comparative, and metaphorical visual approaches. Read this when creating or adjusting storyboards. |

You can also browse the complete [docs folder](docs/) on GitHub.

## Project structure

```text
ReelWeave/
├── .github/workflows/       # validation and preview workflows
├── config/                  # branding and environment examples
├── data/                    # local queue, inputs, outputs and temp files
├── docs/                    # setup, architecture, queue and storyboard guides
├── examples/                # sample queue row and script JSON
├── src/
│   ├── ai/                  # Ollama script generation
│   ├── audio/               # Kokoro narration
│   ├── discovery/           # RSS topic discovery
│   ├── media/               # Pixabay retrieval
│   ├── publishing/          # YouTube upload adapter
│   ├── queue/               # CSV queue reader
│   ├── video/               # storyboard, branding, rendering
│   └── workflow/            # generation orchestration
├── tests/
├── .env.example
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## Quick start

For a first-time installation, follow the complete [Setup Guide](docs/SETUP.md). The commands below are a short overview; the setup guide explains each prerequisite and configuration step.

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

Install Python 3.11+, FFmpeg/ffprobe, and Ollama first. Pull a compatible model, add your Pixabay API key to `.env`, and edit the branding configuration. Follow [docs/SETUP.md](docs/SETUP.md) for the complete instructions and troubleshooting guidance.

Generate a local preview:

```bash
python -m src.workflow.generate_preview --content-id sample-ai-explainer-001
```

## Flexible content IDs

There is no required numbering pattern or prefix. Examples:

- `sample-ai-explainer-001`
- `robotics_story_v2`
- `how-llms-work`

IDs must contain only letters, digits, underscores or hyphens and must be unique in the queue. The same ID names the script, narration, visual assets and rendered file. See the [Content Queue Guide](docs/CONTENT_QUEUE.md) for queue fields and examples.

## Contextual visual storytelling

ReelWeave uses three visual modes:

1. **Literal:** depict the topic directly.
2. **Comparative:** use contrasting visuals to clarify a comparison.
3. **Metaphorical:** use an understandable analogy to make an abstract idea accessible.

Visuals need not literally depict every spoken phrase, but they must support the narration and must not mislead viewers. Read the [Storyboard Guide](docs/STORYBOARD_GUIDE.md) for examples and structure.

## Included providers and current scope

| Capability | Implementation | Notes |
|---|---|---|
| Script generation | Ollama local API | Model configurable |
| Storyboard | Python | Ordered narration excerpt validation |
| Narration | Kokoro | English pipeline in this starter |
| Stock media | Pixabay | API key and license review required |
| Rendering | FFmpeg | Vertical 720 × 1280 MP4 |
| Queue | CSV | Replaceable with another backend |
| Topic discovery | RSS | Produces candidate topics |
| Publishing | YouTube adapter | Requires the channel's own credentials |
| Instagram publishing | Not included | Add an adapter using the platform's current official API |

The public repository contains reusable generation components and examples. It does not contain private channel credentials, private spreadsheets, deployment identifiers, or account-specific secrets. See [Architecture](docs/ARCHITECTURE.md) for the component-level design and the [Setup Guide](docs/SETUP.md) for configuration details.

## Responsible use

- Use source material you are entitled to access.
- Treat automatically extracted or generated statements as source-grounded material, not as independently proven facts.
- Check that claims, numbers, dates, names, and context are accurate and supported by the source.
- Review each asset's license and suitability for your intended use.
- The media manifest is provenance metadata, not legal advice.
- Keep keys, OAuth tokens, service accounts, and private datasets out of Git.

## Validate

```bash
python -m compileall -q src tests
python -m unittest tests.test_storyboard tests.test_queue tests.test_discovery -v
```

GitHub Actions performs lightweight validation on pull requests and pushes. The preview workflow can be run manually to build a preview artefact; it does not upload to social platforms.

## Contributing

Issues and pull requests are welcome. Include reproducible steps, expected and actual behaviour, and logs with secrets removed. Provider integrations should be isolated behind small, well-documented adapters.

## License

MIT. See [LICENSE](LICENSE).

---

**ReelWeave — Weaving ideas into stories.**
