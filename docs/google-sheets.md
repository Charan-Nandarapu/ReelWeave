# Configure Google Sheets and the service account

ReelWeave's queue is a **Google Sheets spreadsheet**. The Python integration uses the Google Sheets API through the `gspread` library and authenticates as a Google Cloud service account. The service account must be explicitly given access to the spreadsheet.

Follow every step in order.

## 1. Create or select a Google Cloud project

1. Sign in to the Google account you want to use for this deployment.
2. Open https://console.cloud.google.com/.
3. Use the project selector at the top of the page.
4. Select an existing project or choose **New Project**.
5. Give the project a recognizable name, such as `ReelWeave-Queue`.
6. Create the project and make sure it is selected.

## 2. Enable the Google Sheets API

1. Open the Google Sheets API page: https://console.cloud.google.com/marketplace/product/google/sheets.googleapis.com
2. Confirm the correct Cloud project is selected.
3. Click **Enable**.
4. Wait for the API to finish enabling.

## 3. Create a service account

1. Open https://console.cloud.google.com/iam-admin/serviceaccounts.
2. Confirm the correct project is selected.
3. Click **Create Service Account**.
4. Enter a name, for example `reelweave-sheets-agent`.
5. Add a description such as `Reads and updates the ReelWeave content queue`.
6. Continue through the wizard. The service account only needs access to the spreadsheet you share with it; do not grant broad project roles just to edit the sheet.
7. Finish creating the service account.
8. Open the new service account and copy its email address. It will look like `name@project-id.iam.gserviceaccount.com`.

## 4. Create a JSON key

1. Open the service account.
2. Select its **Keys** tab.
3. Choose **Add Key** → **Create new key**.
4. Select **JSON** and create the key.
5. Your browser downloads a JSON file. Store it securely; this file authenticates the service account.
6. Do not send it to anyone, commit it to Git, or paste its contents into a public issue.

If your organization disables service-account key creation, follow its approved workload identity or credential process instead. The current local adapter expects a service-account JSON file, and the GitHub workflow expects the JSON contents in a repository secret; alternative authentication requires code/workflow changes and is not covered by this setup.

## 5. Create the Google Sheets spreadsheet

1. Open https://sheets.google.com/.
2. Click **Blank spreadsheet**.
3. Give the spreadsheet a name, for example `ReelWeave Content Queue`.
4. Rename the first worksheet tab to exactly **Content Queue**. The spelling and capitalization must match.
5. In row 1, enter these headers in this exact order, one header per column:

| Column | Header |
|---|---|
| A | Content ID |
| B | Topic |
| C | Verified Facts |
| D | Source URL |
| E | Rights Evidence |
| F | Language |
| G | Status |
| H | Generated Script |
| I | Error |
| J | YouTube Video ID |
| K | YouTube URL |

The adapter reads records using the header names. It writes status, generated script and error to columns G–I, and YouTube video ID and URL to J–K. Keep the order above; do not insert or rearrange columns unless you also change the adapter.

6. Copy the spreadsheet ID from its URL. For a URL like:

```
https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit#gid=0
```

The value between `/d/` and `/edit` is the spreadsheet ID. Copy only that value, not the whole URL.

## 6. Share the spreadsheet with the service account

1. Return to the Google Cloud service account page and copy the service account email address.
2. Open your Google Sheets spreadsheet.
3. Click **Share**.
4. Paste the service account email address.
5. Give it **Editor** access because ReelWeave adds queue entries and updates processing status.
6. If Google offers to notify the service account, you can leave notification enabled or disabled; the permission is what matters.
7. Click **Send** or **Share** to apply the permission.

Do not share the spreadsheet publicly. Sharing it with the service account email is sufficient.

## 7. Configure the local project

In the cloned ReelWeave folder, create a directory named `credentials` and place the downloaded JSON key inside it with this exact filename:

```
credentials/google-service-account.json
```

Create a file named `.env` in the repository root:

```dotenv
GOOGLE_SHEET_ID=PASTE_YOUR_SPREADSHEET_ID_HERE
```

Replace the placeholder with the spreadsheet ID copied in step 5. Do not add the full URL.

The source code reads the service account from `credentials/google-service-account.json` and the ID from `GOOGLE_SHEET_ID`. Both paths are relative to the repository root. The `.gitignore` excludes `.env` and `credentials/`; keep those exclusions.

## 8. Test the connection

Activate the Python virtual environment and ensure the project dependencies are installed. From the repository root, run:

```bash
python -m src.sheets.google_sheets
```

A successful connection prints the spreadsheet and worksheet names and reports the number of pending items. If it fails:

- Check that the worksheet is named exactly `Content Queue`.
- Confirm the service account email has Editor access.
- Confirm `GOOGLE_SHEET_ID` is the ID, not the full URL.
- Confirm the JSON file path and filename are exact.
- Confirm the Google Sheets API is enabled in the project associated with the service account.

## 9. Configure GitHub Actions access

For cloud automation, add these two repository Actions secrets:

| Secret name | Value |
|---|---|
| `GOOGLE_SHEET_ID` | The spreadsheet ID (not the full URL) |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | The complete text contents of `google-service-account.json` |

In GitHub, open the repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**. Create each secret using the exact uppercase name shown above.

Both the topic-discovery workflow and the production workflow use these values. The workflow writes the service-account JSON to the expected credentials path during the run. Never commit the JSON file.

## 10. Add a queue item

After the header row, add a row for each item. Example:

| Content ID | Topic | Verified Facts | Source URL | Rights Evidence | Language | Status | Generated Script | Error | YouTube Video ID | YouTube URL |
|---|---|---|---|---|---|---|---|---|---|---|
| REEL001 | Example technology topic | Fact one. Fact two. | https://example.com/article | Use Pixabay Content License visuals. | English | PENDING | | | | |

Use a unique Content ID, concise source-backed facts, and set the status to `PENDING`. The pipeline uses the supplied facts as the basis for script generation. The label `Verified Facts` does not mean the software independently verifies every claim; you are responsible for checking the source and facts.

For automatic topic discovery, the discovery workflow itself adds candidate rows to this same worksheet.

## Security reminders

- Never commit service-account JSON keys or paste them into README files.
- Do not make the spreadsheet public to avoid sharing it with a service account.
- Give the service account access only to the queue spreadsheet.
- Rotate/revoke a key if it is exposed.
