import argparse
import json
import re
import subprocess
from pathlib import Path

from src.video.storyboard import allocate_scene_durations

from src.video.branding import (
    build_subtitle_filter,
    build_tagline_filter,
    build_watermark_filter,
    load_branding_config,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BACKGROUND = ROOT / "data/input/sample_tech_background.mp4"


def get_duration(audio_file):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(audio_file)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3600000)
    minutes, milliseconds = divmod(milliseconds, 60000)
    seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def create_subtitles(text, duration, subtitle_file):
    words = text.split()
    if not words:
        raise ValueError("Voiceover contains no words")
    chunks = [words[i:i + 6] for i in range(0, len(words), 6)]
    current_time = 0.0
    entries = []
    for index, chunk in enumerate(chunks, start=1):
        start = current_time
        chunk_duration = duration * len(chunk) / len(words)
        end = duration if index == len(chunks) else current_time + chunk_duration
        entries.append(
            f"{index}\n{timestamp(start)} --> {timestamp(end)}\n"
            f"{{\\an5}}{' '.join(chunk)}\n"
        )
        current_time = end
    subtitle_file.write_text("\n".join(entries), encoding="utf-8")


def _build_storyboard_background(content_id, scenes, duration):
    usable = []
    for scene in scenes:
        relative = scene.get('file')
        if relative:
            path = ROOT / relative
            if path.exists() and path.stat().st_size:
                usable.append((scene, path))
    if not usable:
        return None
    durations = allocate_scene_durations([item[0] for item in usable], duration)
    work_dir = ROOT / 'data/temp' / (content_id + '_scenes')
    work_dir.mkdir(parents=True, exist_ok=True)
    concat_file = work_dir / 'concat.txt'
    clips = []
    try:
        for index, ((scene, source), seconds) in enumerate(zip(usable, durations), 1):
            clip = work_dir / ('clip_%02d.mp4' % index)
            args = (['-loop', '1', '-framerate', '30', '-i', str(source)] if source.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp'} else ['-stream_loop', '-1', '-i', str(source)])
            subprocess.run(['ffmpeg', '-y'] + args + ['-t', '%.3f' % seconds, '-vf', 'scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '25', '-pix_fmt', 'yuv420p', str(clip)], check=True)
            clips.append(clip)
        concat_file.write_text(''.join("file '%s'\n" % p.as_posix() for p in clips), encoding='utf-8')
        montage = work_dir / 'storyboard_background.mp4'
        subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', str(concat_file), '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '25', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(montage)], check=True)
        print('Created %d narration-matched visual scenes.' % len(clips))
        return montage
    finally:
        for clip in clips: clip.unlink(missing_ok=True)
        concat_file.unlink(missing_ok=True)

def render_video(content_id, background_file=None, script_file=None,
                 audio_file=None, output_file=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", content_id):
        raise ValueError("Invalid Content ID")

    script_file = Path(script_file or ROOT / f"data/output/{content_id}_script.json")
    audio_file = Path(audio_file or ROOT / f"data/output/{content_id}_voice.wav")
    output_file = Path(output_file or ROOT / f"data/output/{content_id}_final.mp4")
    media_dir = ROOT / "data/input" / content_id
    video_file = media_dir / "video_1.mp4"
    image_file = media_dir / "image_1.jpg"
    background_file = Path(background_file or DEFAULT_BACKGROUND)

    def absolute(path):
        return path if path.is_absolute() else ROOT / path

    script_file, audio_file, output_file, background_file = map(
        absolute, (script_file, audio_file, output_file, background_file)
    )
    subtitle_file = ROOT / f"data/output/{content_id}.srt"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    for file in (script_file, audio_file):
        if not file.exists():
            raise FileNotFoundError(f"Required file not found: {file}")

    script = json.loads(script_file.read_text(encoding="utf-8"))
    voiceover = script.get("voiceover", "")
    if isinstance(voiceover, list):
        voiceover = " ".join(voiceover)
    if not isinstance(voiceover, str) or not voiceover.strip():
        raise ValueError("Invalid or empty voiceover")

    duration = get_duration(audio_file)
    create_subtitles(voiceover, duration, subtitle_file)

    manifest_file = media_dir / 'media_manifest.json'
    storyboard_background = None
    if manifest_file.exists():
        manifest = json.loads(manifest_file.read_text(encoding='utf-8'))
        if manifest.get('scenes'):
            storyboard_background = _build_storyboard_background(content_id, manifest['scenes'], duration)
    if storyboard_background:
        video_file = storyboard_background
        has_video, has_image = True, False
    else:
        has_video, has_image = video_file.exists(), image_file.exists()
    branding = load_branding_config()
    subtitle_filter = build_subtitle_filter(subtitle_file, branding)
    text_branding = build_tagline_filter(branding) + build_watermark_filter(branding)

    logo_cfg = branding.get("logo", {})
    logo_file = absolute(Path(logo_cfg.get("path", "data/assets/nextbyte_mascot_overlay.png")))
    use_logo = bool(logo_cfg.get("enabled", True)) and logo_file.exists()

    command = ["ffmpeg", "-y"]
    if has_video and has_image:
        scene_duration = duration / 2
        command += [
            "-stream_loop", "-1", "-i", str(video_file),
            "-loop", "1", "-framerate", "30", "-t", str(scene_duration), "-i", str(image_file),
            "-i", str(audio_file),
        ]
        base_filters = (
            f"[0:v]trim=duration={scene_duration},setpts=PTS-STARTPTS,"
            "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1[v0];"
            f"[1:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
            "zoompan=z='min(zoom+0.0005,1.08)':d=1:s=720x1280:fps=30,"
            f"trim=duration={scene_duration},setpts=PTS-STARTPTS,setsar=1[v1];"
            f"[v0][v1]concat=n=2:v=1:a=0,{subtitle_filter}{text_branding}[base]"
        )
        audio_index = 2
        print("Using contextual video and image scenes.")
    elif has_video:
        command += ["-stream_loop", "-1", "-i", str(video_file), "-i", str(audio_file)]
        base_filters = (
            "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
            f"fps=30,setsar=1,{subtitle_filter}{text_branding}[base]"
        )
        audio_index = 1
        print("Using contextual video footage.")
    elif has_image:
        command += ["-loop", "1", "-framerate", "30", "-i", str(image_file), "-i", str(audio_file)]
        base_filters = (
            "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
            "zoompan=z='min(zoom+0.0005,1.08)':d=1:s=720x1280:fps=30,"
            f"{subtitle_filter}{text_branding}[base]"
        )
        audio_index = 1
        print("Using contextual image with animated zoom.")
    else:
        if not background_file.exists():
            raise FileNotFoundError("No contextual media or fallback background found.")
        command += ["-stream_loop", "-1", "-i", str(background_file), "-i", str(audio_file)]
        base_filters = (
            "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
            f"fps=30,setsar=1,{subtitle_filter}{text_branding}[base]"
        )
        audio_index = 1
        print("No contextual media found. Using fallback background.")

    if use_logo:
        logo_index = audio_index + 1
        logo_width = max(48, int(logo_cfg.get("width", 112)))
        margin = max(0, int(logo_cfg.get("margin", 22)))
        opacity = max(0.0, min(1.0, float(logo_cfg.get("opacity", 0.96))))
        command += ["-loop", "1", "-framerate", "30", "-i", str(logo_file)]
        filters = (
            f"{base_filters};[{logo_index}:v]scale={logo_width}:-1,format=rgba,"
            f"colorchannelmixer=aa={opacity}[brandlogo];"
            f"[base][brandlogo]overlay=x=W-w-{margin}:y={margin}:shortest=1[vout]"
        )
        video_map = "[vout]"
        print(f"Applying NextByte mascot logo from {logo_file}.")
    else:
        filters = base_filters
        video_map = "[base]"
        print("NextByte mascot asset unavailable; retaining text branding.")

    command += [
        "-filter_complex", filters,
        "-map", video_map,
        "-map", f"{audio_index}:a:0",
        "-t", str(duration),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(output_file),
    ]
    subprocess.run(command, check=True)
    print("\nReel generated successfully!")
    print(f"Content ID: {content_id}")
    print(f"Video: {output_file}")
    print(f"Duration: {duration:.2f} seconds")
    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", default="REEL001")
    args = parser.parse_args()
    render_video(args.content_id)
