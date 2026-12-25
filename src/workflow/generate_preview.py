"""Generate a local preview video from one CSV queue item."""
import argparse
import json
from pathlib import Path

from src.ai.script_generator import generate_script
from src.audio.tts_generator import generate_audio
from src.media.pixabay_media import download_storyboard_media, download_pixabay_media
from src.queue.csv_queue import load_pending_items
from src.video.render_video import render_video

ROOT = Path(__file__).resolve().parents[2]


def run_item(item):
    content_id = item["content_id"]
    script_path = ROOT / "data/output" / f"{content_id}_script.json"
    script = generate_script(item["topic"], item["facts"], output_file=script_path)
    scenes = script.get("visual_storyboard", [])
    manifest = download_storyboard_media(content_id, scenes) if scenes else {"assets": []}
    if not manifest["assets"]:
        manifest = download_pixabay_media(content_id, item["topic"])
    audio_path = generate_audio(script_path, content_id)
    video_path = render_video(content_id, script_file=script_path, audio_file=audio_path)
    return {"content_id": content_id, "script": str(script_path), "audio": str(audio_path), "video": str(video_path)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", help="Process only this content ID")
    args = parser.parse_args()
    items = load_pending_items()
    if args.content_id:
        items = [item for item in items if item["content_id"] == args.content_id]
    if not items:
        print("No matching pending queue items.")
        return
    for item in items:
        result = run_item(item)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
