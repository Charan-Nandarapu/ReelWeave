from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT = Path(__file__).resolve().parents[2]
TOKEN_FILE = ROOT / "credentials/youtube-token.json"

credentials = Credentials.from_authorized_user_file(str(TOKEN_FILE))

youtube = build("youtube", "v3", credentials=credentials)

response = youtube.channels().list(
    part="snippet",
    mine=True
).execute()

channels = response.get("items", [])

if not channels:
    raise RuntimeError("No YouTube channel found for this account.")

for channel in channels:
    print("\nYouTube connection successful!")
    print("Channel:", channel["snippet"]["title"])
    print("Channel ID:", channel["id"])
    print("No video uploaded.")
