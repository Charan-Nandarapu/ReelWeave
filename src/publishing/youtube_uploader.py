"""Optional YouTube Data API v3 upload adapter. Defaults to private visibility."""
import argparse
import json
import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parents[2]
TOKEN_FILE = ROOT / os.getenv("YOUTUBE_TOKEN_FILE", "credentials/youtube-token.json")


def upload_video(content_id, privacy=None):
    privacy = privacy or os.getenv("YOUTUBE_PRIVACY", "private")
    if privacy not in {"private", "unlisted", "public"}:
        raise ValueError("YOUTUBE_PRIVACY must be private, unlisted, or public.")
    video_file = ROOT / "data/output" / f"{content_id}_final.mp4"
    script_file = ROOT / "data/output" / f"{content_id}_script.json"
    if not video_file.exists() or not script_file.exists() or not TOKEN_FILE.exists():
        raise FileNotFoundError("Video, script, or YouTube token is missing.")
    script = json.loads(script_file.read_text(encoding="utf-8"))
    description = str(script.get("caption", "")) + "\n\n" + " ".join(script.get("hashtags", []))
    credentials = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    youtube = build("youtube", "v3", credentials=credentials)
    body = {
        "snippet": {"title": str(script.get("title", content_id))[:100], "description": description[:5000], "categoryId": os.getenv("YOUTUBE_CATEGORY_ID", "28")},
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    request = youtube.videos().insert(
        part="snippet,status", body=body,
        media_body=MediaFileUpload(str(video_file), mimetype="video/mp4", resumable=True),
        notifySubscribers=False,
    )
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")
    video_id = response["id"]
    return f"https://www.youtube.com/watch?v={video_id}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", required=True)
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default=None)
    args = parser.parse_args()
    print(upload_video(args.content_id, args.privacy))
