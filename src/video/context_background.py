"""Generate simple animated fallback backgrounds with FFmpeg."""
import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data/input"
PALETTES = {
    "technology": ("#071426", "#164568", "#20d9ff"),
    "science": ("#10091f", "#48205c", "#b45cff"),
    "nature": ("#101820", "#34505a", "#00e6a0"),
    "general": ("#071426", "#164568", "#20d9ff"),
}


def generate_background(category, content_id, duration=20):
    if category not in PALETTES:
        raise ValueError(f"Unknown category: {category}")
    if not content_id.replace("_", "").replace("-", "").isalnum():
        raise ValueError("Invalid content ID")
    background, grid, accent = PALETTES[category]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / f"{content_id}_background.mp4"
    source = (
        f"color=c={background}:s=720x1280:r=30:d={duration},"
        f"drawgrid=width=80:height=80:thickness=1:color={grid}@0.4,"
        f"drawbox=x='mod(t*90,720)':y=0:w=3:h=ih:color={accent}@0.7:t=fill,"
        f"drawbox=x=0:y='mod(t*110,1280)':w=iw:h=2:color={accent}@0.4:t=fill"
    )
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", source, "-an",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "27",
                    "-pix_fmt", "yuv420p", str(output_file)], check=True)
    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--category", default="general", choices=PALETTES)
    parser.add_argument("--content-id", required=True)
    parser.add_argument("--duration", type=int, default=20)
    args = parser.parse_args()
    print(generate_background(args.category, args.content_id, args.duration))
