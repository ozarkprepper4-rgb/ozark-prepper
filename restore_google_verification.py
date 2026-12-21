#!/usr/bin/env python3
"""Restore the Search Console verification file to its exact original form.

This file must stay plain text: "google-site-verification: ..." and nothing else.
It is not a page, so it has no description, no canonical, no index entry.
"""
from pathlib import Path

p = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/google8d3d58dbd68cb0ed.html")
orig = "google-site-verification: google8d3d58dbd68cb0ed.html\n"
p.write_text(orig, encoding="utf-8")
print("restored:", repr(p.read_text(encoding="utf-8")))