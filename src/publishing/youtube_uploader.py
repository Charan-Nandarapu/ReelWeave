import argparse
import json
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parents[2]
TOKEN_FILE = ROOT / "credentials/youtube-token.json"


def upload_reel(content_id, privacy="private"):
    if privacy not in {"private", "unlisted", "public"}:
        raise ValueError("Invalid privacy setting.")

    video_file = ROOT / f"data/output/{content_id}_final.mp4"
    script_file = ROOT / f"data/output/{content_id}_script.json"

    if not video_file.exists() or not script_file.exists():
        raise FileNotFoundError("Reel video or script not found.")

    script = json.loads(script_file.read_text(encoding="utf-8"))

    title = str(script.get("title", content_id))[:100]
    caption = str(script.get("caption", ""))
    hashtags = script.get("hashtags", [])

    description = caption + "\n\n" + " ".join(hashtags) + "\n#Shorts"

    credentials = Credentials.from_authorized_user_file(str(TOKEN_FILE))

    youtube = build("youtube", "v3", credentials=credentials)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "28",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(video_file),
        mimetype="video/mp4",
        resumable=True,
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
        notifySubscribers=False,
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    video_url = f"https://www.youtube.com/watch?v={video_id}"

    print("\nYouTube upload successful!")
    print(f"Content ID: {content_id}")
    print(f"Video ID: {video_id}")
    print(f"Privacy: {privacy}")
    print(f"URL: {video_url}")

    return video_url


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", required=True)
    parser.add_argument("--privacy", default="private")
    args = parser.parse_args()

    upload_reel(args.content_id, args.privacy)
