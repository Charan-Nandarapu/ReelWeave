# Configure GitHub Actions for cloud automation

ReelWeave uses GitHub Actions to run scheduled topic discovery and the video-production workflow on GitHub-hosted Ubuntu runners. Your computer does not need to remain switched on for scheduled cloud runs.

## 1. Enable Actions

1. Open your ReelWeave repository on GitHub.
2. Select the **Actions** tab.
3. If Actions are disabled, follow GitHub's prompt to enable them.
4. Open **Settings** → **Actions** → **General** and confirm the repository's Actions policy permits the workflows used by the repository.

Do not change workflow YAML simply to complete account setup.

## 2. Add repository secrets

Open **Settings** → **Secrets and variables** → **Actions**. Choose **New repository secret** for each value below.

| Secret name | Required for | Secret value |
|---|---|---|
| `GOOGLE_SHEET_ID` | Discovery and production | Google Sheets spreadsheet ID |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Discovery and production | Complete service-account JSON file contents |
| `PIXABAY_API_KEY` | Video production | Pixabay API key |
| `YOUTUBE_OAUTH_CLIENT_JSON` | Publishing mode | Complete YouTube OAuth client JSON file contents |
| `YOUTUBE_TOKEN_JSON` | Publishing mode | Complete YouTube token JSON file contents |

Use the exact spelling and uppercase names. Do not add quotation marks around JSON. Copy the complete JSON file contents, not the file path.

The YouTube secrets are required for publishing mode. Generate-only mode restores the Google service-account credential but does not require the YouTube OAuth files.

## 3. Understand the two workflows

The repository contains:

- `.github/workflows/trend-discovery.yml`: runs topic discovery on its schedule and can also be started manually.
- `.github/workflows/test-ollama-cloud.yml`: starts after a successful discovery workflow, and can also be started manually.

The production workflow installs Python dependencies, FFmpeg and Ollama on the hosted runner, downloads its configured model, restores the provider credentials, and runs the queue processor. The workflow currently uses `qwen2.5:3b` on the GitHub runner.

## 4. Run topic discovery manually

1. Open the **Actions** tab.
2. Select **AI Reels - Daily Trend Discovery**.
3. Choose **Run workflow**.
4. Select the `main` branch if prompted.
5. Start the run.
6. Open the run and inspect its logs.
7. Confirm new topic rows appear in the Google Sheets worksheet named `Content Queue`.

The discovery workflow is scheduled at `30 2,8,14,20 * * *` UTC. GitHub cron uses UTC; the schedule corresponds to 08:00, 14:00, 20:00 and 02:00 India Standard Time.

## 5. Run a preview before publishing

1. Open **Actions**.
2. Select **AI Reels - Complete Cloud Publishing**.
3. Choose **Run workflow**.
4. Leave the content ID empty to process the pending queue, or enter a specific existing Content ID.
5. Keep `generate_only` set to `true`.
6. Start the workflow.
7. Wait for it to finish.
8. Open the run's **Artifacts** section and download the rendered MP4.
9. Watch the video and inspect the workflow logs.

Generate-only mode is intended to render the video without uploading it.

## 6. Enable publishing when ready

When you intentionally want the pipeline to publish:

1. Confirm the YouTube OAuth setup is complete and the YouTube secrets exist.
2. Confirm the queue item and generated video are correct.
3. Run **AI Reels - Complete Cloud Publishing** manually.
4. Set `generate_only` to `false`.
5. Start the workflow and inspect its result.

The automatic workflow path also starts the production workflow after successful topic discovery. In that path, the production workflow runs in publishing mode. The current uploader publishes to YouTube; Instagram publishing is not implemented in this repository.

## 7. Inspect logs and artifacts

- Open an Actions run to see each step's logs.
- Open the **Artifacts** area to download the generated MP4. Artifacts are configured to be retained for seven days.
- Check the Google Sheet for updated processing status, generated script, error and YouTube URL.
- Never paste secrets or full credential JSON into logs or issue comments.

## Security

Only grant repository write/admin access to people you trust. Repository Actions secrets are available to workflows according to GitHub's security model; review changes to workflow files before running them. Do not expose secrets to untrusted pull-request code.

Official documentation: https://docs.github.com/actions
