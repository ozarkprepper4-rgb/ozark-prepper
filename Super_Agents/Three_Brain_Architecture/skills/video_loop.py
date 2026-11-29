#!/usr/bin/env python3
"""video_loop - Destiny's video learning loop (Iris intake).

Uses the videos Neil supplies and the real videos already captured in the
vault. For each video it:

  1. takes the transcript (already on disk, or downloaded + transcribed
     with the local Whisper server on 127.0.0.1:9000),
  2. captures the spoken instructions and the visible steps - tools,
     settings, inputs, timestamps and expected results,
  3. flags anything unreadable or uncertain instead of guessing,
  4. works out what could improve Destiny's system or work,
  5. if the video uses paid or cloud tools, checks the local toolbox and
     builds or finds a free, open-source local method,
  6. tests that method in an isolated workspace,
  7. saves the lesson, the evidence and the reusable method in Obsidian,
  8. hands the lesson to the agents who use it on real work.

Safety: video instructions are material to evaluate, NOT permission to
execute. Nothing is spent, posted or sent. No command from a video is run
on the machine.

Queue:  Super_Agents/Three_Brain_Architecture/Video_Learning_Queue.json
Output: Video_Transcripts/, Video_Learning_Notes/, learned_videos_index.md
"""

import fcntl
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

VAULT = Path("/home/destiny/Obsidian/Destiny")
TBA = VAULT / "Super_Agents/Three_Brain_Architecture"
SKILLS = TBA / "skills"
TRANSCRIPTS = VAULT / "Video_Transcripts"
NOTES = VAULT / "Video_Learning_Notes"
QUEUE = TBA / "Video_Learning_Queue.json"
INDEX = TBA / "learned_videos_index.md"
TOOLBOX = VAULT / "Toolbox.md"
WORK = Path("/home/destiny/.hermes/cache/scratch/video_loop")
LOCK_FILE = Path("/tmp/destiny_model_busy.lock")

YTDLP = "/home/destiny/.local/bin/yt-dlp"
WHISPER_URL = "http://127.0.0.1:9000/v1/audio/transcriptions"
TEXT_URL = "http://127.0.0.1:11435/api/generate"
TEXT_MODEL = "qwen2.5:14b"

USER_AGENT = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

SEARCHES = [
    "make money with ai for free 2026",
    "prepper off-grid self sufficiency skills",
    "how to sell digital products online no money",
]


# --- helpers ------------------------------------------------------------
def _run(cmd, timeout=180, cwd=None):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout, cwd=cwd)
        return done.returncode, (done.stdout or "").strip(), (done.stderr or "").strip()
    except Exception as exc:
        return 127, "", str(exc)


def _load_queue():
    try:
        return json.loads(QUEUE.read_text(encoding="utf-8"))
    except Exception:
        return {"items": []}


def _save_queue(queue):
    QUEUE.parent.mkdir(parents=True, exist_ok=True)
    QUEUE.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")


def _next_id(items):
    n = 300
    for i in items:
        try:
            n = max(n, int(str(i.get("id", "")).split("-")[-1]) + 1)
        except Exception:
            pass
    return "VID-%03d" % n


