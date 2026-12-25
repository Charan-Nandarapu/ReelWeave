# Setup guide

## Requirements

Python 3.11+, FFmpeg/ffprobe, Ollama, and a machine with enough RAM/disk for your
selected language model and generated media. A Pixabay API key is needed for
automatic contextual stock-media retrieval. Kokoro may download model assets on
first use; check its version's Python and PyTorch compatibility.

## Install

```bash
git clone https://github.com/Charan-Nandarapu/ReelWeave.git
cd ReelWeave
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Ubuntu/Debian:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg fonts-dejavu-core espeak-ng
```

Check `python --version`, `ffmpeg -version` and `ffprobe -version`.

## Ollama

Install Ollama using its official installation instructions, start the service,
and pull a model that supports JSON responses:

```bash
ollama pull qwen2.5:3b
ollama list
```

Set `OLLAMA_URL` and `OLLAMA_MODEL` in `.env`. Defaults target
`http://localhost:11434/api/chat`.

## Environment and branding

```bash
cp .env.example .env
cp config/branding.example.json config/branding.json
```

Edit your model, Pixabay API key, channel watermark, tagline, colors, and font.
Do not commit `.env`, credentials, private assets, or tokens.

## Queue

```bash
cp examples/content_queue.example.csv data/content_queue.csv
```

Replace the example row with a unique ID, topic and source facts you personally
reviewed. See [CONTENT_QUEUE.md](CONTENT_QUEUE.md).

## Preview

```bash
python -m src.workflow.generate_preview --content-id sample-ai-explainer-001
```

Generated script, WAV audio, SRT captions and MP4 are placed in `data/output/`.
Scene assets and a media manifest appear under `data/input/<content_id>/`.

## Tests

```bash
python -m compileall -q src tests
python -m unittest discover -s tests -v
```

## Optional YouTube publishing

Enable YouTube Data API v3 in your own Google Cloud project, create an OAuth
desktop client and complete OAuth locally. Store the OAuth token at
`credentials/youtube-token.json` (or set `YOUTUBE_TOKEN_FILE`). The credentials
directory is ignored by Git.

After reviewing a generated video, run:

```bash
python -m src.publishing.youtube_uploader --content-id sample-ai-explainer-001 --privacy private
```

Privacy defaults to private. Public uploads must be an intentional decision.
Review current YouTube API quotas and platform terms first.

## Troubleshooting

- Connection refused: start Ollama and verify the URL.
- Invalid JSON: use a model that supports JSON mode or simplify the prompt.
- No matching media: refine scene queries or supply licensed media locally.
- Kokoro initialization errors: verify its supported Python/PyTorch combination.
- Subtitle/font errors: confirm FFmpeg includes subtitles/drawtext and the font exists.
- Low memory: use a smaller local model and process one item at a time.
