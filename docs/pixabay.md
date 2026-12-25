# Configure Pixabay media search

ReelWeave searches Pixabay for images and videos that can be used as visual assets. The integration reads the API key from the `PIXABAY_API_KEY` environment variable.

## 1. Create a Pixabay account

1. Open https://pixabay.com/.
2. Select **Join** or **Sign up** and create an account.
3. Verify your email if Pixabay requests it.
4. Sign in.

## 2. Find your API key

1. Open the Pixabay API documentation: https://pixabay.com/api/docs/.
2. Follow the API instructions while signed in.
3. Locate your personal API key in the account/API documentation area.
4. Copy the key and store it securely. Treat it like a password.

Pixabay's account interface and API access conditions may change. If you do not see an API key, check the current API documentation and account requirements rather than using a key from another person.

## 3. Configure local use

Open the `.env` file in the ReelWeave repository root. Add:

```dotenv
PIXABAY_API_KEY=PASTE_YOUR_PIXABAY_API_KEY_HERE
```

Replace the placeholder with your own key. Do not include the placeholder text and do not commit the `.env` file.

## 4. Configure GitHub Actions

For cloud automation:

1. Open the ReelWeave repository on GitHub.
2. Go to **Settings** → **Secrets and variables** → **Actions**.
3. Select **New repository secret**.
4. Name it exactly `PIXABAY_API_KEY`.
5. Paste your Pixabay API key as the secret value and save.

The production workflow reads this secret and exposes it to the media module as `PIXABAY_API_KEY`.

## 5. What the integration does

The media module searches Pixabay's image and video endpoints using storyboard visual queries. It caches search results locally for 24 hours, downloads selected media into the content's input folder and writes a `media_manifest.json` file containing source-page and license information.

## 6. Check media licensing

Before publishing, review the current Pixabay Content License and any restrictions that apply to the specific asset and use case:

- License summary: https://pixabay.com/service/license-summary/
- Terms: https://pixabay.com/service/terms/

Keep attribution/source information where available. Do not assume every asset on the internet is free to reuse simply because it appears in search results.

## Troubleshooting

- **Missing API key:** confirm `PIXABAY_API_KEY` is present in local `.env` or GitHub Actions secrets.
- **No search results:** use a more concrete visual query and check the manifest.
- **HTTP 429:** you may have reached a request limit; wait and retry later.
- **Downloaded asset unavailable:** inspect the generated manifest and the corresponding media source page.
