
# ReelWeave

<p align="center">
  <strong>From a topic and verified facts to a finished, narrated, story-led short video.</strong><br/>
  An automated short-form video production pipeline.
</p>

---

## What this project does

ReelWeave is an automation system for producing short-form vertical videos. It turns a queue of researched content ideas into narrated videos with scene changes, subtitles, visual branding and publishing metadata.

Its guiding principle is simple:

> Automate the repeatable production work, but keep the facts and the story in control.

A typical run reads an eligible item from a content queue, validates the supplied facts, generates a structured script, plans a visual storyboard, retrieves relevant media, synthesizes narration, renders the final video and — when publishing mode is enabled — uploads it to a connected video platform. Processing status and publishing references are written back to the queue.

The repository includes two connected automation paths:

- **Topic discovery:** a scheduled GitHub Actions workflow gathers candidate topics from configured public technology-news feeds.
- **Video production:** a queue-driven workflow creates videos and can publish them after successful generation.

The implementation currently includes YouTube publishing. Other platforms can be added as independent adapters; they should not be assumed to be active simply because the architecture can be extended.

## At a glance

| Area | Implementation |
|---|---|
| Main language | Python 3.11 |
| Content queue | Google Sheets |
| Topic discovery | RSS feeds and source processing |
| Script generation | Ollama-compatible local LLM endpoint |
| Narration | Kokoro text-to-speech |
| Visual assets | Pixabay media search and download |
| Video composition | FFmpeg |
| Publishing | YouTube Data API integration |
| Automation | GitHub Actions |
| Validation | Python compile checks and unittest |

## Architecture

### High-level system view

~~~mermaid
flowchart TD
    A["Scheduled topic discovery"] --> B["Research and source extraction"]
    B --> C["Content queue"]
    C --> D["Queue processor"]
    D --> E["Verified-fact validation"]
    E --> F["LLM script and visual storyboard"]
    F --> G["Contextual media retrieval"]
    F --> H["Text-to-speech narration"]
    G --> I["FFmpeg video renderer"]
    H --> I
    I --> J["Rendered vertical video"]
    J --> K{"Run mode"}
    K -->|Preview| L["Review artifact"]
    K -->|Publishing| M["Platform uploader"]
    M --> N["Update queue with status and URL"]
    L --> N
~~~

### Production sequence

1. **Discover or supply a topic.** The discovery workflow reads configured public feeds and adds candidate topics to the queue. Queue items can also be supplied manually.
2. **Provide verified facts.** Each item needs concise, source-backed facts. The script generator is instructed to use only those facts.
3. **Validate the queue item.** The processor checks the item identifier, topic and facts, and rejects common webpage boilerplate in the fact field.
4. **Generate the script.** The LLM returns structured content: title, hook, narration, on-screen text, caption, hashtags, fact-check notes and a visual storyboard.
5. **Plan the visuals.** Storyboard entries map consecutive narration excerpts to specific visual queries. The media module searches for assets and records a media manifest.
6. **Generate narration.** Kokoro converts the narration into a WAV audio track.
7. **Render the video.** FFmpeg assembles the selected scenes into a vertical video, synchronizes narration, creates subtitles and applies configured branding.
8. **Review or publish.** Generate-only mode saves a reviewable video without contacting the uploader. Publishing mode uploads the rendered file and stores the resulting platform reference in the queue.
9. **Record the outcome.** Queue status, generated script and errors are updated as the item moves through the pipeline.

### Visual storytelling philosophy

The storyboard is not intended to be a sequence of literal stock-footage illustrations. It should help the viewer understand the narration.

- **Literal visuals:** show the subject being discussed.
- **Comparative visuals:** use contrasting subjects to make a difference or trade-off immediately understandable.
- **Metaphorical visuals:** use a recognizable analogy, reaction or unexpected image when it communicates the idea more clearly than a literal shot.

A metaphor is useful when the audience can understand the relationship without being told what the image is supposed to mean. Visuals should remain connected to the narration and avoid misleading implications.

## Repository layout