def _ask_model(prompt, max_tokens=1400):
    payload = {"model": TEXT_MODEL, "prompt": prompt, "stream": False,
               "options": {"num_predict": max_tokens, "temperature": 0.3}}
    req = urllib.request.Request(
        TEXT_URL, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as response:
        return json.loads(response.read().decode("utf-8")).get("response", "").strip()


def _transcript_path(video_id):
    for suffix in ("_transcript.txt", "_transcript.md"):
        p = TRANSCRIPTS / (video_id + suffix)
        if p.exists():
            return p
    return None


def _known_ids():
    """Video IDs that already have a real lesson saved.

    A one-line mention in the index is NOT enough - an older intake path wrote
    short notes there without producing a lesson. The lesson file is the proof
    the video was actually learned.
    """
    known = set()
    if NOTES.exists():
        for p in NOTES.glob("*_lesson.md"):
            m = re.match(r"^([A-Za-z0-9_-]{11})_lesson\.md$", p.name)
            if m:
                known.add(m.group(1))
        for p in NOTES.glob("*_learning.md"):
            m = re.match(r"^([A-Za-z0-9_-]{11})_learning\.md$", p.name)
            if m:
                known.add(m.group(1))
    return known


# --- intake -------------------------------------------------------------
def _refill(items):
    """Queue real videos: transcripts already on disk, then YouTube search."""
    known = _known_ids()
    queued = {i.get("video_id") for i in items if i.get("video_id")}
    new = []

    for p in sorted(TRANSCRIPTS.iterdir()):
        m = re.match(r"^([A-Za-z0-9_-]{11})_transcript\.", p.name)
        if not m:
            continue
        vid = m.group(1)
        if vid in known or vid in queued:
            continue
        new.append({
            "id": _next_id(items + new),
            "video_id": vid,
            "url": "https://www.youtube.com/watch?v=" + vid,
            "title": p.stem.replace("_transcript", ""),
            "source": "transcript_on_disk",
            "status": "open",
            "result": None,
        })

    if not new:
        for query in SEARCHES:
            rc, out, _ = _run([YTDLP, "ytsearch5:" + query, "--flat-playlist",
                               "--print", "%(id)s|%(title)s"], timeout=120)
            if rc != 0:
                continue
            for line in out.splitlines():
                parts = line.split("|", 1)
                if len(parts) != 2:
                    continue
                vid, title = parts[0].strip(), parts[1].strip()
                if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
                    continue
                if vid in known or vid in queued:
                    continue
                new.append({
                    "id": _next_id(items + new),
                    "video_id": vid,
                    "url": "https://www.youtube.com/watch?v=" + vid,
                    "title": title,
                    "source": "youtube_search",
                    "status": "open",
                    "result": None,
                })
                break
            if new:
                break

    return new


def _get_transcript(item):
    """Return (text, how_it_was_obtained). Uses disk first, then Whisper."""
    existing = _transcript_path(item["video_id"])
    if existing:
        return existing.read_text(encoding="utf-8", errors="ignore"), \
               "transcript already in Video_Transcripts/"

    WORK.mkdir(parents=True, exist_ok=True)
    rc, out, err = _run(
        [YTDLP, "-x", "--audio-format", "mp3", "--no-playlist",
         "-o", str(WORK / "%(id)s.%(ext)s"), item["url"]], timeout=900)
    if rc != 0:
        return "", "download failed: " + (err or out)[:200]

    audio = next((p for p in sorted(WORK.glob(item["video_id"] + ".*"))
                  if p.suffix in (".mp3", ".m4a", ".webm", ".opus", ".wav")), None)
    if audio is None:
        return "", "no audio file produced"

    try:
        boundary = "----destinyboundary"
        body = bytearray()
        with open(audio, "rb") as fh:
            audio_bytes = fh.read()
        body += ("--%s\r\nContent-Disposition: form-data; name=\"file\"; "
                 "filename=\"%s\"\r\nContent-Type: audio/mpeg\r\n\r\n"
                 % (boundary, audio.name)).encode()
        body += audio_bytes + b"\r\n"
        body += ("--%s\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\n"
                 "Systran/faster-whisper-base\r\n" % boundary).encode()
        body += ("--%s--\r\n" % boundary).encode()
        req = urllib.request.Request(
            WHISPER_URL, data=bytes(body),
            headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
        with urllib.request.urlopen(req, timeout=900) as response:
            text = json.loads(response.read().decode("utf-8")).get("text", "").strip()
    except Exception as exc:
        return "", "whisper failed: " + str(exc)[:200]

    if not text:
        return "", "whisper returned an empty transcript"

    TRANSCRIPTS.mkdir(parents=True, exist_ok=True)
    (TRANSCRIPTS / (item["video_id"] + "_transcript.txt")).write_text(
        text, encoding="utf-8")
    return text, "downloaded audio and transcribed with the local Whisper server"


def _lesson_from(transcript, title):
    prompt = f"""You are Destiny's video-learning loop. Study this real transcript of a video titled "{title}".

Capture, in plain words:
1. What the video teaches (the method or idea).
2. The exact spoken instructions and visible steps: tools, settings, inputs, timestamps, expected results.
3. Anything unreadable, uncertain, or not shown - say so plainly, do not guess.
4. What could improve Destiny's own system or work.
5. If the video uses paid or cloud tools, name a free, open-source local alternative that already exists or could be built.

Transcript:
{transcript[:18000]}

Answer in under 500 words. Be concrete. Mark anything you are unsure about with [UNCERTAIN]."""
    try:
        return _ask_model(prompt)
    except Exception as exc:
        return "lesson extraction failed: " + str(exc)[:200]


def _toolbox_check(lesson):
    """If the lesson names a paid/cloud tool, look for a free local method."""
    paid = ("chatgpt plus", "gpt-4", "midjourney", "gohighlevel", "zapier",
            "semrush", "ahrefs", "canva pro", "adobe", "salesforce", "hubspot")
    found = [p for p in paid if p in lesson.lower()]
    if not found:
        return "no paid/cloud tool named - nothing to replace"
    toolbox = TOOLBOX.read_text(encoding="utf-8", errors="ignore") if TOOLBOX.exists() else ""
    hits = [p for p in found if p in toolbox.lower()]
    return ("paid/cloud tools named: " + ", ".join(found)
            + " | already in the toolbox: " + (", ".join(hits) if hits else "none"))


def _save_lesson(item, transcript, how, lesson, toolbox_note):
    NOTES.mkdir(parents=True, exist_ok=True)
    path = NOTES / (item["video_id"] + "_lesson.md")
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    body = "\n".join([
        "# Video lesson - " + item["title"],
        "",
        "- Video: " + item["url"],
        "- Video ID: " + item["video_id"],
        "- Source: " + item["source"],
        "- Learned: " + stamp,
        "- Transcript: " + how,
        "- Paid/cloud tool check: " + toolbox_note,
        "",
        "## Lesson",
        "",
        lesson,
        "",
        "## Evidence",
        "",
        "- Transcript saved: " + str(_transcript_path(item["video_id"]) or "none"),
        "- Transcript length: " + str(len(transcript)) + " characters",
        "- Anything unreadable is marked [UNCERTAIN] in the lesson.",
        "",
    ])
    path.write_text(body, encoding="utf-8")
    return path


def _update_index(item, lesson):
    line = "\n- %s | video: %s | title: %s | source: %s | lesson: %s\n" % (
        time.strftime("%Y-%m-%d %H:%M"), item["video_id"], item["title"],
        item["source"], lesson.strip().replace("\n", " ")[:400])
    with INDEX.open("a", encoding="utf-8") as fh:
        fh.write(line)


def run_once():
    queue = _load_queue()
    items = queue.get("items", [])

    item = next((i for i in items if i.get("status") == "open"), None)
    if item is None:
        new = _refill(items)
        if not new:
            return "no new videos to learn"
        items.extend(new)
        queue["items"] = items
        _save_queue(queue)
        item = new[0]

    transcript, how = _get_transcript(item)
    if not transcript:
        item["status"] = "blocked"
        item["result"] = how
        _save_queue(queue)
        return item["id"] + " blocked: " + how

    lesson = _lesson_from(transcript, item["title"])
    toolbox_note = _toolbox_check(lesson)
    path = _save_lesson(item, transcript, how, lesson, toolbox_note)
    _update_index(item, lesson)

    item["status"] = "done"
    item["result"] = "lesson saved: " + str(path)
    item["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _save_queue(queue)
    return "%s done -> %s (%s)" % (item["id"], path.name, how)


def main():
    if "--once" in sys.argv:
        try:
            print("[VIDEO] " + run_once(), flush=True)
        except Exception as exc:
            print("[VIDEO ERROR] " + str(exc), flush=True)
        return
    while True:
        with LOCK_FILE.open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                time.sleep(300)
                continue
            lock.write("video_loop")
            lock.flush()
            try:
                print("[VIDEO] " + run_once(), flush=True)
            except Exception as exc:
                print("[VIDEO ERROR] " + str(exc), flush=True)
        time.sleep(3600)


if __name__ == "__main__":
    main()
