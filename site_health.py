#!/usr/bin/env python3
"""Ozark Prepper site health check. Verifies pages, links, sitemap, and
reads the real signup/revenue logs. Writes a dated report. No accounts needed."""
import subprocess, json, re, os, datetime

BASE = "https://ozarkprepper4-rgb.github.io/ozark-prepper/"
REPO = "/home/destiny/ozark_prepper"
OUT = "/home/destiny/Obsidian/Destiny/Ozark Prepper/Money_Prep/site_health.txt"

def get(url):
    r = subprocess.run(["curl","-s","-o","/dev/null","-w","%{http_code}","-L","--max-time","20",url],
                       capture_output=True, text=True)
    return r.stdout.strip()

def main():
    lines = []
    lines.append(f"Ozark Prepper site health - {datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("=" * 60)

    # 1. sitemap entries + broken check
    s = subprocess.run(["curl","-s","--max-time","20", BASE+"sitemap.xml"], capture_output=True, text=True).stdout
    urls = re.findall(r"<loc>(.*?)</loc>", s)
    broken = []
    for u in urls:
        code = get(u)
        if code != "200":
            broken.append((code, u.replace(BASE, "")))
    lines.append(f"\nSitemap entries: {len(urls)}")
    lines.append(f"Broken URLs: {len(broken)}")
    for c,p in broken:
        lines.append(f"  BROKEN {c}  {p}")

    # 2. key pages
    key_pages = [
        "index.html", "content/newsletter.html", "content/newsletter-thank-you.html",
        "content/free-resources.html", "content/store-water-year.html",
        "content/72-hour-checklist.pdf",
        "content/water-storage-guide.pdf", "content/emergency-plan.pdf",
    ]
    lines.append("\nKey pages:")
    for p in key_pages:
        # pdfs return 200 with content-type application/pdf; pages return text/html
        url = BASE + ("" if p.startswith("index") else p)
        code = get(url)
        lines.append(f"  {code}  {p}")

    # 3. checkout links distinct and live
    idx = open(os.path.join(REPO,"index.html"), encoding="utf-8").read()
    links = re.findall(r'href="(https://buy\.stripe\.com/[A-Za-z0-9]+)"', idx)
    uniq = set(links)
    lines.append(f"\nStorefront Stripe links on page: {len(links)}")
    lines.append(f"Distinct links: {len(uniq)}")
    if len(links) != len(uniq):
        lines.append("  WARNING: duplicate Stripe links present")
    dead = []
    for u in sorted(uniq):
        # HEAD is often blocked by Stripe; use GET with range and accept 200/302
        r = subprocess.run(["curl","-s","-o","/dev/null","-w","%{http_code}","-L","--max-time","15",u],
                           capture_output=True, text=True)
        if r.stdout.strip() not in ("200","302","303"):
            dead.append((r.stdout.strip(), u))
    lines.append(f"Unreachable checkout links: {len(dead)}")
    for c,u in dead:
        lines.append(f"  DEAD {c}  {u}")

    # 4. real signups and sales (only real rows)
    sl = os.path.join(REPO, "..","Obsidian","Destiny","Ozark Prepper","Money_Prep","signup_log.csv")
    rl = os.path.join(REPO, "..","Obsidian","Destiny","Ozark Prepper","Money_Prep","revenue_ledger.csv")
    def count_real(path):
        if not os.path.exists(path): return "log missing"
        n = 0
        for line in open(path, encoding="utf-8"):
            if line.strip().startswith(("2026-","2025-")) and "," in line:
                n += 1
        return n
    lines.append(f"\nReal signups logged: {count_real(sl)}")
    lines.append(f"Real sales logged: {count_real(rl)}")

    # 5. activation status reminder
    lines.append("\nNote: the newsletter form requires one manual activation click")
    lines.append("(FormSubmit 'Activate Form' link in ozarkprepper4@gmail.com).")
    lines.append("Until then, the form is built and tested but not accepting signups.")

    report = "\n".join(lines)
    print(report)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(report + "\n")

if __name__ == "__main__":
    main()
