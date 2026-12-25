# Configure YouTube publishing with OAuth

The current ReelWeave publishing adapter uploads videos to YouTube using the YouTube Data API v3. It uses OAuth user authorization; a Google service account is not a replacement for the YouTube channel owner's OAuth authorization.

Do not complete this setup if you only want to generate preview videos. YouTube credentials are needed when the pipeline runs in publishing mode.

## 1. Create or select a Google Cloud project

1. Open https://console.cloud.google.com/.
2. Select the Cloud project used for this YouTube integration, or create a separate project.
3. Keep track of which project owns the API and OAuth client.

You may use the same Cloud project as Google Sheets, but the YouTube Data API and OAuth configuration must also be enabled/configured there.

## 2. Enable YouTube Data API v3

1. Open https://console.cloud.google.com/marketplace/product/google/youtube.googleapis.com.
2. Confirm the correct project is selected.
3. Click **Enable**.
4. Wait for it to finish.

## 3. Configure the OAuth consent screen

1. Open **Google Auth Platform** in the Cloud Console: https://console.cloud.google.com/auth/overview.
2. Complete the app information requested by Google.
3. Select the audience type appropriate for your Google account and deployment.
4. If the app is in testing mode, add the Google account that owns the YouTube channel as a test user.
5. Save the configuration.

Google's consent-screen requirements can change. Follow the current console prompts for audience, branding, test users and verification.

## 4. Create an OAuth client ID

1. In Google Auth Platform, open **Clients**.
2. Choose **Create Client**.
3. Select **Desktop app** as the application type. The repository uses Google's installed-app OAuth flow and opens a local browser authorization step.
4. Give the client a name, such as `ReelWeave Desktop OAuth`.
5. Create the client.
6. Download the client JSON file.
7. Store it securely. Do not commit it.

## 5. Install the OAuth dependency

The cloud workflow installs `google-auth-oauthlib` as part of its publishing setup. If you are running the YouTube authentication helper locally and the package is not installed, activate your virtual environment and run:

```bash
python -m pip install google-auth-oauthlib
```

## 6. Authorize your YouTube account locally

1. From the repository root, create the `credentials` directory if it does not exist.
2. Place the downloaded OAuth client JSON in this exact location:

```
credentials/youtube-oauth-client.json
```

3. Activate the ReelWeave Python virtual environment.
4. Run:

```bash
python -m src.publishing.youtube_auth
```

5. A browser window opens. Sign in with the Google account that manages the intended YouTube channel.
6. Review the requested YouTube permissions and approve them.
7. The helper saves the authorized token to:

```
credentials/youtube-token.json
```

The helper only performs authorization; it does not upload a video. Keep both files private. The token contains authorization to act on the connected YouTube account.

## 7. Configure GitHub Actions secrets

For cloud publishing, add these two repository Actions secrets:

| Secret name | Value |
|---|---|
| `YOUTUBE_OAUTH_CLIENT_JSON` | Complete contents of `credentials/youtube-oauth-client.json` |
| `YOUTUBE_TOKEN_JSON` | Complete contents of `credentials/youtube-token.json` |

In GitHub, open the repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**. Use the exact uppercase secret names. Paste the complete JSON contents as each secret's value.

The production workflow restores these files only when it is running in publishing mode. Do not commit either JSON file.

## 8. Test safely

1. First run the pipeline in generate-only mode. This creates a rendered video artifact without uploading it.
2. Confirm that the generated video and script are present and valid.
3. When you are ready to publish, run the publishing workflow and verify the target channel and video privacy settings before using it.

The current automated publishing path calls the uploader with public privacy. Only enable publishing when you intend the generated video to be publicly available.

## Troubleshooting

- **Access blocked / app not configured:** review the OAuth consent screen, audience and test-user settings in Google Cloud.
- **Browser authorization fails:** rerun the helper locally and complete the browser flow using the intended channel-owning Google account.
- **Token invalid or revoked:** repeat the authorization process and replace the token file and GitHub secret.
- **API disabled:** enable YouTube Data API v3 in the same Cloud project associated with the OAuth client.
- **Upload quota error:** check YouTube API quota and the workflow's queue status before retrying.

Official documentation:
- YouTube Data API: https://developers.google.com/youtube/v3
- OAuth for installed applications: https://developers.google.com/identity/protocols/oauth2/native-app
