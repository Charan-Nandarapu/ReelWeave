import argparse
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

API_KEY = os.getenv("PIXABAY_API_KEY")
IMAGE_API = "https://pixabay.com/api/"
VIDEO_API = "https://pixabay.com/api/videos/"

CACHE_DIR = ROOT / "data/temp/pixabay_cache"
MAX_DOWNLOAD_BYTES = 80 * 1024 * 1024
CACHE_SECONDS = 24 *  60 * 60
MAX_ATTEMPTS = 5


def normalize_search_query(query):
    """Return a non-empty Pixabay query of at most 100 characters."""
    words = re.sub(r"[^\w\s-]", " ", str(query or "")).split()
    normalized = " ".join(words)
    if len(normalized) > 100:
        truncated = normalized[:100].rstrip()
        # Prefer a whole-word boundary, but retain a long single token rather
        # than accidentally turning it into an empty query.
        word_boundary = truncated.rfind(" ")
        normalized = (
            truncated[:word_boundary].strip()
            if word_boundary > 0
            else truncated
        )
    if not normalized:
        raise ValueError("Cannot create a Pixabay search query from an empty topic.")
    return normalized


def request_with_backoff(url, *, params=None, stream=False, timeout=60):
    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = requests.get(
                url, params=params, stream=stream, timeout=timeout
            )
            if response.status_code == 429 or response.status_code in {500, 502, 503, 504}:
                retry_after = response.headers.get("Retry-After")
                try:
                    delay = float(retry_after) if retry_after else min(60, 2 ** attempt * 5)
                except ValueError:
                    delay = min(60, 2 ** attempt * 5)
                response.close()
                if attempt == MAX_ATTEMPTS - 1:
                    raise RuntimeError(f"Pixabay request failed after {MAX_ATTEMPTS} attempts: HTTP {response.status_code}")
                delay = min(120, max(1, delay)) + random.uniform(0, 1.5)
                print(f"Pixabay returned HTTP {response.status_code}; retrying in {delay:.1f}s (attempt {attempt + 2}/{MAX_ATTEMPTS}).")
                time.sleep(delay)
                continue
            response.raise_for_status()
            return response
        except (requests.Timeout, requests.ConnectionError) as error:
            last_error = error
            if attempt == MAX_ATTEMPTS - 1:
                break
            delay = min(60, 2 ** attempt * 5) + random.uniform(0, 1.5)
            print(f"Pixabay network issue; retrying in {delay:.1f}s.")
            time.sleep(delay)
    raise RuntimeError(f"Pixabay request failed after {MAX_ATTEMPTS} attempts: {last_error}")


def search_pixabay(endpoint, query):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_key = hashlib.sha256(f"{endpoint}:{query.lower()}".encode()).hexdigest()
    cache_file = CACHE_DIR / f"{cache_key}.json"

    if cache_file.exists():
        age = time.time() - cache_file.stat().st_mtime
        if age < CACHE_SECONDS:
            print("Using cached Pixabay search results.")
            return json.loads(cache_file.read_text(encoding="utf-8"))

    response = request_with_backoff(
        endpoint,
        params={
            "key": API_KEY,
            "q": query,
            "per_page": 5,
            "safesearch": "true",
            "order": "popular",
        },
        timeout=30,
    )
    try:
        data = response.json()
    finally:
        response.close()
    cache_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def download_file(url, destination):
    host = urlparse(url).hostname
    if host not in {"cdn.pixabay.com", "pixabay.com"}:
        raise ValueError("Unexpected media download host.")
    if destination.exists() and destination.stat().st_size > 0:
        print(f"Already downloaded: {destination.name}")
        return

    response = request_with_backoff(url, stream=True, timeout=60)
    downloaded = 0
    try:
        size = int(response.headers.get("content-length", 0))
        if size > MAX_DOWNLOAD_BYTES:
            raise ValueError("Media exceeds the 80 MB download limit.")
        with destination.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                downloaded += len(chunk)
                if downloaded > MAX_DOWNLOAD_BYTES:
                    raise ValueError("Media exceeded the download limit.")
                file.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        response.close()


def download_storyboard_media(content_id, scenes, max_scenes=6):
    if not API_KEY: raise ValueError('PIXABAY_API_KEY is missing from .env')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', content_id): raise ValueError('Invalid Content ID.')
    output_dir = ROOT / 'data/input' / content_id
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {'content_id': content_id, 'provider': 'Pixabay', 'assets': [], 'scenes': []}
    for index, scene in enumerate((scenes or [])[:max_scenes], 1):
        query = normalize_search_query(scene.get('visual_query', ''))
        entry = {'narration': ' '.join(str(scene.get('narration', '')).split()), 'visual_query': query, 'file': None}
        for media_type, endpoint in [('video', VIDEO_API), ('image', IMAGE_API)]:
            hits = search_pixabay(endpoint, query).get('hits', [])
            if not hits: continue
            hit = hits[0]
            if media_type == 'video':
                variants = hit.get('videos', {})
                variant = variants.get('medium') or variants.get('small')
                if not variant or not variant.get('url'): continue
                url, extension = variant['url'], '.mp4'
            else:
                url = hit.get('largeImageURL') or hit.get('webformatURL')
                if not url: continue
                extension = '.jpg'
            destination = output_dir / ('scene_%02d%s' % (index, extension))
            download_file(url, destination)
            entry.update({'type': media_type, 'file': str(destination.relative_to(ROOT)), 'source_page': hit.get('pageURL'), 'license': 'Pixabay Content License'})
            manifest['assets'].append({'type': media_type, 'downloaded_file': entry['file'], 'source_page': entry.get('source_page'), 'license': entry['license']})
            break
        manifest['scenes'].append(entry)
    (output_dir / 'media_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest

def download_pixabay_media(content_id, query):
    if not API_KEY:
        raise ValueError("PIXABAY_API_KEY is missing from .env")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", content_id):
        raise ValueError("Invalid Content ID.")

    query = normalize_search_query(query)
    print(f"Pixabay search query: {query}")

    output_dir = ROOT / "data/input" / content_id
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_file = output_dir / "media_manifest.json"
    manifest = {
        "content_id": content_id,
        "query": query,
        "provider": "Pixabay",
        "assets": [],
    }

    for media_type, endpoint in [("video", VIDEO_API), ("image", IMAGE_API)]:
        print(f"\nSearching Pixabay for {media_type}: {query}")
        data = search_pixabay(endpoint, query)
        hits = data.get("hits", [])
        if not hits:
            print(f"No {media_type} results found.")
            continue
        hit = hits[0]

        if media_type == "video":
            variants = hit.get("videos", {})
            variant = variants.get("medium") or variants.get("small")
            if not variant or not variant.get("url"):
                print("No downloadable video variant.")
                continue
            url, extension = variant["url"], ".mp4"
        else:
            url = hit.get("largeImageURL") or hit.get("webformatURL")
            if not url:
                print("No downloadable image.")
                continue
            extension = ".jpg"

        destination = output_dir / f"{media_type}_1{extension}"
        download_file(url, destination)
        manifest["assets"].append({
            "type": media_type,
            "id": hit.get("id"),
            "creator": hit.get("user"),
            "source_page": hit.get("pageURL"),
            "downloaded_file": str(destination.relative_to(ROOT)),
            "license": "Pixabay Content License",
        })
        print(f"Downloaded: {destination}")

    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nMedia manifest saved: {manifest_file}")
    print(f"Assets downloaded: {len(manifest['assets'])}")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--content-id", required=True)
    parser.add_argument("--query", required=True)
    args = parser.parse_args()
    download_pixabay_media(args.content_id, args.query)