~~~text
.
├── .github/
│   └── workflows/
│       ├── maintenance.yml
│       ├── trend-discovery.yml
│       ├── test-ollama-cloud.yml
│       └── validate-core.yml
├── config/                 # Runtime and visual configuration
├── data/                   # Local inputs, temporary work and generated outputs
├── src/
│   ├── ai/                 # LLM-based script generation
│   ├── audio/              # Voice selection and narration generation
│   ├── maintenance/        # Maintenance utilities
│   ├── publishing/         # Platform authentication and upload adapters
│   ├── sheets/             # Queue access and status updates
│   ├── trends/             # Scheduled topic discovery
│   ├── video/              # Storyboard, media retrieval and rendering
│   └── workflow/           # End-to-end queue orchestration
├── tests/                  # Core regression tests
├── requirements.txt
├── run_pipeline.sh
└── README.md
~~~

Generated media, credentials and local runtime files are intentionally excluded from version control. Create local runtime folders as needed; do not commit generated videos, tokens, service-account files or environment files.

## Getting started

These instructions describe how to create an independent setup. You will need your own provider accounts, content queue and automation configuration. This document intentionally contains no deployment-specific account identifiers or credential values.

### 1. Prerequisites

Install the following:

- Git — [installation guide](docs/install-git.md)
- Python 3.11 — [installation guide](docs/install-python.md)
- FFmpeg — [installation guide](docs/install-ffmpeg.md)
- A working internet connection
- Ollama and a local LLM model — [runtime setup guide](docs/setup-ollama.md)
- A Google account and Google Sheets access — [Google Sheets and service-account guide](docs/google-sheets.md)
- A Pixabay developer account and API key — [Pixabay integration guide](docs/pixabay.md)
- A Google Cloud project and YouTube Data API OAuth application for automated publishing — [YouTube integration guide](docs/youtube-oauth.md)

Follow the guides before moving to the queue and integration configuration sections below.

A machine with more memory and CPU capacity will make local model inference and rendering more comfortable. GPU acceleration is optional; the cloud workflow is configured to run on GitHub-hosted Linux runners.

Verify the core tools:

~~~bash
git --version
python3 --version
ffmpeg -version
ollama --version
~~~

### 2. Clone the repository

For a private repository, first make sure your Git account has access. Then clone it:

~~~bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_REPOSITORY_DIRECTORY>
~~~

### 3. Create a Python environment

Linux / macOS:

~~~bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
~~~

Windows PowerShell:

~~~powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
~~~

The automated publishing workflow installs additional Google OAuth / API client packages and system tools explicitly. If you run the complete publishing path locally, install the optional packages required by the uploader and authentication modules, then run pip check.

### 4. Install and start the LLM runtime

Install Ollama using its official installation instructions, start the service and pull a model appropriate for your machine.

Example:

~~~bash
ollama pull qwen2.5:3b
ollama serve
~~~

In another terminal, verify that the model is available:

~~~bash
ollama list
~~~

The script generator reads its model and endpoint configuration from environment variables and includes defaults in the source. If you choose a different model or host, configure the corresponding values consistently for local execution and GitHub Actions.

### 5. Configure the content queue

The content queue must be a **Google Sheets spreadsheet**, not an Excel file stored locally. The workflow connects to it through the Google Sheets API using a Google Cloud service account. Create the spreadsheet, create a worksheet named **Content Queue**, share it with the service account's email address, and configure its spreadsheet ID.

Follow [docs/google-sheets.md](docs/google-sheets.md) for the complete, step-by-step process: enabling the API, creating a service account and JSON key, creating the spreadsheet and worksheet, granting access, setting the exact header row, and connecting it to local runs and GitHub Actions.

The integration expects a header row and uses named columns to find queue data.

At minimum, provide fields equivalent to:

| Field | Purpose |
|---|---|
| Content ID | Unique identifier for one queue item |
| Topic | Subject to explain in the video |
| Verified Facts | Source-backed facts used by the script generator |
| Status | Processing state |
| Generated Script | Structured script returned by the LLM |
| Error | Most recent processing error |
| YouTube Video ID | Platform reference after successful upload |
| YouTube URL | Published video URL |

The current sheet adapter also writes status, script and error values to configured columns. If you change the spreadsheet layout, update the adapter and its column mapping together. Keep identifiers unique and stable between retries.

**Fact quality matters.** Use concise facts from trustworthy sources, preserve dates and qualifications, and remove navigation text, advertisements, newsletter prompts and unrelated page content. The pipeline deliberately rejects common webpage boilerplate patterns rather than turning contaminated source text into narration.

### 6. Configure local integrations

The application reads local configuration from environment variables and expects provider credential files in a local credentials directory. Create all values in your own provider consoles; never copy credentials from another deployment.

