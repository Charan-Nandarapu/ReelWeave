# Setup guide

## Requirements

Python 3.11+, FFmpeg/ffprobe, Ollama, and sufficient memory and disk for the model
and generated assets. A Pixabay API key is required for contextual stock search.
Kokoro may download model files on first use; check its installed version's Python
and PyTorch requirements.

## Install

```bash
git clone https://github.com/Charan-Nandarapu/ReelWeave.git
cd ReelWeave
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Ubuntu/Debian system packages:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core espeak-ng
```

Check `python --version`, `ffmpeg -version` and `ffprobe -version`.

## Ollama

Install Ollama using its official instructions, start the service, and pull a
model that supports structured JSON output:

```bash
ollama pull qwen2.5:3b
ollama list
```

Set `OLLAMA_URL` and `OLLAMA_MODEL` in `.env`. The default URL is
`http://localhost:11434/api/chat`.

## Environment and branding

```bash
cp .env.example .env
cp config/branding.example.json config/branding.json
```

Edit the model, Pixabay key, channel watermark, tagline, colors and font. Never
commit `.env`, OAuth tokens, private assets, or credentials.

## Queue

```bash
cp examples/content_queue.example.csv data/content_queue.csv
```

Replace the example row with a unique content ID, topic, and source facts you have
reviewed. See [CONTENT_QUEUE.md](CONTENT_QUEUE.md).

## Preview

```bash
python -m src.workflow.generate_preview --content-id sample-ai-explainer-001
```

The script JSON, WAV narration, SRT captions and final MP4 are placed in
`data/output/`. Scene media and its manifest are stored under
`data/input/<content_id>/`.

## Tests

```bash
python -m compileall -q src tests
python -m unittest discover -s tests -v
```

## Optional YouTube publishing

Enable YouTube Data API v3 in your own Google Cloud project, create an OAuth
desktop client and complete OAuth locally. Save the token at
`credentials/youtube-token.json` (or set `YOUTUBE_TOKEN_FILE`). That directory
is excluded from Git.

After reviewing the generated video, run:

```bash
python -m src.publishing.youtube_uploader --content-id sample-ai-explainer-001 --privacy private
```

Privacy defaults to private. Public uploads require an explicit choice. Review
current API quotas and platform terms before enabling publishing.

## Troubleshooting

- Connection refused: start Ollama and verify the URL.
- Invalid JSON: use a model supporting JSON mode or simplify the prompt.
- No matching media: refine visual queries or supply licensed assets locally.
- Kokoro initialization errors: verify the installed Kokoro/PyTorch combination.
- Subtitle/font errors: check FFmpeg filters and the configured font.
- Low memory: choose a smaller local model and process one item at a time.
