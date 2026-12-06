"""Collect recent team headlines from Bay Area outlets (via Google News RSS) into data/news.json.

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
    "niners": '"San Francisco 49ers" OR 49ers OR Niners',
    "warriors": '"Golden State Warriors" OR Warriors',
    "sharks": '"San Jose Sharks" OR Sharks',
    # "Giants" alone mostly finds 49ers-vs-NY-Giants stories, so this one searches by phrase
    # without the site list; the Bay Area filter below still applies.
    "giants": '"SF Giants" OR "San Francisco Giants" OR "S.F. Giants"',
}
# Only these Bay Area publications are kept (matched on the outlet's web domain).
BAY_AREA = {
    "sfchronicle.com": "San Francisco Chronicle",
    "sfgate.com": "SFGATE",
    "mercurynews.com": "The Mercury News",
    "eastbaytimes.com": "East Bay Times",
    "nbcsportsbayarea.com": "NBC Sports Bay Area",
    "nbcbayarea.com": "NBC Bay Area",
    "knbr.com": "KNBR",
    "957thegame.com": "95.7 The Game",
    "ktvu.com": "KTVU",
    "kron4.com": "KRON4",
    "abc7news.com": "ABC7 News",
    "kqed.org": "KQED",
    "sfexaminer.com": "San Francisco Examiner",
    "sfstandard.com": "The San Francisco Standard",
    "pressdemocrat.com": "The Press Democrat",
    "marinij.com": "Marin Independent Journal",
    "santacruzsentinel.com": "Santa Cruz Sentinel",
    "sanjosespotlight.com": "San José Spotlight",
}
PER_TEAM = 15
MAX_AGE_DAYS = 14
# A headline must mention one of its team's words (and none of the "not" words) to be kept,
# because Google also matches team names that only appear in a site's menus.
HEADLINE_WORDS = {
    "niners": (["49ers", "niners", "shanahan", "purdy", "levi's"], []),
    "warriors": (["warriors", "dubs", "steph curry", "stephen curry", "kerr", "chase center"], []),
    "sharks": (["sharks", "celebrini", "sap center"], []),
    "giants": (["giants", "oracle park", "farhan zaidi", "buster posey"], ["49ers", "niners", "purdy", "new york giants", "ny giants", "nfl"]),
}
OUT = Path(__file__).resolve().parent.parent / "data" / "news.json"


NO_SITE_LIST = {"giants"}


def feed_url(query, team=None):
    sites = " OR ".join(f"site:{d}" for d in BAY_AREA)
    q = f"({query}) when:7d" if team in NO_SITE_LIST else f"({query}) ({sites}) when:5d"
    q = urllib.parse.quote_plus(q)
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


def outlet(url):
    host = urllib.parse.urlparse(url or "").hostname or ""
    for d, name in BAY_AREA.items():
        if host == d or host.endswith("." + d):
            return name
    return None


def about(team, title):
    t = title.lower()
    years = [int(y) for y in re.findall(r"\b(?:19|20)\d\d\b", t)]
    if years and max(years) < time.gmtime().tm_year - 1:  # an old article resurfacing
        return False
    want, avoid = HEADLINE_WORDS[team]
    return any(w in t for w in want) and not any(w in t for w in avoid)


def norm(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()[:60]


def parse(xml_bytes):
    items = []
    for it in ET.fromstring(xml_bytes).iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        src_el = it.find("source")
        raw_source = (src_el.text or "").strip() if src_el is not None else ""
        source = outlet(src_el.get("url") if src_el is not None else "")
        if raw_source and title.endswith(" - " + raw_source):
            title = title[: -len(" - " + raw_source)].strip()
        try:
            published = parsedate_to_datetime(it.findtext("pubDate") or "").strftime("%Y-%m-%dT%H:%M:%SZ")
        except (TypeError, ValueError):
            continue
        if not title or not link.startswith("https://") or not source:  # Bay Area outlets only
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
            items = parse(fetch(feed_url(query, key)))
        except Exception as e:  # keep the last good list for this team
            print(f"{key}: fetch failed: {e}", file=sys.stderr)
            teams[key] = old.get(key, [])
            failed.append(key)
            continue
        seen, uniq = set(), []
        cutoff = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - MAX_AGE_DAYS * 86400))
        for x in sorted((x for x in items if x["published"] >= cutoff and about(key, x["headline"])), key=lambda x: x["published"], reverse=True):
            k = norm(x["headline"])
            if k not in seen:
                seen.add(k)
                uniq.append(x)
        teams[key] = uniq[:PER_TEAM]
        print(f"{key}: {len(teams[key])} stories")
        time.sleep(3)
    if len(failed) == len(TEAMS):
        sys.exit("every feed failed; leaving data/news.json unchanged")
    if teams == old:
        print("no change")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "teams": teams}, indent=1) + "\n")


if __name__ == "__main__":
    main()
