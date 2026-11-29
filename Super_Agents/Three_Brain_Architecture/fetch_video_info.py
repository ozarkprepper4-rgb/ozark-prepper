#!/usr/bin/env python3
"""Fetch video info and transcript for CNbnk9pPltkw or any video ID."""
import urllib.request
import re
import json
import sys

video_id = sys.argv[1] if len(sys.argv) > 1 else 'rkfiePPltkw'
url = f'https://www.youtube.com/watch?v={video_id}'

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30) as response:
    html = response.read().decode('utf-8', errors='ignore')

# Find ytInitialData (JSON blob with video details)
yt_initial = re.search(r'ytInitialData = (\{.*?\});', html, re.DOTALL)
if yt_initial:
    print('Found ytInitialData, size:', len(yt_initial.group(1)))
    data = yt_initial.group(1)
    # Extract title
    title_m = re.search(r'"videoDetails":\{"title":"([^"]+)"', data)
    if title_m:
        print('Title:', title_m.group(1))
    # Extract description
    desc_m = re.search(r'"shortDescription":"([^"]+)"', data)
    if desc_m:
        print('Description (short):', desc_m.group(1)[:200])
else:
    print('No ytInitialData found')

# Try to find transcript URLs
transcript_urls = re.findall(r'https://[^"\']*transcript[^"\']*', html)
if transcript_urls:
    print('Transcript URLs:', transcript_urls[:3])

print('Done processing video ID:', video_id)