Use the detailed integration guides below instead of guessing provider settings:

1. **Google Sheets:** [Create the Google Cloud project, enable Sheets API, create the service account, share the queue spreadsheet, and configure credentials](docs/google-sheets.md).
2. **Pixabay:** [Create an API key and configure media search](docs/pixabay.md).
3. **YouTube publishing:** [Enable YouTube Data API v3, create OAuth client credentials, authorize the account, and store the token](docs/youtube-oauth.md).
4. **Local environment:** Follow the configuration and verification steps in each guide. The application reads `.env` for local settings and reads credential JSON files from `credentials/`.
5. **Credential safety:** Keep all local credential files out of Git. Never paste keys or token contents into source files, README files, issues or screenshots.

For GitHub-hosted automation, complete [docs/github-actions.md](docs/github-actions.md) after the provider integrations are configured.

The repository's gitignore excludes common environment files, credential directories, service-account JSON files and generated media. Do not weaken those exclusions to make setup easier.

### 7. Configure GitHub Actions

GitHub Actions can run topic discovery and video production without keeping your own computer online.

For a separate deployment:

1. Enable Actions for the repository.
2. Review the workflow files under the GitHub workflows directory.
3. Create your own provider credentials and configuration values.
4. Add the required values to the repository's Actions secret store, matching the references used by the workflows. Never put values directly in YAML, source files, README files or commit messages.
5. Confirm each workflow has only the permissions it needs.
6. Run topic discovery manually first and verify that it can write to your own queue.
7. Run production in **generate-only / preview mode** before enabling publishing.
8. Inspect the rendered artifact and logs. Enable publishing only after authentication, metadata and video quality have been checked.

The cloud production workflow starts after a successful completion of the topic-discovery workflow. It can also be started manually. Manual execution exposes a preview mode so you can generate an artifact without uploading it.

The discovery workflow uses a cron schedule in UTC. GitHub Actions cron expressions use UTC rather than your local timezone.

### 8. Run locally

Activate the virtual environment, ensure the LLM runtime is reachable and confirm that the queue and local credentials are configured.

Run the queue processor:

~~~bash
python -m src.workflow.process_queue
~~~

For a preview run, enable generate-only mode and limit the batch size:

~~~bash
export GENERATE_ONLY=true
export MAX_UPLOADS=1
python -m src.workflow.process_queue
~~~

Windows PowerShell:

~~~powershell
$env:GENERATE_ONLY = "true"
$env:MAX_UPLOADS = "1"
python -m src.workflow.process_queue
~~~

The processor also supports an optional content selector to target one known queue item. The maximum-upload setting limits the number of successful uploads in one run.

The convenience shell script activates the repository virtual environment, creates the log directory and uses a lock to avoid overlapping local queue runs:

~~~bash
chmod +x run_pipeline.sh
./run_pipeline.sh
~~~

The shell script expects the repository to be located in the default project directory configured inside the script. If you clone it elsewhere, update that path or invoke the Python module directly.

### 9. Run validation

Before changing the pipeline or enabling automation, run the repository's checks:

~~~bash
python -m compileall -q src tests
python -m unittest discover -s tests -v
~~~

The core validation GitHub Actions workflow runs these checks on relevant pushes, pull requests and manual dispatches.

## Queue states and recovery

The queue processor uses status values to communicate progress:

| Status | Meaning |
|---|---|
| PENDING | Ready to be processed |
| IN_PROGRESS | A worker has started the item |
| SCRIPT_GENERATED | Structured script is available |
| AUDIO_GENERATED | Narration audio is available |
| VIDEO_GENERATED | Video was rendered in preview mode |
| YOUTUBE_UPLOADED | Upload completed and the platform reference was saved |
| WAITING_YOUTUBE_LIMIT | Publishing paused because the platform upload limit was reached |
| ERROR | Processing failed; inspect the error before retrying |

A previously generated, structurally valid script is reused after certain downstream failures. This avoids unnecessary LLM calls when the failure happened during media retrieval, narration or rendering.

Retryable infrastructure failures can be picked up again by the queue adapter. Not every error is automatically retryable: incorrect facts, invalid queue data, missing credentials and configuration errors should be fixed before another run.

## Output files

During processing, the pipeline writes generated assets under the local data directory. Typical outputs include:

