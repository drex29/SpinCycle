#!/usr/bin/env python3
"""Add an episode to the Spin Cycle podcast site and rebuild feed.xml.

Usage (from the repo root):
  python3 tools/publish.py EPISODE.mp3 "Title" "One-paragraph description" [YYYY-MM-DD]
Re-encodes to 64 kbps mono into episodes/, updates episodes.json, rebuilds feed.xml
and index.html. Only the newest KEEP episodes stay in the feed and the repo.
Then commit and push.
"""
import email.utils, html, json, os, subprocess, sys, datetime as dt

BASE = "https://drex29.github.io/SpinCycle"
TITLE = "Spin Cycle"
SUMMARY = ("A daily satirical round-up of the news, with host Conor and a rotating panel of guests. "
           "All voices are AI-generated and the characters are fictional.")
AUTHOR = "Andy"
KEEP = 60

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
    return int(float(out))

def build(eps):
    items = []
    for e in eps:
        items.append(f"""    <item>
      <title>{html.escape(e['title'])}</title>
      <description>{html.escape(e['description'])}</description>
      <enclosure url="{BASE}/episodes/{e['file']}" length="{e['bytes']}" type="audio/mpeg"/>
      <guid isPermaLink="false">spin-cycle-{e['file']}</guid>
      <pubDate>{e['pubDate']}</pubDate>
      <itunes:duration>{e['seconds']}</itunes:duration>
      <itunes:explicit>true</itunes:explicit>
      <itunes:episodeType>full</itunes:episodeType>
    </item>""")
    now = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{TITLE}</title>
    <link>{BASE}/</link>
    <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
    <language>en-gb</language>
    <description>{html.escape(SUMMARY)}</description>
    <itunes:summary>{html.escape(SUMMARY)}</itunes:summary>
    <itunes:author>{AUTHOR}</itunes:author>
    <itunes:image href="{BASE}/cover.jpg"/>
    <image><url>{BASE}/cover.jpg</url><title>{TITLE}</title><link>{BASE}/</link></image>
    <itunes:category text="Comedy"/>
    <itunes:category text="News"><itunes:category text="Politics"/></itunes:category>
    <itunes:explicit>true</itunes:explicit>
    <itunes:block>Yes</itunes:block>
    <lastBuildDate>{now}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
    open("feed.xml", "w", encoding="utf-8").write(feed)
    rows = "\n".join(f'<li><b>{html.escape(e["title"])}</b><br><audio controls preload="none" '
                     f'src="episodes/{e["file"]}"></audio></li>' for e in eps)
    open("index.html", "w", encoding="utf-8").write(f"""<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{TITLE}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:640px;margin:2rem auto;padding:0 1rem;background:#14213d;color:#e5e5e5}}
a{{color:#fca311}}img{{width:200px;border-radius:12px}}li{{margin:1rem 0}}audio{{width:100%;margin-top:.4rem}}</style></head>
<body><img src="cover.jpg" alt="{TITLE} cover"><h1>{TITLE}</h1><p>{html.escape(SUMMARY)}</p>
<p>Podcast feed: <a href="feed.xml">{BASE}/feed.xml</a></p><ol>{rows}</ol></body></html>
""")

def main():
    src, title, desc = sys.argv[1:4]
    day = sys.argv[4] if len(sys.argv) > 4 else dt.date.today().isoformat()
    os.makedirs("episodes", exist_ok=True)
    eps = json.load(open("episodes.json")) if os.path.exists("episodes.json") else []
    n = sum(1 for e in eps if e["file"].startswith(day)) + 1
    fname = f"{day}.mp3" if n == 1 else f"{day}-{n}.mp3"
    out = os.path.join("episodes", fname)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-ar", "24000",
                    "-b:a", "64k", out], check=True)
    pub = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))
    eps.insert(0, {"file": fname, "title": title, "description": desc, "pubDate": pub,
                   "bytes": os.path.getsize(out), "seconds": duration(out)})
    for old in eps[KEEP:]:
        p = os.path.join("episodes", old["file"])
        if os.path.exists(p): os.remove(p)
    eps = eps[:KEEP]
    json.dump(eps, open("episodes.json", "w"), indent=1)
    build(eps)
    print("published", fname, f"{eps[0]['bytes']/1e6:.1f} MB", eps[0]["seconds"], "s")

if __name__ == "__main__":
    main()
