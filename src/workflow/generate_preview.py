"""Build a local preview from one item in the CSV queue."""
import argparse,json
from pathlib import Path
from src.ai.script_generator import generate_script
from src.audio.tts_generator import generate_audio
from src.media.pixabay_media import download_storyboard_media,download_pixabay_media
from src.queue.csv_queue import load_pending_items
from src.video.render_video import render_video
ROOT=Path(__file__).resolve().parents[2]
def run_item(item):
    cid=item["content_id"]; script_path=ROOT/"data/output"/f"{cid}_script.json"
    script=generate_script(item["topic"],item["facts"],output_file=script_path)
    scenes=script.get("visual_storyboard",[]); media=download_storyboard_media(cid,scenes) if scenes else {"assets":[]}
    if not media["assets"]: media=download_pixabay_media(cid,item["topic"])
    audio=generate_audio(script_path,cid); video=render_video(cid,script_file=script_path,audio_file=audio)
    return {"content_id":cid,"script":str(script_path),"audio":str(audio),"video":str(video)}
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--content-id"); args=parser.parse_args()
    items=load_pending_items()
    if args.content_id: items=[x for x in items if x["content_id"]==args.content_id]
    if not items: print("No matching pending queue items."); return
    for item in items: print(json.dumps(run_item(item),indent=2))
if __name__=="__main__": main()