- Structured script JSON
- Narration WAV audio
- Subtitle SRT file
- Downloaded visual assets and a media manifest
- Intermediate scene clips
- Final rendered MP4 video

The cloud workflow uploads rendered MP4 files as temporary workflow artifacts for review. Artifact retention is configured in the workflow and can be adjusted for an independent deployment.

## Configuration reference

The code and workflow files are the source of truth for configuration. Common settings include:

| Setting | What it controls |
|---|---|
| LLM host / endpoint | Where the local or cloud model runtime is reachable |
| LLM model | Model used to generate the script and storyboard |
| LLM request timeout | Maximum wait for a model response |
| Content selector | Optional single queue item to process |
| Maximum uploads | Upper bound for one queue-processing run |
| Generate-only mode | Render a preview without uploading |
| Spreadsheet configuration | Which queue document the adapter connects to |
| Media-provider configuration | Credentials and options for stock-media search |
| OAuth configuration | Authentication for the publishing integration |

For exact variable names and current defaults, inspect the relevant source and workflow files in your own checkout. This README intentionally avoids deployment-specific secret names, identifiers, account details and credential material.

## Troubleshooting

### The queue cannot be opened
- Confirm the spreadsheet exists and the service account has access.
- Check that the local credential file is present at the path expected by the adapter.
- Verify that your environment points to the correct spreadsheet.
- Confirm the worksheet headers match the adapter's expected fields.

### The LLM request fails or times out
- Check that the Ollama service is running and reachable.
- Confirm the selected model is installed.
- Try a smaller model if the machine has limited memory.
- Increase the request timeout for slower hardware.
- Inspect the runner log before changing prompt or model settings.

### No useful visual assets are found
- Check the media-provider configuration and network access.
- Make storyboard visual queries concrete and searchable.
- Confirm the media manifest contains usable files.
- The renderer can fall back to topic-level media or a configured background when storyboard assets are unavailable.

### The rendered video is missing or invalid
- Confirm FFmpeg is installed and available on PATH.
- Check that the script JSON and narration WAV exist and are non-empty.
- Review renderer output for filter, codec or missing-input errors.
- Inspect the generated subtitles and media manifest.

### Publishing fails
- Confirm OAuth setup is complete and the token is valid.
- Verify that the connected account is permitted to upload.
- Check platform quota / upload limits and retry only when appropriate.
- Use generate-only mode while diagnosing publishing issues so video generation can be tested independently.

## Security and responsible use

- Never commit API keys, OAuth tokens, service-account files, environment files or private URLs.
- Use repository secrets for cloud credentials and restrict access to trusted maintainers.
- Grant integrations only the permissions they need.
- Do not place personal data or private source material in public logs or generated captions.
- Verify source facts before production. LLM-generated scripts are drafts, not independent evidence.
- Respect copyright, licensing terms, platform policies and attribution requirements for every media asset.
- Review generated videos before enabling unattended public publishing.
- Treat automated publishing as a privileged operation; use preview mode while changing prompts, media selection or rendering logic.

## Customization ideas

The code is separated into modules so the pipeline can evolve without rewriting the orchestration layer.

- Add a new source adapter under the trends module.
- Improve source verification before facts enter the queue.
- Tune script prompts and storyboard normalization in the AI and video modules.
- Add a new TTS engine behind the audio module.
- Add media providers behind the video media-retrieval layer.
- Add another publishing destination as an independent adapter under the publishing module.
- Add tests for new queue states, provider failures and rendering edge cases.

When extending the project, keep provider-specific code isolated, preserve the queue's status contract and add regression tests for behavior that affects existing runs.

## Deployment checklist

- [ ] Python and FFmpeg are installed.
- [ ] The virtual environment and dependencies are ready.
- [ ] The LLM runtime responds and the selected model is available.
- [ ] The queue spreadsheet is accessible and its headers are correct.
- [ ] Local credentials are stored outside version control.
- [ ] Media retrieval works with the deployment's own provider configuration.
- [ ] A sample script passes fact and structure checks.
- [ ] A preview video renders and has been reviewed.
- [ ] Publishing authentication has been tested separately.
- [ ] GitHub Actions secrets and permissions are configured securely.
- [ ] Scheduled discovery and downstream workflow behavior have been verified.

---

<p align="center">
  <strong>Build thoughtfully. Verify the facts. Tell the story visually. Automate only what you have tested.</strong>
</p>
