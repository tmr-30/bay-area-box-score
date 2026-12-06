"""Collect recent team headlines from Google News RSS into data/news.json.

Run by .github/workflows/news.yml on a schedule. Standard library only.
Stores headline, outlet, link and time per story (no article text).
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

TEAMS = {
    "niners": '"San Francisco 49ers" OR "Niners"',
    "warriors": '"Golden State Warriors"',
    "sharks": '"San Jose Sharks"',
    "giants": '"San Francisco Giants" -49ers -"New York Giants"',
}
PER_TEAM = 15
SKIP_SOURCES = {"espn", "espn.com", "espn india", "collegenetworth.com", "fubo"}  # ESPN comes from its own feed; the rest are low-value
OUT = Path(__file__).resolve().parent.parent / "data" / "news.json"


def feed_url(query):
    q = urllib.parse.quote_plus(f"{query} when:3d")
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


def fetch(url, tries=3):
    req = urllib.request.Request(url, headers={"User-Agent": "bay-area-box-score/1.0 (personal news reader)"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:  # Google sometimes answers 503/429 briefly
            if e.code not in (429, 500, 502, 503) or i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def norm(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()[:60]


def parse(xml_bytes):
    items = []
    for it in ET.fromstring(xml_bytes).iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        src_el = it.find("source")
        source = (src_el.text or "").strip() if src_el is not None else ""
        if source and title.endswith(" - " + source):
            title = title[: -len(" - " + source)].strip()
        try:
            published = parsedate_to_datetime(it.findtext("pubDate") or "").strftime("%Y-%m-%dT%H:%M:%SZ")
        except (TypeError, ValueError):
            continue
        if not title or not link.startswith("https://") or source.lower() in SKIP_SOURCES or not source.isascii():
            continue
        letters = [c for c in title if c.isalpha()]
        if not letters or sum(c.isascii() for c in letters) / len(letters) < 0.9:  # English-language only
            continue
        items.append({"headline": title, "source": source, "url": link, "published": published})
    return items


def main():
    old = {}
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text()).get("teams", {})
        except ValueError:
            old = {}
    teams, failed = {}, []
    for key, query in TEAMS.items():
        try:
            items = parse(fetch(feed_url(query)))
        except Exception as e:  # keep the last good list for this team
            print(f"{key}: fetch failed: {e}", file=sys.stderr)
            teams[key] = old.get(key, [])
            failed.append(key)
            continue
        seen, uniq = set(), []
        for x in sorted(items, key=lambda x: x["published"], reverse=True):
            k = norm(x["headline"])
            if k not in seen:
                seen.add(k)
                uniq.append(x)
        teams[key] = uniq[:PER_TEAM]
        print(f"{key}: {len(teams[key])} stories")
        time.sleep(1)
    if len(failed) == len(TEAMS):
        sys.exit("every feed failed; leaving data/news.json unchanged")
    if teams == old:
        print("no change")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "teams": teams}, indent=1) + "\n")


if __name__ == "__main__":
    main()
