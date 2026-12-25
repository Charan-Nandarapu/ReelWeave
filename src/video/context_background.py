"""Generate animated fallback backgrounds with FFmpeg."""
import argparse,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUTPUT_DIR=ROOT/"data/input"
PALETTES={"technology":("#071426","#164568","#20d9ff"),"science":("#10091f","#48205c","#b45cff"),"nature":("#101820","#34505a","#00e6a0"),"general":("#071426","#164568","#20d9ff")}
def generate_background(category,content_id,duration=20):
    if category not in PALETTES: raise ValueError(f"Unknown category: {category}")
    if not content_id.replace("_","").replace("-","").isalnum(): raise ValueError("Invalid content ID")
    bg,grid,accent=PALETTES[category]; OUTPUT_DIR.mkdir(parents=True,exist_ok=True); out=OUTPUT_DIR/f"{content_id}_background.mp4"
    source=f"color=c={bg}:s=720x1280:r=30:d={duration},drawgrid=width=80:height=80:thickness=1:color={grid}@0.4,drawbox=x='mod(t*90,720)':y=0:w=3:h=ih:color={accent}@0.7:t=fill,drawbox=x=0:y='mod(t*110,1280)':w=iw:h=2:color={accent}@0.4:t=fill"
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i",source,"-an","-c:v","libx264","-preset","ultrafast","-crf","27","-pix_fmt","yuv420p",str(out)],check=True); return out
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--category",default="general",choices=PALETTES); p.add_argument("--content-id",required=True); p.add_argument("--duration",type=int,default=20); a=p.parse_args()
    print(generate_background(a.category,a.content_id,a.duration))
