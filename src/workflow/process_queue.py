import json
import os
import re

from src.sheets.google_sheets import (
    get_pending_rows,
    update_content_row,
    update_youtube_upload,
)
from src.ai.script_generator import generate_script
from src.audio.tts_generator import generate_audio
from src.video.render_reel import render_video
from src.video.storyboard import normalize_storyboard
from src.video.pixabay_media import download_pixabay_media, download_storyboard_media
from src.publishing.youtube_uploader import upload_reel


def is_youtube_upload_limit(error):
    message = str(error).lower()
    return (
        "uploadlimitexceeded" in message
        or "exceeded the number of videos" in message
    )


BOILERPLATE_MARKERS = (
    "posts from this topic will be added to your daily email digest",
    "subscribe to our newsletter",
    "sign up for our newsletter",
    "related stories",
    "you may also like",
    "cookie preferences",
    "accept all cookies",
    "share this article",
    "advertisement",
    "read more:",
)


def validate_verified_facts(facts):
    """Reject contaminated source facts instead of creating a misleading video."""
    contaminated = [
        fact for fact in facts
        if any(marker in fact.lower() for marker in BOILERPLATE_MARKERS)
    ]
    if contaminated:
        raise ValueError(
            "Verified Facts contain webpage boilerplate; clean the source facts "
            "before retrying this content."
        )


