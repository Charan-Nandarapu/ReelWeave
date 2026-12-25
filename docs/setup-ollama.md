# Install Ollama and create a local LLM runtime

ReelWeave sends script-generation requests to an Ollama-compatible HTTP endpoint. Ollama is the recommended runtime in this guide. A model is not the same thing as a runtime: Ollama runs the model and exposes the API that ReelWeave calls.

## 1. Check your machine

Model inference uses RAM, CPU and optionally a supported GPU. Larger models generally need more memory. Start with a small model if your computer has limited resources. The cloud workflow uses `qwen2.5:3b`; local users can select a model that their own hardware can run.

## 2. Install Ollama

### Windows

1. Open https://ollama.com/download/windows.
2. Download and run the Ollama installer.
3. Complete installation. Ollama runs as a background application.
4. Open PowerShell and verify:

```powershell
ollama --version
```

### macOS

1. Open https://ollama.com/download/mac.
2. Download and install Ollama.
3. Open Terminal and verify:

```bash
ollama --version
```

### Linux

Run the official installer:

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama --version
```

Use the official download page if you need platform-specific installation or troubleshooting: https://ollama.com/download

## 3. Download a model

For a modest local starting point, pull a small model:

```bash
ollama pull qwen2.5:3b
```

You can browse available models and their requirements at https://ollama.com/library. Choose a model that fits your machine; model names and resource requirements vary.

Confirm the model is installed:

```bash
ollama list
```

## 4. Start and test the runtime

Ollama normally starts its service automatically after installation. If it is not running, open a terminal and run:

```bash
ollama serve
```

Keep that terminal open. In a second terminal, test the model:

```bash
ollama run qwen2.5:3b
```

Enter a short prompt such as `Reply with READY only.` and confirm the model responds. Type `/bye` to exit the interactive session.

You can also test the local HTTP API:

```bash
curl http://localhost:11434/api/tags
```

A JSON response listing installed models confirms the API is reachable.

## 5. Point ReelWeave to Ollama

The script generator uses these environment variables:

- `OLLAMA_HOST`: host and port, default `localhost:11434`.
- `OLLAMA_URL`: full chat endpoint; if not set, ReelWeave builds it as `http://<OLLAMA_HOST>/api/chat`.
- `OLLAMA_MODEL`: model name, default `llama3.1:latest`.
- `OLLAMA_REQUEST_TIMEOUT`: read timeout in seconds, default `900`.

For example, add these values to the project's local `.env` file if you pulled Qwen:

```dotenv
OLLAMA_HOST=localhost:11434
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_REQUEST_TIMEOUT=900
```

Do not include quotes unless they are part of the value. Do not publish your `.env` file.

## 6. Important: local runtime versus GitHub Actions

The hosted production workflow installs Ollama on its GitHub runner, starts the service, and pulls `qwen2.5:3b`. Your own local Ollama service is not automatically exposed to GitHub Actions. Do not put a private computer's localhost address into GitHub secrets and expect the cloud runner to reach it.

If you change the cloud model or runtime configuration, update the workflow deliberately; this guide does not change the workflow.

## Troubleshooting

- **Connection refused:** start Ollama and retry the API test.
- **Model not found:** run `ollama pull <model-name>` and check `ollama list`.
- **Slow responses or out-of-memory errors:** use a smaller model and close memory-heavy applications.
- **Wrong model selected:** make sure `OLLAMA_MODEL` exactly matches a name shown by `ollama list`.

Official documentation: https://docs.ollama.com/
