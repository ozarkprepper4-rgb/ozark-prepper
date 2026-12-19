#!/usr/bin/env python3
"""
publish.py - add a guide, rebuild the sitemap + RSS feed, and ping IndexNow.

Usage:
  python3 publish.py "Page Title" "content/my-guide.html" "one line summary"

It:
  1. rebuilds sitemap.xml from files on disk (rebuild_sitemap.py)
  2. rebuilds feeds/ozark-prepper.xml (Atom) from content pages
  3. pings IndexNow so Bing/others learn about the new/changed pages
  4. appends to MARKETING_LOG.md

If the page does not exist on disk yet, it stops - you must write the guide first.
"""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from datetime import datetime, timezone

SITE = "https://ozarkprepper4-rgb.github.io/ozark-prepper"
KEY = "e59572fe1d896e4fd14b7d24146a417b"
ROOT = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
FEED = ROOT / "feeds" / "ozark-prepper.xml"


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def rebuild_sitemap():
    return sh(["python3", str(ROOT / "rebuild_sitemap.py")])


def collect_pages():
    """Return [(title, url, lastmod)] for content/*.html and root html pages."""
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        if any(x in p.parts for x in (".git", "node_modules", "delivery")):
            continue
        rel = p.relative_to(ROOT).as_posix()
        url = SITE + "/" + rel
        # lastmod from git if available, else file mtime
        try:
            g = sh(["git", "-C", str(ROOT), "log", "-1", "--format=%cI", "--", rel])
            lm = g.stdout.strip()[:19].replace("T", "T") if g.returncode == 0 else ""
        except Exception:
            lm = ""
        if not lm:
            lm = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        # title: <title> or first <h1>
        try:
            t = p.read_text(encoding="utf-8", errors="replace")[:4000]
        except Exception:
            continue
        import re
        m = re.search(r"<title>(.*?)</title>", t, re.S | re.I)
        title = re.sub(r"\s+", " ", m.group(1)).strip() if m else p.stem.replace("-", " ")
        out.append((title, url, lm[:19] + ":00+00:00"))
    return out


def write_feed(pages):
    FEED.parent.mkdir(parents=True, exist_ok=True)
    # only pages that look like guides/content, newest first
    pages = sorted(pages, key=lambda x: x[2], reverse=True)[:40]
    parts = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        "  <title>Ozark Prepper - Guides</title>",
        "  <subtitle>Free guides on water storage, preparedness, and more</subtitle>",
        f"  <link rel=\"self\" href=\"{FEED.as_posix().replace('/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website', SITE)}/feeds/ozark-prepper.xml\"/>",
        f"  <link rel=\"alternate\" href=\"{SITE}/\"/>",
        "  <id>" + SITE + "/</id>",
        "  <updated>" + datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "</updated>",
    ]
    for title, url, lm in pages:
        parts.append("  <entry>")
        parts.append(f"    <title>{title}</title>")
        parts.append(f"    <link rel=\"alternate\" href=\"{url}\"/>")
        parts.append(f"    <id>{url}</id>")
        parts.append(f"    <updated>{lm}</updated>")
        parts.append("  </entry>")
    parts.append("</feed>")
    FEED.write_text("\n".join(parts) + "\n", encoding="utf-8")


def indexnow(urls):
    payload = {"host": "ozarkprepper4-rgb.github.io", "key": KEY,
               "keyLocation": SITE + "/" + KEY + ".txt", "urlList": urls}
    data = json.dumps(payload).encode()
    # api.indexnow.com may not resolve from some networks; Bing's host accepts it
    endpoint = os.environ.get("INDEXNOW_ENDPOINT", "https://www.bing.com/indexnow")
    req = urllib.request.Request(endpoint, data=data,
                                headers={"Content-Type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return r.status, r.read().decode()[:200]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
    except Exception as e:
        return "ERR", str(e)[:300]


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    title, rel = sys.argv[1], sys.argv[2]
    page = ROOT / rel
    if not page.exists():
        print("REFUSING: page not on disk:", rel)
        return 1
    print(rebuild_sitemap().stdout.strip() or "sitemap rebuilt")
    write_feed(collect_pages())
    print("feed written:", FEED.relative_to(ROOT))
    # ping the new page plus the sitemap-known changed pages we just made
    urls = [SITE + "/" + rel]
    status, body = indexnow(urls)
    print("IndexNow:", status, body)
    log = ROOT / "MARKETING_LOG.md"
    with log.open("a", encoding="utf-8") as f:
        f.write(f"\n## {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n")
        f.write(f"- published: {title} ({rel})\n- sitemap: rebuilt\n- feed: updated\n- IndexNow ping: {status}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())