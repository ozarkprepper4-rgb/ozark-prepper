#!/usr/bin/env python3
"""Convert clean book markdown to styled PDFs via pandoc + headless Chrome."""
import os, subprocess

OUT = "/home/destiny/ozark_prepper/ebooks_build"
TITLES = {
    1: "The Simplest Backup Solar Setup for Beginners",
    2: "Starting Preps on a Tight Budget",
    3: "How to Preserve Eggs for a Year Without Refrigeration",
    4: "Arkansas Woodsman's Field Manual",
    5: "DIY 5-Gallon Water Filter",
}

CSS = """
@page { margin: 22mm 19mm; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 12pt; line-height: 1.5; color: #1a1a1a; }
h1 { font-size: 24pt; color: #1e3a1e; border-bottom: 3px solid #2e5d2e; padding-bottom: 8px; }
h2 { font-size: 16pt; color: #1e3a1e; margin-top: 22px; border-bottom: 1px solid #bbb; padding-bottom: 4px; }
h3 { font-size: 13pt; color: #2e5d2e; }
em:first-child { display: block; margin: 6px 0 18px 0; color: #444; font-size: 10.5pt; }
blockquote { border-left: 4px solid #2e5d2e; margin: 12px 0; padding: 4px 14px; background: #f4f7f4; }
code, pre { background: #f0f0ec; border-radius: 4px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #999; padding: 5px 8px; }
th { background: #e6ece6; }
hr { border: 0; border-top: 2px solid #2e5d2e; margin: 24px 0; }
li { margin: 4px 0; }
"""

for n, title in TITLES.items():
    md = os.path.join(OUT, "Book_%d_clean.md" % n)
    html = os.path.join(OUT, "Book_%d.html" % n)
    pdf = os.path.join(OUT, "Ozark_Prepper_Book_%d.pdf" % n)
    subprocess.run(["pandoc", md, "-f", "markdown", "-t", "html5", "-s",
                    "--metadata", "title=%s — Ozark Prepper" % title,
                    "-c", "style.css", "-o", html], check=True)
    # inline the CSS so chrome sees it
    body = open(html).read()
    body = body.replace("</head>", "<style>%s</style></head>" % CSS)
    open(html, "w").write(body)
    r = subprocess.run(["google-chrome", "--headless", "--disable-gpu",
                        "--no-sandbox", "--no-pdf-header-footer",
                        "--print-to-pdf=" + pdf, html],
                       capture_output=True, text=True, timeout=120)
    ok = os.path.exists(pdf) and os.path.getsize(pdf) > 20000
    print("Book %d: %s (%d bytes) rc=%d" % (n, "OK" if ok else "FAIL",
          os.path.getsize(pdf) if os.path.exists(pdf) else 0, r.returncode))
    if not ok:
        print(r.stderr[-500:])
