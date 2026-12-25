"""RSS candidate discovery. Extracted items require human verification."""
import re,xml.etree.ElementTree as ET
from datetime import datetime,timedelta,timezone
from email.utils import parsedate_to_datetime
import requests
DEFAULT_FEEDS=[("OpenAI News","https://openai.com/news/rss.xml"),("Google AI","https://blog.google/technology/ai/rss/"),("Hugging Face","https://huggingface.co/blog/feed.xml"),("MIT Technology Review","https://www.technologyreview.com/topic/artificial-intelligence/feed/"),("TechCrunch AI","https://techcrunch.com/category/artificial-intelligence/feed/")]
def _local(tag): return tag.rsplit("}",1)[-1].lower()
def _date(value):
    try: parsed=parsedate_to_datetime(value)
    except (TypeError,ValueError):
        try: parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
        except (ValueError,AttributeError): return None
    if parsed.tzinfo is None: parsed=parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)
def parse_feed(name,url,max_age_hours=72):
    response=requests.get(url,headers={"User-Agent":"ReelWeave/1.0 (RSS reader)"},timeout=20); response.raise_for_status(); root=ET.fromstring(response.content); results=[]
    for item in (e for e in root.iter() if _local(e.tag) in {"item","entry"}):
        title=""; link=""; date=""
        for child in item:
            tag=_local(child.tag)
            if tag=="title": title="".join(child.itertext()).strip()
            elif tag=="link": link=child.attrib.get("href") or (child.text or "").strip()
            elif tag in {"pubdate","published","updated","date"}: date="".join(child.itertext()).strip()
        published=_date(date)
        if not title or not link or not published: continue
        age=datetime.now(timezone.utc)-published
        if timedelta(0)<=age<=timedelta(hours=max_age_hours):
            results.append({"source":name,"title":re.sub(r"\s+"," ",title),"url":link,"published":published.isoformat()})
    return results
def discover_candidates(feeds=None,max_age_hours=72):
    candidates=[]
    for name,url in (feeds or DEFAULT_FEEDS):
        try: candidates.extend(parse_feed(name,url,max_age_hours))
        except Exception as error: print(f"Skipping unavailable feed {name}: {error}")
    return sorted(candidates,key=lambda item:item["published"],reverse=True)
if __name__=="__main__":
    import json
    print(json.dumps(discover_candidates(),indent=2))
