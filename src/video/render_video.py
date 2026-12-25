"""Render vertical MP4s from narration, contextual media and configurable overlays."""
import argparse,json,re,subprocess
from pathlib import Path
from src.video.branding import build_subtitle_filter,build_tagline_filter,build_watermark_filter,load_branding_config
from src.video.storyboard import allocate_scene_durations
ROOT=Path(__file__).resolve().parents[2]; DEFAULT_BACKGROUND=ROOT/"data/input/default_background.mp4"
def get_duration(path):
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],capture_output=True,text=True,check=True); return float(r.stdout.strip())
def _stamp(seconds):
    ms=round(seconds*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000); return f"{h:02}:{m:02}:{s:02},{ms:03}"
def create_subtitles(text,duration,path):
    words=text.split()
    if not words: raise ValueError("Voiceover contains no words")
    chunks=[words[i:i+6] for i in range(0,len(words),6)]; current=0.; entries=[]
    for i,chunk in enumerate(chunks,1):
        end=duration if i==len(chunks) else current+duration*len(chunk)/len(words)
        entries.append(f"{i}\n{_stamp(current)} --> {_stamp(end)}\n{{\\an5}}{' '.join(chunk)}\n"); current=end
    path.write_text("\n".join(entries),encoding="utf-8")
def _storyboard_background(cid,scenes,duration):
    usable=[]
    for scene in scenes:
        rel=scene.get("file")
        if rel:
            p=ROOT/rel
            if p.exists() and p.stat().st_size: usable.append((scene,p))
    if not usable: return None
    durations=allocate_scene_durations([x[0] for x in usable],duration); work=ROOT/"data/temp"/f"{cid}_scenes"; work.mkdir(parents=True,exist_ok=True); concat=work/"concat.txt"; clips=[]
    try:
        for i,((scene,source),seconds) in enumerate(zip(usable,durations),1):
            clip=work/f"clip_{i:02d}.mp4"; args=(["-loop","1","-framerate","30","-i",str(source)] if source.suffix.lower() in {".jpg",".jpeg",".png",".webp"} else ["-stream_loop","-1","-i",str(source)])
            subprocess.run(["ffmpeg","-y"]+args+["-t",f"{seconds:.3f}","-vf","scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1","-an","-c:v","libx264","-preset","ultrafast","-crf","25","-pix_fmt","yuv420p",str(clip)],check=True); clips.append(clip)
        concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8"); montage=work/"storyboard_background.mp4"
        subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-an","-c:v","libx264","-preset","ultrafast","-crf","25","-pix_fmt","yuv420p","-movflags","+faststart",str(montage)],check=True); return montage
    finally:
        for p in clips: p.unlink(missing_ok=True)
        concat.unlink(missing_ok=True)
def render_video(content_id,background_file=None,script_file=None,audio_file=None,output_file=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]+",content_id): raise ValueError("Invalid content ID")
    def absolute(p):
        p=Path(p); return p if p.is_absolute() else ROOT/p
    script_file=absolute(script_file or f"data/output/{content_id}_script.json"); audio_file=absolute(audio_file or f"data/output/{content_id}_voice.wav"); output_file=absolute(output_file or f"data/output/{content_id}_final.mp4"); background_file=absolute(background_file or DEFAULT_BACKGROUND)
    if not script_file.exists() or not audio_file.exists(): raise FileNotFoundError("Script JSON and narration WAV must both exist.")
    script=json.loads(script_file.read_text(encoding="utf-8")); voice=script.get("voiceover","")
    if isinstance(voice,list): voice=" ".join(voice)
    if not isinstance(voice,str) or not voice.strip(): raise ValueError("Script has no usable voiceover.")
    duration=get_duration(audio_file); output_file.parent.mkdir(parents=True,exist_ok=True); subtitle=ROOT/"data/output"/f"{content_id}.srt"; create_subtitles(voice,duration,subtitle)
    media=ROOT/"data/input"/content_id; manifest_file=media/"media_manifest.json"; scene_bg=None
    if manifest_file.exists():
        manifest=json.loads(manifest_file.read_text(encoding="utf-8"))
        if manifest.get("scenes"): scene_bg=_storyboard_background(content_id,manifest["scenes"],duration)
    video=scene_bg or media/"video_1.mp4"; image=media/"image_1.jpg"; has_video=bool(scene_bg) or video.exists(); has_image=image.exists() and not scene_bg
    if not has_video and not has_image and not background_file.exists(): raise FileNotFoundError("No contextual assets or fallback background found.")
    branding=load_branding_config(); overlays=build_tagline_filter(branding)+build_watermark_filter(branding); sub=build_subtitle_filter(subtitle,branding); cmd=["ffmpeg","-y"]
    if has_video and has_image:
        half=duration/2; cmd += ["-stream_loop","-1","-i",str(video),"-loop","1","-framerate","30","-t",str(half),"-i",str(image),"-i",str(audio_file)]
        filters=f"[0:v]trim=duration={half},setpts=PTS-STARTPTS,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1[v0];[1:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,zoompan=z='min(zoom+0.0005,1.08)':d=1:s=720x1280:fps=30,trim=duration={half},setpts=PTS-STARTPTS,setsar=1[v1];[v0][v1]concat=n=2:v=1:a=0,{sub}{overlays}[base]"; audio_index=2
    else:
        selected=video if has_video else image if has_image else background_file
        if selected.suffix.lower() in {".jpg",".jpeg",".png",".webp"}:
            cmd += ["-loop","1","-framerate","30","-i",str(selected),"-i",str(audio_file)]; filters=f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,zoompan=z='min(zoom+0.0005,1.08)':d=1:s=720x1280:fps=30,{sub}{overlays}[base]"
        else:
            cmd += ["-stream_loop","-1","-i",str(selected),"-i",str(audio_file)]; filters=f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,setsar=1,{sub}{overlays}[base]"
        audio_index=1
    logo=branding.get("logo",{}); logo_file=absolute(logo.get("path","data/assets/logo.png"))
    if logo.get("enabled",False) and logo_file.exists():
        li=audio_index+1; cmd += ["-loop","1","-framerate","30","-i",str(logo_file)]
        filters += f";[{li}:v]scale={int(logo.get('width',112))}:-1,format=rgba,colorchannelmixer=aa={max(0,min(1,float(logo.get('opacity',.96))))}[logo];[base][logo]overlay=x=W-w-{int(logo.get('margin',22))}:y={int(logo.get('margin',22))}:shortest=1[vout]"; vmap="[vout]"
    else: vmap="[base]"
    cmd += ["-filter_complex",filters,"-map",vmap,"-map",f"{audio_index}:a:0","-t",str(duration),"-c:v","libx264","-preset","ultrafast","-crf","23","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(output_file)]
    subprocess.run(cmd,check=True); print(f"Rendered {output_file} ({duration:.2f}s)"); return output_file
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--content-id",required=True); a=p.parse_args(); render_video(a.content_id)
