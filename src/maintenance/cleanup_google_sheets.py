"""Daily retention cleanup for the AI Reels Google Sheets content queue."""

from datetime import datetime, timedelta, timezone

from src.sheets.google_sheets import connect_to_sheet


RETENTION_DAYS = 30
CREATED_AT_HEADER = "Created At"


def _parse_timestamp(value):
    """Parse an ISO timestamp (or date) and return an aware UTC datetime."""
    value = str(value or "").strip()
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _ensure_created_at_column(worksheet, headers):
    """Add the tracking column without changing existing queue columns."""
    matches = [
        index for index, header in enumerate(headers, start=1)
        if header.strip().casefold() == CREATED_AT_HEADER.casefold()
    ]
    if matches:
        return matches[0]

    column_number = len(headers) + 1
    if column_number > worksheet.col_count:
        worksheet.add_cols(column_number - worksheet.col_count)

    worksheet.update_cell(1, column_number, CREATED_AT_HEADER)
    print(f"Added '{CREATED_AT_HEADER}' tracking column at column {column_number}.")
    return column_number


def cleanup_expired_rows(now=None):
    """Timestamp untracked rows and delete rows older than the retention window."""
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    now = now.astimezone(timezone.utc)
    cutoff = now - timedelta(days=RETENTION_DAYS)
    timestamp = now.isoformat(timespec="seconds")

    worksheet = connect_to_sheet()
    values = worksheet.get_all_values()
    if not values:
        raise RuntimeError("Google Sheet is empty; refusing to run retention cleanup.")

    headers = [str(value).strip() for value in values[0]]
    created_at_column = _ensure_created_at_column(worksheet, headers)

    # Re-read after adding the header so the row data matches the new layout.
    values = worksheet.get_all_values()
    created_at_index = created_at_column - 1

    rows_to_stamp = []
    expired_rows = []
    for row_number, row in enumerate(values[1:], start=2):
        created_value = row[created_at_index] if created_at_index < len(row) else ""
        created_at = _parse_timestamp(created_value)

        if not str(created_value).strip():
            # Existing rows without historical dates are retained and begin
            # their 30-day retention window on their first maintenance run.
            rows_to_stamp.append(row_number)
            continue

        if created_at is None:
            print(
                f"WARNING: Row {row_number} has an invalid Created At value "
                f"({created_value!r}); keeping it for manual review."
            )
            continue

        if created_at < cutoff:
            expired_rows.append(row_number)

    if rows_to_stamp:
        worksheet.batch_update([
            {
                "range": f"{_column_letter(created_at_column)}{row_number}",
                "values": [[timestamp]],
            }
            for row_number in rows_to_stamp
        ])
        print(f"Initialized Created At for {len(rows_to_stamp)} row(s).")

    # Delete contiguous groups from the bottom upwards so row indexes remain valid.
    groups = []
    for row_number in expired_rows:
        if not groups or row_number != groups[-1][-1] + 1:
            groups.append([row_number])
        else:
            groups[-1].append(row_number)

    for group in reversed(groups):
        worksheet.delete_rows(group[0], group[-1])

    print("Google Sheets retention cleanup complete.")
    print(f"Retention window: {RETENTION_DAYS} days")
    print(f"Cutoff (UTC): {cutoff.isoformat(timespec='seconds')}")
    print(f"Rows checked: {max(len(values) - 1, 0)}")
    print(f"Rows initialized with Created At: {len(rows_to_stamp)}")
    print(f"Expired rows deleted: {len(expired_rows)}")
    print(
        f"Rows kept (including invalid dates): "
        f"{max(len(values) - 1 - len(expired_rows), 0)}"
    )


def _column_letter(column_number):
    """Convert a 1-based column number to its spreadsheet letter."""
    result = ""
    while column_number:
        column_number, remainder = divmod(column_number - 1, 26)
        result = chr(65 + remainder) + result
    return result


if __name__ == "__main__":
    cleanup_expired_rows()
