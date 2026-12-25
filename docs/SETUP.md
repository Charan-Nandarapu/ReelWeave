# Setup guide

## Requirements

- Python 3.11 or newer
- FFmpeg and ffprobe available on `PATH`
- Ollama running locally with a model suitable for structured JSON generation
- A Pixabay API key for contextual media retrieval
- Sufficient memory and disk space for the selected model and generated media

Kokoro may download model assets on first use. Its language, voice set, and runtime dependencies should be checked against the Kokoro version installed on your machine.

## 1. Clone and install

```bash
git clone https://github.com/Charan-Nandarapu/ReelWeave.git
cd ReelWeave
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Ubuntu/Debian, install FFmpeg and a font package:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core espeak-ng
```

Verify:

```bash
python --version
ffmpeg -version
ffprobe -version
```

## 2. Configure Ollama

Install Ollama using its official installation instructions, start the service, then pull a model:

```bash
ollama pull qwen2.5:3b
ollama list
```

Copy the sample environment:

```bash
cp .env.example .env
```

Edit `.env` and set `OLLAMA_URL` and `OLLAMA_MODEL` to match your local installation. The defaults expect Ollama's local chat API at `http://localhost:11434/api/chat`.

## 3. Configure media search

Create an API key through Pixabay and set `PIXABAY_API_KEY` in `.env`. Do not paste the key into source files, queue CSVs, issue reports, or commits.

Review Pixabay's current license and API conditions before using downloaded assets. The project saves a media manifest with the source page when provided.

## 4. Configure branding

```bash
cp config/branding.example.json config/branding.json
```

Edit channel name, watermark, tagline, colors, font, and optional logo path. Keep the logo file local; do not commit assets you do not own or have permission to redistribute.

## 5. Add a queue item

```bash
cp examples/content_queue.example.csv data/content_queue.csv
```

Replace the sample row with a unique content ID, a topic, and source facts you have reviewed. See [CONTENT_QUEUE.md](CONTENT_QUEUE.md).

## 6. Generate a preview

```bash
python -m src.workflow.generate_preview --content-id sample-ai-explainer-001
```

The expected outputs are in `data/output/`:

- `<content_id>_script.json`
- `<content_id>_voice.wav`
- `<content_id>_final.mp4`
- `<content_id>.srt`

Downloaded scene assets and their manifest are stored under `data/input/<content_id>/`.

## 7. Validate

```bash
python -m compileall -q src tests
python -m unittest discover -s tests -v
```

## Optional YouTube publishing

The included YouTube adapter is separate from preview generation. It requires a Google Cloud project with YouTube Data API v3 enabled and an OAuth desktop application. Complete OAuth locally and store the resulting token at the path configured by `YOUTUBE_TOKEN_FILE` (default: `credentials/youtube-token.json`). The credentials directory is ignored by Git.

Run an explicit upload only after reviewing the finished video:

```bash
python -m src.publishing.youtube_uploader --content-id sample-ai-explainer-001 --privacy private
```

The default privacy is private. Public publishing should be an intentional operator decision. Keep platform API requirements and terms current.

## Troubleshooting

- **Ollama connection refused:** ensure the service is running and `OLLAMA_URL` is correct.
- **Model output is not valid JSON:** retry with a model that supports Ollama's JSON response format, or reduce prompt complexity.
- **No media found:** refine scene visual queries or provide a locally licensed fallback asset.
- **Kokoro audio error:** verify the supported Python/PyTorch combination for the installed Kokoro release.
- **FFmpeg subtitle/font errors:** verify FFmpeg includes the subtitles and drawtext filters and that the configured font is installed.
- **Memory pressure:** use a smaller Ollama model, close other workloads, or generate one item at a time.
