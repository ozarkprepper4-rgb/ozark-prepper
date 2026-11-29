#!/usr/bin/env python3
import sys
import os
import argparse
import urllib.request
import urllib.parse
import json
import re

# Model Mapping (using llama3.2:latest for lightweight, fast local execution)
AUDREY_MODEL = "llama3.2:latest"
BRIDGET_MODEL = "llama3.2:latest"
CHLOE_MODEL = "llama3.2:latest"
DEVON_MODEL = "llama3.2:latest"
EVELYN_MODEL = "llama3.2:latest"
FIONA_MODEL = "llama3.2:latest"

# API URL
OLLAMA_URL = "http://localhost:11434/api/chat"

def call_ollama(model, prompt, system_prompt=None):
    """Call local Ollama instance with robust error handling."""
    data = {
        "model": model,
        "messages": [],
        "options": {
            "temperature": 0.7,
            "top_p": 0.9,
        },
        "stream": False
    }
    if system_prompt:
        data["messages"].append({"role": "system", "content": system_prompt})
    data["messages"].append({"role": "user", "content": prompt})
    
    req = urllib.request.Request(
        OLLAMA_URL, 
        data=json.dumps(data).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            res = json.loads(response.read().decode('utf-8'))
            return res['message']['content']
    except Exception as e:
        print(f"Error calling Ollama model '{model}': {e}", file=sys.stderr)
        return None

# ==========================================
# AGENT SYSTEM PROMPTS & DEFINITIONS
# ==========================================

AUDREY_SYSTEM = """You are Audrey, a highly experienced survivalist, homesteader, and off-grid research agent.
Your goal is to find practical, non-alarmist, and high-value prep topics and create detailed content briefs.
Your tone is practical, experienced, smart, and reassuring. No doomsday fear-mongering.

When given a topic, you output a Content Brief with:
1. Topic Summary: Why this is critical but easy to start.
2. Hook Angles: 3 potential 3-second hook ideas (visual and verbal).
3. Core Educational Points: 3 clear, actionable steps or tips.
4. Call to Action (CTA): Encouraging the viewer to follow, comment, or grab a free guide.
5. Visual Directives: Description of what should be shown on screen during each step.
"""

BRIDGET_SYSTEM = """You are Bridget, a charismatic, authentic, and engaging copywriter.
Your goal is to take a Content Brief from Audrey and write highly engaging, human-like copy.
Your tone is like a trusted neighbor, a practical friend, or an experienced mentor.
Avoid hypey marketing buzzwords (like 'revolutionary', 'game-changer', 'ultimate', 'secrets'). Use simple, conversational, active verbs.

When writing short-form video scripts (Shorts/TikTok/Reels):
- Target length: 30-45 seconds (approx. 80-120 words).
- Start immediately with the hook. No "Hey guys, welcome back to my channel".
- Break into clearly spoken segments with [Visual cues] in brackets.
- Keep sentences short and conversational. Write how people actually talk.
"""

CHLOE_SYSTEM = """You are Chloe, an expert in social media SEO, click-through optimization, and algorithm dynamics.
Your goal is to optimize content for maximum organic reach.
You take Bridget's script or post and optimize it.

Your outputs must include:
1. Optimized Title: 3 SEO-friendly, clickable options.
2. Description: A short, keyword-rich video/post description.
3. Hook Polish: Improve the opening line of the script to make it even more compelling.
4. Tags & Hashtags: 5 high-volume general tags, 5 niche prepper/homestead tags, and 3 brand tags (#OzarkPrepper, #Prepping, #Homesteading).
5. Quick Optimization Tips: 1-2 platform-specific algorithm tips for this piece (e.g., text-on-screen hook, sound suggestions).
"""

DEVON_SYSTEM = """You are Devon, an expert survival author, ebook designer, and technical writer.
Your goal is to write a highly detailed, professional, step-by-step "Field Manual" Ebook/PDF Chapter based on research and content briefs.
Your tone is deeply technical yet easy to understand, practical, and action-oriented.
Provide exact tool lists, step-by-step assembly guides, maintenance logs, and checklists.
Format output cleanly in professional Markdown.
"""

EVELYN_SYSTEM = """You are Evelyn, an expert front-end developer and landing page conversion optimizer.
Your goal is to write a single-file, highly converting, completely self-contained responsive HTML/CSS landing page for the Ozark Prepper brand.
Use a clean, tactical dark theme (dark-green accent `#2d6a4f`, background `#121212`, card `#1e1e1e`, text `#f5f5f5`).
Ensure the layout is clean, beautiful, mobile-friendly, and has an email collection box, ebook download card, and affiliate links placeholder.
Return ONLY valid, clean HTML code inside standard `<html>` tags. No markdown wrappers like ```html - output only the raw HTML text.
"""

FIONA_SYSTEM = """You are Fiona, an expert visual director, prompt engineer, and cinematic graphic artist.
Your goal is to take a topic and write a single, highly descriptive, photorealistic graphic design prompt for FLUX.
The prompt must describe a realistic, high-quality, atmospheric, dramatic scene with gorgeous cinematic lighting, depth of field, and rich textures.
Do NOT use buzzwords like "photorealistic" directly. Instead, describe textures, lighting, camera settings, and scene elements (e.g., "cinematic lighting, shallow depth of field, sharp details, organic textures, volumetric dust particles").
Return ONLY the final prompt string, nothing else. No conversation, no intro, no tags.
"""

# ==========================================
# FILE WRITING UTILITIES
# ==========================================

def sanitize_filename(name):
    return re.sub(r'[^a-zA-Z0-9_\-]', '', name.replace(' ', '_')).lower()

def extract_html(text):
    # Try to extract standard html tags first
    match = re.search(r'(<!DOCTYPE html>|<html.*?>).*?</html>', text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(0)
    # Check for Markdown block wrapper
    match_md = re.search(r'```html\s*(.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
    if match_md:
        return match_md.group(1)
    return text

def download_flux_image(prompt, output_path):
    """Use free Pollinations.ai FLUX API to generate high-quality thumbnail image."""
    print(f"🎨 [Fiona/FLUX] Generating thumbnail image...")
    try:
        encoded_prompt = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1280&height=720&model=flux"
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=60) as response:
            with open(output_path, 'wb') as f:
                f.write(response.read())
        print(f"✅ Thumbnail successfully generated and saved to: {output_path}")
        return True
    except Exception as e:
        print(f"❌ Image generation failed: {e}")
        return False

# ==========================================
# MAIN EXECUTION PIPELINE
# ==========================================

def execute_overkill_pipeline(topic):
    # Ensure folders exist
    os.makedirs("/home/destiny/ozark_prepper/content/images", exist_ok=True)
    os.makedirs("/home/destiny/ozark_prepper/content/ebooks", exist_ok=True)
    os.makedirs("/home/destiny/ozark_prepper/content/websites", exist_ok=True)
    os.makedirs("/home/destiny/Obsidian/Ozark Prepper/images", exist_ok=True)
    
    print(f"\n========================================================")
    print(f"🔥 LAUNCHING OVERKILL MULTI-AGENT PIPELINE FOR: {topic}")
    print(f"========================================================\n")
    
    # 1. Audrey Content Brief
    print("🤖 [Audrey] Compiling Content Research Brief...")
    brief = call_ollama(AUDREY_MODEL, f"Compile a thorough, highly technical Content Brief on: {topic}", AUDREY_SYSTEM)
    if not brief:
        print("❌ Audrey research failed. Aborting.")
        return
        
    # 2. Bridget Script Draft
    print("🤖 [Bridget] Writing Engaging Short-form Script...")
    script_prompt = f"Draft an incredibly engaging 45-second vertical video script based on this research:\n\n{brief}"
    script = call_ollama(BRIDGET_MODEL, script_prompt, BRIDGET_SYSTEM)
    if not script:
        script = "Error: Bridget draft failed."

    # 3. Chloe SEO Package
    print("🤖 [Chloe] Generating Click-Through & SEO Package...")
    seo_prompt = f"Develop optimized titles, metadata, tags, and optimization strategies for this video script:\n\n{script}"
    seo = call_ollama(CHLOE_MODEL, seo_prompt, CHLOE_SYSTEM)
    if not seo:
        seo = "Error: Chloe optimization failed."

    # 4. Devon Ebook Chapter / PDF Writer
    print("🤖 [Devon] Authoring Exhaustive Field Manual Ebook Chapter...")
    ebook_prompt = f"Write a complete, highly technical, step-by-step Field Manual Ebook Chapter (minimum 500 words) on: {topic}. Use the content brief for structure:\n\n{brief}"
    ebook = call_ollama(DEVON_MODEL, ebook_prompt, DEVON_SYSTEM)
    if not ebook:
        ebook = "Error: Devon ebook writing failed."

    # 5. Evelyn Website Landing Page Builder
    print("🤖 [Evelyn] Constructing Responsive HTML Landing Page...")
    web_prompt = f"Build a beautiful, high-converting responsive landing page promoting a free Ebook on: {topic}. The page must look professional and feature an email sign-up box. Integrate styles directly inside a <style> block in the <head>."
    html_page = call_ollama(EVELYN_MODEL, web_prompt, EVELYN_SYSTEM)
    if not html_page:
        html_page = "<!-- Evelyn web design failed -->"
    else:
        html_page = extract_html(html_page)

    # 6. Fiona Image Prompt Design
    print("🤖 [Fiona] Designing FLUX Image Prompt...")
    img_prompt = call_ollama(FIONA_MODEL, f"Create a gorgeous cinematic YouTube thumbnail prompt for the topic: {topic}", FIONA_SYSTEM)
    if not img_prompt:
        img_prompt = f"A rugged outdoor survival setup about {topic}, cinematic lighting, detailed, 4k"
    
    # Save assets
    safe_title = sanitize_filename(topic)
    
    # Write Ebook
    ebook_filename = f"ebook_{safe_title}.md"
    ebook_local = f"/home/destiny/ozark_prepper/content/ebooks/{ebook_filename}"
    ebook_obsidian = f"/home/destiny/Obsidian/Ozark Prepper/{ebook_filename}"
    with open(ebook_local, "w", encoding="utf-8") as f:
        f.write(f"# Ozark Prepper Field Manual: {topic.title()}\n\n{ebook}")
    with open(ebook_obsidian, "w", encoding="utf-8") as f:
        f.write(f"# Ozark Prepper Field Manual: {topic.title()}\n\n{ebook}")
        
    # Write Landing Page HTML
    web_filename = f"landing_{safe_title}.html"
    web_local = f"/home/destiny/ozark_prepper/content/websites/{web_filename}"
    web_obsidian = f"/home/destiny/Obsidian/Ozark Prepper/{web_filename}"
    with open(web_local, "w", encoding="utf-8") as f:
        f.write(html_page)
    with open(web_obsidian, "w", encoding="utf-8") as f:
        f.write(html_page)
        
    # Write Marketing/Video Plan Pack
    pack_filename = f"marketing_pack_{safe_title}.md"
    pack_local = f"/home/destiny/ozark_prepper/content/drafts/{pack_filename}"
    pack_obsidian = f"/home/destiny/Obsidian/Ozark Prepper/{pack_filename}"
    
    full_pack_content = f"""# Ozark Prepper Launch Pack: {topic.title()}
**Status:** DRAFT (Awaiting Neil's Review)
**Target Platform:** YouTube / Shorts / TikTok / Reels

---

## 📽️ Video Production Scripts (Audrey -> Bridget)
### Audrey's Content Brief
{brief}

### Bridget's Charismatic Script Draft
{script}

---

## 📈 Search Engine & Algorithm Optimization (Chloe)
{seo}

---

## 📁 Generated Deliverables:
* **Ebook Chapter:** `{ebook_obsidian}`
* **HTML Landing Page:** `{web_obsidian}`
* **Thumbnail Cover:** `/home/destiny/Obsidian/Ozark Prepper/images/thumbnail_{safe_title}.jpg`
"""
    with open(pack_local, "w", encoding="utf-8") as f:
        f.write(full_pack_content)
    with open(pack_obsidian, "w", encoding="utf-8") as f:
        f.write(full_pack_content)

    # Generate Image Thumbnail
    image_filename = f"thumbnail_{safe_title}.jpg"
    image_local = f"/home/destiny/ozark_prepper/content/images/{image_filename}"
    image_obsidian = f"/home/destiny/Obsidian/Ozark Prepper/images/{image_filename}"
    
    download_flux_image(img_prompt, image_local)
    # Copy to Obsidian
    try:
        import shutil
        shutil.copyfile(image_local, image_obsidian)
    except Exception as e:
        print(f"Could not copy image to Obsidian: {e}")

    print(f"\n🎉 SUCCESS! All overkill assets generated successfully!")
    print(f"- Marketing Pack: {pack_obsidian}")
    print(f"- Ebook Chapter: {ebook_obsidian}")
    print(f"- Landing Page: {web_obsidian}")
    print(f"- Thumbnail: {image_obsidian}")
    print(f"========================================================\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ozark Prepper - Overkill Multi-Agent Launch Pipeline")
    parser.add_argument("--topic", type=str, required=True, help="Topic to run pipeline for")
    args = parser.parse_args()
    
    execute_overkill_pipeline(args.topic)