def process_pending_content():
    target_id = os.getenv("CONTENT_ID", "").strip()
    max_uploads = int(os.getenv("MAX_UPLOADS", "1"))
    generate_only = os.getenv("GENERATE_ONLY", "false").strip().lower() == "true"
    if max_uploads < 1:
        raise ValueError("MAX_UPLOADS must be at least 1.")

    pending_rows = get_pending_rows()
    if target_id:
        pending_rows = [
            row for row in pending_rows
            if str(row.get("Content ID", "")).strip() == target_id
        ]

    print(f"Matching pending/retryable items: {len(pending_rows)}")
    uploaded_count = 0
    failed_count = 0
    for index, row in enumerate(pending_rows):
        if uploaded_count >= max_uploads:
            print("Batch upload limit reached. Remaining rows were not processed.")
            break

        content_id = str(row.get("Content ID", "")).strip()
        topic = str(row.get("Topic", "")).strip()
        facts_text = str(row.get("Verified Facts", "")).strip()
        existing_video_id = str(row.get("YouTube Video ID", "")).strip()
        existing_video_url = str(row.get("YouTube URL", "")).strip()
        row_number = row["_row_number"]
        if existing_video_id or existing_video_url:
            print(f"SKIPPED {content_id}: YouTube reference already exists.")
            continue

        script_json = str(row.get("Generated Script", "") or "")
        upload_started = False
        print(f"\n{'=' * 50}")
        print(f"Processing: {content_id} - {topic}")
        print(f"{'=' * 50}")

        try:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", content_id):
                raise ValueError("Invalid or missing Content ID.")
            if not topic:
                raise ValueError("Topic is missing.")

            # Split on actual newlines and semicolons, not the letter 'n'.
            facts = [
                fact.strip()
                for fact in re.split(r"[\n;]+", facts_text)
                if fact.strip()
            ]
            if not facts:
                raise ValueError("No verified facts supplied.")
            validate_verified_facts(facts)

            update_content_row(
                row_number=row_number,
                status="IN_PROGRESS",
                generated_script=script_json,
                error="",
            )
            output_file = f"data/output/{content_id}_script.json"

            # Reuse a structurally valid saved script after downstream failures
            # (media, TTS, or rendering). The runner is ephemeral, so restore the
            # JSON file locally; regenerate only when the saved script is absent
            # or invalid. This avoids paying for another Ollama generation.
            if script_json:
                try:
                    result = json.loads(script_json)
                except (json.JSONDecodeError, TypeError):
                    result = None
                required = {
                    "title", "hook", "voiceover", "on_screen_text",
                    "caption", "hashtags", "fact_check_notes",
                }
                if not isinstance(result, dict) or not required.issubset(result):
                    script_json = ""
                else:
                    voiceover = result.get("voiceover", "")
                    if isinstance(voiceover, list):
                        voiceover = " ".join(str(part) for part in voiceover)
                    if not isinstance(voiceover, str) or not voiceover.strip():
                        script_json = ""
                    else:
                        result["voiceover"] = voiceover.strip()
                        result["visual_storyboard"] = normalize_storyboard(
                            result["voiceover"], result.get("visual_storyboard")
                        )
                        script_json = json.dumps(result, ensure_ascii=False, indent=2)
                        os.makedirs("data/output", exist_ok=True)
                        with open(output_file, "w", encoding="utf-8") as file:
                            file.write(script_json)
                        print("Reusing the existing script with a valid structure.")
            if not script_json:
                print("\n[1/5] Generating or regenerating script...")
                result = generate_script(
                    topic=topic, facts=facts, duration=60, output_file=output_file
                )
                script_json = json.dumps(result, ensure_ascii=False, indent=2)

            update_content_row(
                row_number=row_number,
                status="SCRIPT_GENERATED",
                generated_script=script_json,
                error="",
            )
            print("\n[2/5] Downloading Pixabay media...")
            storyboard = result.get("visual_storyboard", [])
            media = download_storyboard_media(content_id, storyboard) if storyboard else {"assets": []}
            if not media["assets"]:
                print("No scene assets found; using legacy topic-level media.")
                media = download_pixabay_media(content_id=content_id, query=topic)
            print(f"Downloaded {len(media['assets'])} contextual assets.")

            print("\n[3/5] Generating voiceover...")
            audio_file = generate_audio(script_file=output_file, content_id=content_id)
            update_content_row(
                row_number=row_number,
                status="AUDIO_GENERATED",
                generated_script=script_json,
                error="",
            )
            print(f"Voiceover generated: {audio_file}")

            print("\n[4/5] Rendering video...")
            video_file = render_video(content_id=content_id)
            print(f"Video rendered: {video_file}")
            if not video_file or not os.path.isfile(video_file):
                raise FileNotFoundError("Rendered video file is missing.")
            if os.path.getsize(video_file) == 0:
                raise ValueError("Rendered video file is empty.")

            if generate_only:
                update_content_row(row_number=row_number, status="VIDEO_GENERATED", generated_script=script_json, error="")
                print("\nGENERATE-ONLY MODE: saved video for artifact review; YouTube was not contacted.")
                print(f"Content ID: {content_id}")
                print(f"Video: {video_file}")
                continue

            print("\n[5/5] Uploading publicly to YouTube...")
            upload_started = True
            video_url = upload_reel(content_id=content_id, privacy="public")
            video_id = video_url.split("v=")[-1].split("&")[0]
            update_youtube_upload(
                row_number=row_number, video_id=video_id, video_url=video_url
            )
            uploaded_count += 1
            print("\nSUCCESS!")
            print(f"Content ID: {content_id}")
            print(f"YouTube URL: {video_url}")
            print("Google Sheets status: YOUTUBE_UPLOADED")

        except Exception as error:
            if upload_started and is_youtube_upload_limit(error):
                reason = (
                    "YouTube upload limit reached. Automatically retry on "
                    "the next scheduled publishing run. Original error: "
                    + str(error)
                )
                print("\nYOUTUBE UPLOAD LIMIT REACHED.")
                print("Stopping this batch to avoid wasting compute.")
                for waiting_row in pending_rows[index:]:
                    waiting_id = str(waiting_row.get("Content ID", "")).strip()
                    if waiting_row.get("YouTube Video ID") or waiting_row.get("YouTube URL"):
                        continue
                    waiting_script = (
                        script_json
                        if waiting_row["_row_number"] == row_number
                        else str(waiting_row.get("Generated Script", "") or "")
                    )
                    try:
                        update_content_row(
                            row_number=waiting_row["_row_number"],
                            status="WAITING_YOUTUBE_LIMIT",
                            generated_script=waiting_script,
                            error=reason,
                        )
                        print(f"WAITING_YOUTUBE_LIMIT: {waiting_id}")
                    except Exception as sheet_error:
                        print(f"Could not update {waiting_id}: {sheet_error}")
                break

            try:
                update_content_row(
                    row_number=row_number,
                    status="ERROR",
                    generated_script=script_json,
                    error=str(error),
                )
            except Exception as sheet_error:
                print(f"Could not update Google Sheets: {sheet_error}")
            failed_count += 1
            print(f"\nFAILED: {content_id}")
            print(f"Reason: {error}")

    print(f"\nCompleted. New public uploads: {uploaded_count}; failed items: {failed_count}")
    if failed_count:
        raise RuntimeError(f"{failed_count} queue item(s) failed. See the per-item errors above.")


if __name__ == "__main__":
    process_pending_content()
