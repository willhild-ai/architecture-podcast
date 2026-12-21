"""Build feed.xml and index.html from episodes.json.

Usage: python3 tools/build_site.py   (run from the repository root)
"""
import html
import json
from email.utils import format_datetime
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://willhild-ai.github.io/architecture-podcast"

show = json.loads((ROOT / "show.json").read_text(encoding="utf-8"))
episodes = json.loads((ROOT / "episodes.json").read_text(encoding="utf-8"))
episodes.sort(key=lambda e: e["number"], reverse=True)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def hms(sec: float) -> str:
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


items = []
for e in episodes:
    mp3 = ROOT / "episodes" / e["audio"]
    size = mp3.stat().st_size
    pub = format_datetime(datetime.fromisoformat(e["published"]))
    notes = (ROOT / "episodes" / e["notes_html"]).read_text(encoding="utf-8")
    items.append(f"""    <item>
      <title>{esc(e["title"])}</title>
      <itunes:title>{esc(e["title"])}</itunes:title>
      <itunes:episode>{e["number"]}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>
      <description>{esc(e["summary"])}</description>
      <itunes:summary>{esc(e["summary"])}</itunes:summary>
      <content:encoded><![CDATA[{notes}]]></content:encoded>
      <enclosure url="{SITE}/episodes/{e["audio"]}" length="{size}" type="audio/mpeg"/>
      <guid isPermaLink="false">{esc(e["guid"])}</guid>
      <link>{SITE}/#episode-{e["number"]}</link>
      <pubDate>{pub}</pubDate>
      <itunes:duration>{int(round(e["duration_sec"]))}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
      <podcast:transcript url="{SITE}/episodes/{e["transcript"]}" type="text/vtt" language="en"/>
    </item>""")

last_build = format_datetime(datetime.fromisoformat(episodes[0]["published"]))
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:content="http://purl.org/rss/1.0/modules/content/"
     xmlns:atom="http://www.w3.org/2005/Atom"
     xmlns:podcast="https://podcastindex.org/namespace/1.0">
  <channel>
    <title>{esc(show["title"])}</title>
    <link>{SITE}/</link>
    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>{esc(show["description"])}</description>
    <itunes:summary>{esc(show["description"])}</itunes:summary>
    <language>en-us</language>
    <itunes:author>{esc(show["author"])}</itunes:author>
    <itunes:image href="{SITE}/cover.jpg"/>
    <image>
      <url>{SITE}/cover.jpg</url>
      <title>{esc(show["title"])}</title>
      <link>{SITE}/</link>
    </image>
    <itunes:category text="History"/>
    <itunes:category text="Arts">
      <itunes:category text="Design"/>
    </itunes:category>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>episodic</itunes:type>
    <itunes:block>Yes</itunes:block>
    <lastBuildDate>{last_build}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
(ROOT / "feed.xml").write_text(feed, encoding="utf-8")

cards = []
for e in episodes:
    notes = (ROOT / "episodes" / e["notes_html"]).read_text(encoding="utf-8")
    cards.append(f"""  <article id="episode-{e["number"]}">
    <p class="meta">Episode {e["number"]} · {hms(e["duration_sec"])}</p>
    <h2>{esc(e["title"])}</h2>
    <audio controls preload="none" src="episodes/{esc(e["audio"])}"></audio>
    <details><summary>Show notes</summary>{notes}</details>
    <p class="links"><a href="episodes/{esc(e["audio"])}">MP3</a> · <a href="episodes/{esc(e["transcript"])}">Transcript (VTT)</a></p>
  </article>""")

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{esc(show["title"])}</title>
<link rel="alternate" type="application/rss+xml" title="{esc(show["title"])}" href="feed.xml">
<style>
  body {{ font: 17px/1.55 Georgia, "Times New Roman", serif; color: #1d2329; background: #f4f2ee; margin: 0; }}
  main {{ max-width: 720px; margin: 0 auto; padding: 32px 20px 64px; }}
  header {{ display: flex; gap: 20px; align-items: center; margin-bottom: 28px; }}
  header img {{ width: 120px; height: 120px; border-radius: 6px; }}
  h1 {{ font-size: 28px; margin: 0 0 6px; }}
  h2 {{ font-size: 22px; margin: 4px 0 12px; }}
  .meta {{ font: 13px/1.4 system-ui, sans-serif; color: #5b6570; margin: 0; text-transform: uppercase; letter-spacing: .06em; }}
  article {{ background: #fff; border-radius: 8px; padding: 20px 22px; margin-bottom: 20px; box-shadow: 0 1px 2px rgba(0,0,0,.06); }}
  audio {{ width: 100%; }}
  details {{ margin-top: 12px; }}
  summary {{ cursor: pointer; font: 15px system-ui, sans-serif; color: #2f4b66; }}
  .links, .feed {{ font: 14px system-ui, sans-serif; }}
  a {{ color: #2f4b66; }}
  code {{ background: #e8e4dc; padding: 2px 6px; border-radius: 4px; word-break: break-all; }}
</style>
</head>
<body>
<main>
  <header>
    <img src="cover.jpg" alt="">
    <div>
      <h1>{esc(show["title"])}</h1>
      <p class="feed">Podcast feed: <code>{SITE}/feed.xml</code></p>
    </div>
  </header>
{chr(10).join(cards)}
</main>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("built", len(episodes), "episode(s)")
