import html
import re
import xml.etree.ElementTree as ET

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urlparse, urlunparse

import requests

from src.sheets.google_sheets import connect_to_sheet


FEEDS = [
    ("OpenAI News", "https://openai.com/news/rss.xml", "openai.com"),
    ("Google AI", "https://blog.google/technology/ai/rss/", "blog.google"),
    ("Google DeepMind", "https://deepmind.google/blog/rss.xml", "deepmind.google"),
    ("Hugging Face", "https://huggingface.co/blog/feed.xml", "huggingface.co"),
    ("MIT Technology Review", "https://www.technologyreview.com/topic/artificial-intelligence/feed/", "www.technologyreview.com"),
    ("MIT News", "https://news.mit.edu/rss/topic/artificial-intelligence2", "news.mit.edu"),
    ("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/feed/", "techcrunch.com"),
    ("Ars Technica AI", "https://arstechnica.com/ai/feed/", "arstechnica.com"),
    ("The Verge AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "www.theverge.com"),
]

MAX_AGE_HOURS = 72
TARGET_TOPICS = 3
REQUEST_TIMEOUT = 25
IGNORED_TAGS = {"script", "style", "noscript", "nav", "aside", "footer", "header", "form", "button"}
BOILERPLATE_MARKERS = (
    "subscribe to our newsletter",
    "sign up for our newsletter",
    "posts from this topic will be added to your daily email digest",
    "read more:",
    "related stories",
    "you may also like",
    "follow us on",
    "cookie preferences",
    "accept all cookies",
    "share this article",
    "advertisement",
)


class TextExtractor(HTMLParser):
    """Extract article paragraphs while excluding common page chrome."""

    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs = []
        self.current = []
        self.in_paragraph = False
        self.skip_stack = []
        self.meta_description = ""

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attrs = dict(attrs)
        if self.skip_stack:
            if tag not in self.VOID_TAGS:
                self.skip_stack.append(tag)
            return

        marker = f"{attrs.get('class', '')} {attrs.get('id', '')}".lower()
        is_chrome = any(
            word in marker
            for word in (
                "newsletter", "related", "navigation", "subscribe",
                "site-header", "site-footer", "menu", "social",
                "promo", "comment", "cookie", "paywall", "advert",
                "breadcrumb", "share-tools",
            )
        )
        if tag in IGNORED_TAGS or is_chrome:
            if tag not in self.VOID_TAGS:
                self.skip_stack.append(tag)
            return

        if tag == "p":
            self.in_paragraph = True
            self.current = []
        elif tag == "meta":
            name = (attrs.get("name") or attrs.get("property") or "").lower()
            if name in {"description", "og:description"}:
                self.meta_description = attrs.get("content", "")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self.skip_stack:
            if tag in self.skip_stack:
                index = len(self.skip_stack) - 1 - self.skip_stack[::-1].index(tag)
                del self.skip_stack[index:]
            return

        if tag == "p" and self.in_paragraph:
            value = clean_text(" ".join(self.current))
            if value:
                self.paragraphs.append(value)
            self.current = []
            self.in_paragraph = False

    def handle_data(self, data):
        if not self.skip_stack and self.in_paragraph:
            self.current.append(data)


def clean_text(value):
    value = html.unescape(value or "")
    return re.sub(r"\s+", " ", value).strip()


def local_name(tag):
    return tag.rsplit("}", 1)[-1].lower()


def child_text(element, names):
    for child in element:
        if local_name(child.tag) in names:
            value = "".join(child.itertext()).strip()
            if value:
                return value
    return ""


def entry_link(entry):
    for child in entry:
        if local_name(child.tag) == "link":
            href = child.attrib.get("href")
            if href:
                return href
            if child.text:
                return child.text.strip()
    return ""


def parse_date(value):
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def normalize_url(url):
    parsed = urlparse(url.strip())
    return urlunparse((
        parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/"),
        "", "", "",
    ))


def allowed_host(url, expected_host):
    host = (urlparse(url).hostname or "").lower()
    expected_host = expected_host.lower()
    return host == expected_host or host.endswith("." + expected_host)


def read_feed(name, feed_url, expected_host):
    print(f"Reading feed: {name}")
    response = requests.get(
        feed_url,
        headers={"User-Agent": "AI-Reels-Research-Bot/1.0"},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    root = ET.fromstring(response.content)
    entries = [
        element for element in root.iter()
        if local_name(element.tag) in {"item", "entry"}
    ]

    results = []
    for entry in entries[:30]:
        title = clean_text(child_text(entry, {"title"}))
        url = entry_link(entry)
        published = parse_date(child_text(
            entry, {"pubdate", "published", "updated", "date"}
        ))
        summary = child_text(entry, {"description", "summary", "encoded", "content"})

        if not title or not url or not published or not allowed_host(url, expected_host):
            continue
        age = datetime.now(timezone.utc) - published
        if age < timedelta(0) or age > timedelta(hours=MAX_AGE_HOURS):
            continue
        results.append({
            "source": name, "title": title, "url": url,
            "published": published, "summary": summary,
            "expected_host": expected_host,
        })
    return results


def sentence_candidates(text):
    parts = re.split(r"(?<=[.!?])\s+", clean_text(text))
    output = []
    for part in parts:
        part = part.strip(" \t\r\n-•")
        lowered = part.lower()
        if any(marker in lowered for marker in BOILERPLATE_MARKERS):
            continue
        if 45 <= len(part) <= 350 and part not in output:
            output.append(part)
    return output


def extract_article_facts(candidate):
    response = requests.get(
        candidate["url"],
        headers={"User-Agent": "Mozilla/5.0 (compatible; AI-Reels-Research-Bot/1.0)"},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    if not allowed_host(response.url, candidate["expected_host"]):
        raise ValueError("Article redirected outside its publisher domain.")

    parser = TextExtractor()
    parser.feed(response.text[:1_500_000])
    article_text = " ".join(parser.paragraphs)
    if len(article_text) < 500:
        article_text = parser.meta_description + " " + candidate["summary"]

    facts = sentence_candidates(article_text)
    if len(facts) < 3:
        raise ValueError("Not enough clean article text to support three facts.")
    return facts[:5]


def title_tokens(title):
    return set(re.findall(r"[a-z0-9]+", title.lower()))


def is_duplicate(title, url, existing_titles, existing_urls):
    if normalize_url(url) in existing_urls:
        return True
    tokens = title_tokens(title)
    if not tokens:
        return True
    for existing in existing_titles:
        other = title_tokens(existing)
        if other and len(tokens & other) / len(tokens | other) >= 0.78:
            return True
    return False


def discover_and_add_topics():
    worksheet = connect_to_sheet()
    values = worksheet.get_all_values()
    if not values:
        raise RuntimeError("Google Sheet has no header row.")

    headers = [value.strip() for value in values[0]]
    required = [
        "Content ID", "Topic", "Verified Facts", "Source URL",
        "Rights Evidence", "Language", "Status", "Generated Script",
        "Error", "YouTube Video ID", "YouTube URL",
    ]
    missing = [column for column in required if column not in headers]
    if missing:
        raise RuntimeError(f"Missing Google Sheet columns: {missing}")
    index = {name: headers.index(name) for name in required}

    existing_ids, existing_titles, existing_urls = set(), [], set()
    for row in values[1:]:
        content_id = row[index["Content ID"]] if len(row) > index["Content ID"] else ""
        title = row[index["Topic"]] if len(row) > index["Topic"] else ""
        url = row[index["Source URL"]] if len(row) > index["Source URL"] else ""
        if content_id.strip():
            existing_ids.add(content_id.strip())
        if title.strip():
            existing_titles.append(title.strip())
        if url.strip():
            existing_urls.add(normalize_url(url))

    candidates = []
    for name, feed_url, host in FEEDS:
        try:
            candidates.extend(read_feed(name, feed_url, host))
        except Exception as error:
            print(f"Feed unavailable: {name}: {error}")
    candidates.sort(key=lambda item: item["published"], reverse=True)
    print(f"\nRecent feed candidates: {len(candidates)}")

    selected, selected_titles = [], list(existing_titles)
    selected_urls, selected_domains = set(existing_urls), set()
    for candidate in candidates:
        if len(selected) >= TARGET_TOPICS:
            break
        if is_duplicate(candidate["title"], candidate["url"], selected_titles, selected_urls):
            continue
        domain = urlparse(candidate["url"]).hostname
        if domain in selected_domains:
            continue
        try:
            facts = extract_article_facts(candidate)
        except Exception as error:
            print(f"Rejected article: {candidate['title']} — {error}")
            continue
        selected.append((candidate, facts))
        selected_titles.append(candidate["title"])
        selected_urls.add(normalize_url(candidate["url"]))
        selected_domains.add(domain)

    if not selected:
        print("No sufficiently supported new topics found.")
        return

    next_id_number = max(
        [int(match.group(1)) for value in existing_ids
         if (match := re.fullmatch(r"REEL(\d+)", value, re.I))],
        default=0,
    )

    for candidate, facts in selected:
        next_id_number += 1
        content_id = f"REEL{next_id_number:03d}"
        row = {
            "Content ID": content_id,
            "Topic": candidate["title"],
            "Verified Facts": "\n".join(facts),
            "Source URL": candidate["url"],
            "Rights Evidence": "Use Pixabay Content License visuals.",
            "Language": "English",
            "Status": "PENDING",
            "Generated Script": "",
            "Error": "",
            "YouTube Video ID": "",
            "YouTube URL": "",
        }
        worksheet.append_row(
            [row.get(header, "") for header in headers],
            value_input_option="USER_ENTERED",
        )
        print(f"\nADDED: {content_id}")
        print(f"Topic: {candidate['title']}")
        print(f"Publisher: {candidate['source']}")
        print(f"Source: {candidate['url']}")
        print(f"Supporting statements: {len(facts)}")

    print(f"\nDiscovery complete. Added {len(selected)} topic(s).")
    if len(selected) < TARGET_TOPICS:
        print(
            f"Only {len(selected)} qualified topics were available. "
            "No unsupported topics were invented."
        )


if __name__ == "__main__":
    discover_and_add_topics()
