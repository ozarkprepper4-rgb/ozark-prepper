#!/usr/bin/env python3
"""Produce a test-mode practice PDF deliverable for the Home Backup Prep Checklist.
Test mode only: no real money, no publication. Stdlib-only minimal PDF.
"""
import hashlib

OUT = "/home/destiny/Obsidian/Destiny/ozark_prepper/delivery/ebooks/ozark_prepper_emergency_checklist_practice_test.pdf"

# Condensed checklist content (from the source .md).
LINES = [
    "OZARK PREPPER - HOME BACKUP PREP CHECKLIST",
    "Test Mode Practice Deliverable - no real money, no charges.",
    "Print it, keep it on the fridge, and follow the 3-minute rule.",
    "",
    "BEFORE THE STORM - 10 steps",
    "1  Pick one backup power station ($250-$450).",
    "2  Read the manual before plugging in.",
    "3  Check the burn-ban status.",
    "4  Clear one fridge drawer; store water (1 gal/person/day).",
    "5  Charge phones, batteries, power station, flashlights.",
    "",
    "DURING / AFTER - quick rules",
    "A power outage is not the moment to figure out a plan.",
    "The one thing to do first: one small, listed backup power station.",
    "NEVER modify commercial power cables; use only UL-listed gear.",
]

def build_stream(lines):
    out = []
    y = 720
    for ln in lines:
        safe = ln.replace("(", "\\050").replace(")", "\\051")
        out.append("BT /F1 12 Tf 72 %d Td (%s) Tj ET" % (y, safe))
        y -= 16
    return " ".join(out) + " Tj ET"

def build_pdf(body):
    font_obj = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    page_obj = b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>"
    pages_obj = b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"
    cat_obj = b"<< /Type /Catalog /Pages 2 0 R >>"
    stream = body.encode("latin-1")
    length_obj = b"<< /Length %d >>" % len(stream)
    parts = []
    parts.append(b"%PDF-1.4\n")
    parts.append(b"1 0 obj\n" + cat_obj + b"\nendobj\n")
    parts.append(b"2 0 obj\n" + pages_obj + b"\nendobj\n")
    parts.append(b"3 0 obj\n" + page_obj + b"\nendobj\n")
    parts.append(b"4 0 obj\n" + length_obj + b"\nstream\n" + stream + b"\nendstream\nendobj\n")
    parts.append(b"5 0 obj\n" + font_obj + b"\nendobj\n")
    xref = b"xref\n0 6\n0000000000 65535 f \n"
    for i in range(1, 6):
        # compute offset as we go
        pass
    # offsets are the running lengths before each object; record them via a helper
    return None

def build_pdf2(lines):
    font_obj = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    page_obj = b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>"
    pages_obj = b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"
    cat_obj = b"<< /Type /Catalog /Pages 2 0 R >>"
    stream = build_stream(lines).encode("latin-1")
    length_obj = b"<< /Length %d >>" % len(stream)
    parts = []
    parts.append(b"%PDF-1.4\n")
    offsets = {}
    offsets[1] = len(b"".join(parts))
    parts.append(b"1 0 obj\n" + cat_obj + b"\nendobj\n")
    offsets[2] = len(b"".join(parts))
    parts.append(b"2 0 obj\n" + pages_obj + b"\nendobj\n")
    offsets[3] = len(b"".join(parts))
    parts.append(b"3 0 obj\n" + page_obj + b"\nendobj\n")
    offsets[4] = len(b"".join(parts))
    parts.append(b"4 0 obj\n" + length_obj + b"\nstream\n" + stream + b"\nendstream\nendobj\n")
    offsets[5] = len(b"".join(parts))
    parts.append(b"5 0 obj\n" + font_obj + b"\nendobj\n")
    xref = b"xref\n0 6\n0000000000 65535 f \n"
    for i in range(1, 6):
        xref += b"%010d 00000 n \n" % offsets[i]
    trailer = b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (offsets[5] + len(b"5 0 obj\n" + font_obj + b"\nendobj\n"))
    return b"".join(parts) + xref + trailer

pdf_bytes = build_pdf2(LINES)
with open(OUT, "wb") as f:
    f.write(pdf_bytes)

print("WROTE:", OUT)
print("SIZE:", len(pdf_bytes), "bytes")
print("SHA256:", hashlib.sha256(pdf_bytes).hexdigest())
