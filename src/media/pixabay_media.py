"""Narration-scene-aware media retrieval from Pixabay."""
import hashlib
import json
import os
import random
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
IMAGE_API = "https://pixabay.com/api/"
VIDEO_API = "https://pixabay.com/api/videos/"
CACHE_DIR = ROOT / "data/temp/pixabay_cache"
MAX_DOWNLOAD_BYTES = 80 * 1024 * 1024
CACHE_SECONDS = 24 * 60 * 60
MAX_ATTEMPTS = 5


def normalize_search_query(query):
    words = re.sub(r"[^\w\s-]", " ", str(query or "")).split()
    normalized = " ".join(words)
    if len(normalized) > 100:
        truncated = normalized[:100].rstrip()
        boundary = truncated.rfind(" ")
        normalized = truncated[:boundary].strip() if boundary > 0 else truncated
    if not normalized:
        raise ValueError("A non-empty media search query is required.")
    return normalized


def request_with_backoff(url, *, params=None, stream=False, timeout=60):
    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = requests.get(url, params=params, stream=stream, timeout=timeout)
            if response.status_code == 429 or response.status_code in {500, 502, 503, 504}:
                status = response.status_code
                retry_after = response.headers.get("Retry-After")
                response.close()
                if attempt == MAX_ATTEMPTS - 1:
                    raise RuntimeError(f"Pixabay request failed after retries: HTTP {status}")
                try:
                    delay = float(retry_after) if retry_after else min(60, 2 ** attempt * 5)
                except ValueError:
                    delay = min(60, 2 ** attempt * 5)
                time.sleep(min(120, max(1, delay)) + random.uniform(0, 1.5))
                continue
            response.raise_for_status()
            return response
        except (requests.Timeout, requests.ConnectionError) as error:
            last_error = error
            if attempt < MAX_ATTEMPTS - 1:
                time.sleep(min(60, 2 ** attempt * 5) + random.uniform(0, 1.5))
    raise RuntimeError(f"Pixabay request failed after retries: {last_error}")


def search_pixabay(endpoint, query):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(f"{endpoint}:{query.lower()}".encode()).hexdigest()
    cache_file = CACHE_DIR / f"{key}.json"
    if cache_file.exists() and time.time() - cache_file.stat().st_mtime < CACHE_SECONDS:
        return json.loads(cache_file.read_text(encoding="utf-8"))
    response = request_with_backoff(endpoint, params={
        "key": os.getenv("PIXABAY_API_KEY"), "q": query, "per_page": 5,
        "safesearch": "true", "order": "popular",
    }, timeout=30)
    try:
        data = response.json()
    finally:
        response.close()
    cache_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def download_file(url, destination):
    if urlparse(url).hostname not in {"cdn.pixabay.com", "pixabay.com"}:
        raise ValueError("Unexpected media download host.")
    if destination.exists() and destination.stat().st_size:
        return
    response = request_with_backoff(url, stream=True, timeout=60)
    downloaded = 0
    try:
        if int(response.headers.get("content-length", 0)) > MAX_DOWNLOAD_BYTES:
            raise ValueError("Media exceeds configured download limit.")
        with destination.open("wb") as file:
            for chunk in response.iter_content(1024 * 1024):
                if not chunk:
                    continue
                downloaded += len(chunk)
                if downloaded > MAX_DOWNLOAD_BYTES:
                    raise ValueError("Media exceeded configured download limit.")
                file.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        response.close()


def _download_for_scene(output_dir, index, query):
    for media_type, endpoint in (("video", VIDEO_API), ("image", IMAGE_API)):
        hits = search_pixabay(endpoint, query).get("hits", [])
        for hit in hits[:3]:
            if media_type == "video":
                variants = hit.get("videos", {})
                variant = variants.get("medium") or variants.get("small")
                url = variant.get("url") if variant else None
                extension = ".mp4"
            else:
                url = hit.get("largeImageURL") or hit.get("webformatURL")
                extension = ".jpg"
            if not url:
                continue
            destination = output_dir / f"scene_{index:02d}{extension}"
            download_file(url, destination)
            return {
                "type": media_type, "file": str(destination.relative_to(ROOT)),
                "source_page": hit.get("pageURL"), "creator": hit.get("user"),
                "license": "Pixabay Content License",
            }
    return None


def download_storyboard_media(content_id, scenes, max_scenes=6):
    api_key = os.getenv("PIXABAY_API_KEY")
    if not api_key:
        raise ValueError("PIXABAY_API_KEY is missing from .env")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", content_id):
        raise ValueError("Invalid content ID.")
    output_dir = ROOT / "data/input" / content_id
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"content_id": content_id, "provider": "Pixabay", "assets": [], "scenes": []}
    for index, scene in enumerate((scenes or [])[:max_scenes], 1):
        query = normalize_search_query(scene.get("visual_query", ""))
        entry = {"narration": " ".join(str(scene.get("narration", "")).split()), "visual_query": query, "file": None}
        asset = _download_for_scene(output_dir, index, query)
        if asset:
            entry.update(asset)
            manifest["assets"].append(asset)
        manifest["scenes"].append(entry)
    (output_dir / "media_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def download_pixabay_media(content_id, query):
    """Compatibility fallback: download the first matching video/image pair."""
    storyboard = [{"narration": "", "visual_query": query}]
    result = download_storyboard_media(content_id, storyboard, max_scenes=1)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", required=True)
    parser.add_argument("--query", required=True)
    args = parser.parse_args()
    print(json.dumps(download_pixabay_media(args.content_id, args.query), indent=2))
