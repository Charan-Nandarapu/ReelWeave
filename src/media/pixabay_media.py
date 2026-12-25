"""Narration-scene-aware media retrieval from Pixabay."""
import hashlib,json,os,random,re,time
from pathlib import Path
from urllib.parse import urlparse
import requests
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[2]; load_dotenv(ROOT/".env")
IMAGE_API="https://pixabay.com/api/"; VIDEO_API="https://pixabay.com/api/videos/"
CACHE_DIR=ROOT/"data/temp/pixabay_cache"; MAX_DOWNLOAD_BYTES=80*1024*1024; CACHE_SECONDS=86400; MAX_ATTEMPTS=5

def normalize_search_query(query):
    value=" ".join(re.sub(r"[^\w\s-]"," ",str(query or "")).split())
    if len(value)>100:
        cut=value[:100].rstrip(); boundary=cut.rfind(" "); value=cut[:boundary].strip() if boundary>0 else cut
    if not value: raise ValueError("A non-empty media query is required.")
    return value

def request_with_backoff(url,params=None,stream=False,timeout=60):
    last=None
    for attempt in range(MAX_ATTEMPTS):
        try:
            r=requests.get(url,params=params,stream=stream,timeout=timeout)
            if r.status_code==429 or r.status_code in {500,502,503,504}:
                status=r.status_code; retry=r.headers.get("Retry-After"); r.close()
                if attempt==MAX_ATTEMPTS-1: raise RuntimeError(f"Pixabay HTTP {status} after retries")
                try: delay=float(retry) if retry else min(60,5*2**attempt)
                except ValueError: delay=min(60,5*2**attempt)
                time.sleep(min(120,max(1,delay))+random.uniform(0,1.5)); continue
            r.raise_for_status(); return r
        except (requests.Timeout,requests.ConnectionError) as e:
            last=e
            if attempt<MAX_ATTEMPTS-1: time.sleep(min(60,5*2**attempt)+random.uniform(0,1.5))
    raise RuntimeError(f"Pixabay request failed: {last}")

def search_pixabay(endpoint,query):
    CACHE_DIR.mkdir(parents=True,exist_ok=True); key=hashlib.sha256(f"{endpoint}:{query.lower()}".encode()).hexdigest(); cache=CACHE_DIR/f"{key}.json"
    if cache.exists() and time.time()-cache.stat().st_mtime<CACHE_SECONDS: return json.loads(cache.read_text(encoding="utf-8"))
    r=request_with_backoff(endpoint,params={"key":os.getenv("PIXABAY_API_KEY"),"q":query,"per_page":5,"safesearch":"true","order":"popular"},timeout=30)
    try: data=r.json()
    finally: r.close()
    cache.write_text(json.dumps(data,indent=2),encoding="utf-8"); return data

def download_file(url,destination):
    if urlparse(url).hostname not in {"cdn.pixabay.com","pixabay.com"}: raise ValueError("Unexpected media download host.")
    if destination.exists() and destination.stat().st_size: return
    r=request_with_backoff(url,stream=True,timeout=60); size=int(r.headers.get("content-length",0)); downloaded=0
    try:
        if size>MAX_DOWNLOAD_BYTES: raise ValueError("Media exceeds configured download limit.")
        with destination.open("wb") as f:
            for chunk in r.iter_content(1024*1024):
                if not chunk: continue
                downloaded+=len(chunk)
                if downloaded>MAX_DOWNLOAD_BYTES: raise ValueError("Media exceeded configured download limit.")
                f.write(chunk)
    except Exception: destination.unlink(missing_ok=True); raise
    finally: r.close()

def _scene_asset(output_dir,index,query):
    for kind,endpoint in (("video",VIDEO_API),("image",IMAGE_API)):
        for hit in search_pixabay(endpoint,query).get("hits",[])[:3]:
            if kind=="video":
                variants=hit.get("videos",{}); choice=variants.get("medium") or variants.get("small"); url=choice.get("url") if choice else None; ext=".mp4"
            else: url=hit.get("largeImageURL") or hit.get("webformatURL"); ext=".jpg"
            if not url: continue
            dest=output_dir/f"scene_{index:02d}{ext}"; download_file(url,dest)
            return {"type":kind,"file":str(dest.relative_to(ROOT)),"source_page":hit.get("pageURL"),"creator":hit.get("user"),"license":"Pixabay Content License"}
    return None

def download_storyboard_media(content_id,scenes,max_scenes=6):
    if not os.getenv("PIXABAY_API_KEY"): raise ValueError("PIXABAY_API_KEY is missing from .env")
    if not re.fullmatch(r"[A-Za-z0-9_-]+",content_id): raise ValueError("Invalid content ID.")
    out=ROOT/"data/input"/content_id; out.mkdir(parents=True,exist_ok=True)
    manifest={"content_id":content_id,"provider":"Pixabay","assets":[],"scenes":[]}
    for index,scene in enumerate((scenes or [])[:max_scenes],1):
        query=normalize_search_query(scene.get("visual_query","")); entry={"narration":" ".join(str(scene.get("narration","")).split()),"visual_query":query,"file":None}
        asset=_scene_asset(out,index,query)
        if asset: entry.update(asset); manifest["assets"].append(asset)
        manifest["scenes"].append(entry)
    (out/"media_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8"); return manifest

def download_pixabay_media(content_id,query):
    return download_storyboard_media(content_id,[{"narration":"","visual_query":query}],max_scenes=1)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(); p.add_argument("--content-id",required=True); p.add_argument("--query",required=True); a=p.parse_args()
    print(json.dumps(download_pixabay_media(a.content_id,a.query),indent=2))
