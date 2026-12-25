import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data/input"

VISUALS = {
    "ai": {
        "background": "#071426",
        "grid": "#164568",
        "accent": "#20d9ff",
        "description": "Artificial Intelligence",
    },
    "cybersecurity": {
        "background": "#10091f",
        "grid": "#48205c",
        "accent": "#b45cff",
        "description": "Cybersecurity",
    },
    "robotics": {
        "background": "#101820",
        "grid": "#34505a",
        "accent": "#00e6a0",
        "description": "Robotics",
    },
    "computer": {
        "background": "#101525",
        "grid": "#263e72",
        "accent": "#5c91ff",
        "description": "Computer Technology",
    },
    "general": {
        "background": "#071426",
        "grid": "#164568",
        "accent": "#20d9ff",
        "description": "General Technology",
    },
}


def generate_background(category, content_id, duration=20):

    if category not in VISUALS:
        raise ValueError(f"Unknown visual category: {category}")

    visual = VISUALS[category]

    if not content_id.replace("_", "").replace("-", "").isalnum():
        raise ValueError("Invalid Content ID")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / f"{content_id}_background.mp4"

    background = visual["background"]
    grid = visual["grid"]
    accent = visual["accent"]

    filter_complex = (
        f"color=c={background}:s=720x1280:r=30:d={duration},"
        f"drawgrid=width=80:height=80:thickness=1:color={grid}@0.4,"
        f"drawbox=x='mod(t*90,720)':y=0:w=3:h=ih:"
        f"color={accent}@0.7:t=fill,"
        f"drawbox=x=0:y='mod(t*110,1280)':w=iw:h=2:"
        f"color={accent}@0.4:t=fill"
    )

    command = [
        "ffmpeg",
        "-y",
        "-f", "lavfi",
        "-i", filter_complex,
        "-an",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "27",
        "-pix_fmt", "yuv420p",
        str(output_file),
    ]

    subprocess.run(command, check=True)

    print(f"\nBackground generated successfully!")
    print(f"Category: {visual['description']}")
    print(f"Output: {output_file}")

    return output_file


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--category",
        required=True,
        choices=VISUALS.keys(),
    )

    parser.add_argument(
        "--content-id",
        required=True,
    )

    parser.add_argument(
        "--duration",
        type=int,
        default=20,
    )

    args = parser.parse_args()

    generate_background(
        category=args.category,
        content_id=args.content_id,
        duration=args.duration,
    )
