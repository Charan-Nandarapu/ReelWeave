import os
from pathlib import Path

import gspread
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

CREDENTIALS_FILE = PROJECT_ROOT / "credentials" / "google-service-account.json"
SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
WORKSHEET_NAME = "Content Queue"


def connect_to_sheet():
    if not SHEET_ID:
        raise ValueError("GOOGLE_SHEET_ID is missing from .env")
    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError("Google service account credentials not found")
    client = gspread.service_account(filename=str(CREDENTIALS_FILE))
    spreadsheet = client.open_by_key(SHEET_ID)
    return spreadsheet.worksheet(WORKSHEET_NAME)


def _is_retryable_error(error_text):
    """Only automatically retry transient infrastructure/provider failures."""
    text = str(error_text or "").lower()
    markers = (
        "http 429",
        "http 500",
        "http 502",
        "http 503",
        "http 504",
        "500 server error",
        "502 server error",
        "503 server error",
        "504 server error",
        "read timed out",
        "connection timed out",
        "connection refused",
        "connection reset",
        "ollama request failed",
        "pixabay request failed",
        "media download failed: http 429",
        "search query must contain 1-100 characters",
        "torch.jit",
        "script not found",
        "ffmpeg",
        "concat.txt",
        "error opening input",
        "returned non-zero exit status",
        "rendering video",
    )
    return any(marker in text for marker in markers)


def get_pending_rows():
    worksheet = connect_to_sheet()
    values = worksheet.get_all_values()
    if not values:
        return []

    headers = values[0]
    pending = []
    for row_number, row_values in enumerate(values[1:], start=2):
        record = {
            header.strip(): row_values[index] if index < len(row_values) else ""
            for index, header in enumerate(headers)
            if header.strip()
        }
        status = str(record.get("Status", "")).strip().upper()
        error_text = str(record.get("Error", "")).strip()
        retryable_error = status == "ERROR" and _is_retryable_error(error_text)

        if status in {"PENDING", "WAITING_YOUTUBE_LIMIT"} or retryable_error:
            record["_row_number"] = row_number
            pending.append(record)
    return pending


def update_content_row(row_number, status, generated_script="", error=""):
    worksheet = connect_to_sheet()
    worksheet.update(
        values=[[status, generated_script, error]],
        range_name=f"G{row_number}:I{row_number}",
    )


def update_youtube_upload(row_number, video_id, video_url):
    worksheet = connect_to_sheet()
    worksheet.update(values=[["YOUTUBE_UPLOADED"]], range_name=f"G{row_number}")
    worksheet.update(values=[[video_id, video_url]], range_name=f"J{row_number}:K{row_number}")


if __name__ == "__main__":
    worksheet = connect_to_sheet()
    print("Google Sheets connection successful!")
    print(f"Spreadsheet: {worksheet.spreadsheet.title}")
    print(f"Worksheet: {worksheet.title}")
    pending_rows = get_pending_rows()
    print(f"\nPending content: {len(pending_rows)}")
    for row in pending_rows:
        print(
            f"ID: {row.get('Content ID')} | "
            f"Topic: {row.get('Topic')} | "
            f"Row: {row.get('_row_number')}"
        )
