"""Render vertical videos from narration, a scene media manifest, and branding."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from src.video.branding import build_subtitle_filter, build_tagline_filter, build_watermark_filter, load_branding_config
from src.video.storyboard import allocate_scene_durations

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BACKGROUND = ROOT / "data/input/default_background.mp4"


def get_duration(audio_file):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "default=noprint_wrappers=1:nokey=1", str(audio_file)],
                            capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def _timestamp(seconds):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def create_subtitles(text, duration, subtitle_file):
    words = text.split()
    if not words:
        raise ValueError("Voiceover contains no words")
    chunks = [words[i:i + 6] for i in range(6, len(words) + 6, 6)]
    chunks.insert(0, words[:6])
    chunks = [chunk for chunk in chunks if chunk]
    current, entries = 0.0, []
    for index, chunk in enumerate(chunks, 1):
        end = duration if index == len(chunks) else current + duration * len(chunk) / len(words)
        entries.append(f"{index}\n{_timestamp(current)} --> {_timestamp(end)}\n{{\\an5}}{' '.join(chunk)}\n")
        current = end
    subtitle_file.write_text("\n".join(entries), encoding="utf-8")


def _build_storyboard_background(content_id, scenes, duration):
    usable = []
    for scene in scenes:
        relative = scene.get("file")
        if relative:
            path = ROOT / relative
            if path.exists() and path.stat().st_size:
                usable.append((scene, path))
    if not usable:
        return None
    durations = allocate_scene_durations([item[0] for item in usable], duration)
    work_dir = ROOT / "data/temp" / f"{content_id}_scenes"
    work_dir.mkdir(parents=True, exist_ok=True)
    concat_file = work_dir / "concat.txt"
    clips = []
    try:
        for index, ((_, source), seconds) in enumerate(zip(usable, durations), 1):
            clip = work_dir / f"clip_{index:02d}.mp4"
            input_args = (["-loop", "1", "-framerate", "30", "-i", str(source)]
                          if source.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
                          else ["-stream_loop", "-1", "-i", str(source)])
            subprocess.run(["ffmpeg", "-y"] + input_args + ["-t", f"{seconds:.3f}",
                "-vf", "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1",
                "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "25",
                "-pix_fmt", "yuv420p", str(clip)], check=True)
            clips.append(clip)
        concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
        montage = work_dir / "storyboard_background.mp4"
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                        "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "25",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(montage)], check=True)
        return montage
    finally:
        for clip in clips:
            clip.unlink(missing_ok=True)
        concat_file.unlink(missing_ok=True)


def render_video(content_id, background_file=None, script_file=None, audio_file=None, output_file=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", content_id):
        raise ValueError("Invalid content ID")
    script_file = Path(script_file or ROOT / f"data/output/{content_id}_script.json")
    audio_file = Path(audio_file or ROOT / f"data/output/{content_id}_voice.wav")
    output_file = Path(output_file or ROOT / f"data/output/{content_id}_final.mp4")
    background_file = Path(background_file or DEFAULT_BACKGROUND)
    def absolute(path):
        return path if path.is_absolute() else ROOT / path
    script_file, audio_file, output_file, background_file = map(absolute, (script_file, audio_file, output_file, background_file))
    output_file.parent.mkdir(parents=True, exist_ok=True)
    if not script_file.exists() or not audio_file.exists():
        raise FileNotFoundError("Script JSON and narration WAV must both exist.")
    script = json.loads(script_file.read_text(encoding="utf-8"))
    voiceover = script.get("voiceover", "")
    if isinstance(voiceover, list):
        voiceover = " ".join(voiceover)
    if not isinstance(voiceover, str) or not voiceover.strip():
        raise ValueError("Script has no usable voiceover.")
    duration = get_duration(audio_file)
    subtitle_file = ROOT / "data/output" / f"{content_id}.srt"
    create_subtitles(voiceover, duration, subtitle_file)

    media_dir = ROOT / "data/input" / content_id
    manifest_file = media_dir / "media_manifest.json"
    scene_background = None
    if manifest_file.exists():
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        if manifest.get("scenes"):
            scene_background = _build_storyboard_background(content_id, manifest["scenes"], duration)
    video_asset = media_dir / "video_1.mp4"
    image_asset = media_dir / "image_1.jpg"
    if scene_background:
        video_asset, image_asset = scene_background, ROOT / "missing-image"
    has_video, has_image = video_asset.exists(), image_asset.exists()
    if not has_video and not has_image and not background_file.exists():
        raise FileNotFoundError("No contextual assets or fallback background found.")

    branding = load_branding_config()
    overlays = build_tagline_filter(branding) + build_watermark_filter(branding)
    subtitle_filter = build_subtitle_filter(subtitle_file, branding)
    command = ["ffmpeg", "-y"]
    if has_video and has_image:
        scene_duration = duration / 2
        command += ["-stream_loop", "-1", "-i", str(video_asset),
                    "-loop", "1", "-framerate", "30", "-t", str(scene_duration), "-i", str(image_asset),
                    "-i", str(audio_file)]
        filters = (f"[0:v]trim=duration={scene_duration},setpts=PTS-STARTPTS,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1[v0];"
                   f"[1:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,zoompan=z='min(zoom+0.0005,1.08)':d=1:s=720x1280:fps=30,trim=duration={scene_duration},setpts=PTS-STARTPTS,setsar=1[v1];"
                   f"[v0][v1]concat=n=2:v=1:a=0,{subtitle_filter}{overlays}[base]")
        audio_index = 2
    else:
        selected = video_asset if has_video else image_asset if has_image else background_file
        if selected.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            command += ["-loop", "1", "-framerate", "30", "-i", str(selected), "-i", str(audio_file)]
            filters = f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,zoompan=z='min(zoom+0.0005,1.08)':d=1:s=720x1280:fps=30,{subtitle_filter}{overlays}[base]"
        else:
            command += ["-stream_loop", "-1", "-i", str(selected), "-i", str(audio_file)]
            filters = f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1,{subtitle_filter}{overlays}[base]"
        audio_index = 1

    logo_cfg = branding.get("logo", {})
    logo_file = absolute(Path(logo_cfg.get("path", "data/assets/logo.png")))
    if logo_cfg.get("enabled", False) and logo_file.exists():
        logo_index = audio_index + 1
        command += ["-loop", "1", "-framerate", "30", "-i", str(logo_file)]
        filters += (f";[{logo_index}:v]scale={int(logo_cfg.get('width',112))}:-1,format=rgba,"
                    f"colorchannelmixer=aa={max(0,min(1,float(logo_cfg.get('opacity',.96))))}[logo];"
                    f"[base][logo]overlay=x=W-w-{int(logo_cfg.get('margin',22))}:y={int(logo_cfg.get('margin',22))}:shortest=1[vout]")
        video_map = "[vout]"
    else:
        video_map = "[base]"

    command += ["-filter_complex", filters, "-map", video_map, "-map", f"{audio_index}:a:0",
                "-t", str(duration), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                "-movflags", "+faststart", str(output_file)]
    subprocess.run(command, check=True)
    print(f"Rendered video: {output_file} ({duration:.2f}s)")
    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", required=True)
    args = parser.parse_args()
    render_video(args.content_id)
