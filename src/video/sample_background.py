import subprocess
from pathlib import Path

OUTPUT = Path("data/input/sample_tech_background.mp4")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

command = [
    "ffmpeg",
    "-y",
    "-f", "lavfi",
    "-i",
    (
        "color=c=#071426:s=720x1280:r=30:d=20,"
        "drawgrid=width=80:height=80:thickness=1:color=#164568@0.35,"
        "drawbox=x='mod(t*90,720)':y=0:w=3:h=ih:"
        "color=#20d9ff@0.65:t=fill,"
        "drawbox=x=0:y='mod(t*110,1280)':w=iw:h=2:"
        "color=#168cff@0.45:t=fill"
    ),
    "-an",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "27",
    "-pix_fmt", "yuv420p",
    str(OUTPUT),
]

subprocess.run(command, check=True)

print(f"\nBackground generated successfully: {OUTPUT}")
