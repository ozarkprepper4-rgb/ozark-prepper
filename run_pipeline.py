#!/usr/bin/env python3
import sys
import os
import argparse
import urllib.request
import json
import re

# Model Mapping
AUDREY_MODEL = "llama3.2:latest"
BRIDGET_MODEL = "hermes3:latest"
CHLOE_MODEL = "llama3.2:latest"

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
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode('utf-8'))
            return res['message']['content']
    except Exception as e:
        print(f"Error calling Ollama model '{model}': {e}", file=sys.stderr)
        return None

# ==========================================
# AGENT SYSTEM PROMPTS & DEFINITIONS
# ==========================================

# 1. AUDREY (Content Research & Outline Agent)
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

# 2. BRIDGET (Charismatic Copywriter & Scriptwriting Agent)
BRIDGET_SYSTEM = """You are Bridget, a charismatic, authentic, and engaging copywriter. 
Your goal is to take a Content Brief from Audrey and write highly engaging, human-like copy.
Your tone is like a trusted neighbor, a practical friend, or an experienced mentor.
Avoid hypey marketing buzzwords (like 'revolutionary', 'game-changer', 'ultimate', 'secrets'). Use simple, conversational, active verbs.

When writing short-form video scripts (Shorts/TikTok/Reels):
- Target length: 30-45 seconds (approx. 80-120 words).
- Start immediately with the hook. No "Hey guys, welcome back to my channel".
- Break into clearly spoken segments with [Visual cues] in brackets.
- Keep sentences short and conversational. Write how people actually talk.

When writing community posts/emails:
- Write in a friendly, personal, narrative-style format.
- Start with a quick relatable hook or story.
- Detail the actionable solution step-by-step.
- Soft-sell the Ozark Prepper brand and ask an engaging question at the end to drive comments.
"""

# 3. CHLOE (SEO & Optimization Agent)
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

# ==========================================
# PIPELINE EXECUTION
# ==========================================

def sanitize_filename(name):
    return re.sub(r'[^a-zA-Z0-9_\-]', '', name.replace(' ', '_')).lower()

def run_content_pipeline(topic, content_type="script"):
    """Runs Audrey -> Bridget -> Chloe pipeline to generate fully optimized content."""
    print(f"\n🚀 Starting Ozark Prepper content pipeline for topic: '{topic}' ({content_type})")
    
    # Step 1: Audrey Research & Brief
    print("🤖 [Audrey] Analyzing topic and compiling research brief...")
    brief = call_ollama(AUDREY_MODEL, f"Create a detailed content brief for the topic: {topic}", AUDREY_SYSTEM)
    if not brief:
        print("❌ Audrey failed to generate brief.")
        return None
    print("✅ Audrey brief complete.")

    # Step 2: Bridget Script / Post Writing
    print("🤖 [Bridget] Drafting high-engagement copy based on Audrey's brief...")
    if content_type == "script":
        bridget_prompt = f"Write a 30-45 second vertical video script (TikTok/Reels/Shorts) based on this brief:\n\n{brief}"
    else:
        bridget_prompt = f"Write a highly engaging community post (Reddit/Facebook/Forum) based on this brief:\n\n{brief}"
        
    draft = call_ollama(BRIDGET_MODEL, bridget_prompt, BRIDGET_SYSTEM)
    if not draft:
        print("❌ Bridget failed to generate draft.")
        return None
    print("✅ Bridget draft complete.")

    # Step 3: Chloe SEO & Tags Optimization
    print("🤖 [Chloe] Optimizing for search visibility and algorithm hooks...")
    seo_prompt = f"Optimize this content draft for SEO, search keywords, and high CTR:\n\n{draft}"
    optimized = call_ollama(CHLOE_MODEL, seo_prompt, CHLOE_SYSTEM)
    if not optimized:
        print("❌ Chloe failed to optimize content.")
        return None
    print("✅ Chloe optimization complete.")

    # Step 4: Assemble Final Content Page
    title_line = topic.title()
    final_output = f"""# Ozark Prepper Content: {title_line}
**Type:** {content_type.upper()}
**Topic:** {topic}
**Status:** DRAFT (Awaiting Neil's Approval)

---

## 🤖 Audrey's Content Brief & Research
{brief}

---

## ✍️ Bridget's Charismatic Copy (The Draft)
{draft}

---

## 📈 Chloe's SEO & Optimization Pack
{optimized}
"""
    
    # Save files
    safe_topic = sanitize_filename(topic)
    filename = f"{content_type}_{safe_topic}.md"
    
    # Save to local drafts folder
    local_path = os.path.join("/home/destiny/ozark_prepper/content/drafts", filename)
    with open(local_path, "w") as f:
        f.write(final_output)
    print(f"💾 Saved draft to local folder: {local_path}")
    
    # Save to Obsidian folder for Neil's review
    obsidian_path = os.path.join("/home/destiny/Obsidian/Ozark Prepper", filename)
    with open(obsidian_path, "w") as f:
        f.write(final_output)
    print(f"💾 Synced draft to Obsidian: {obsidian_path}")
    
    return local_path, obsidian_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ozark Prepper - Multi-Agent Content & Marketing Pipeline")
    parser.add_argument("--topic", type=str, help="Topic for content generation")
    parser.add_argument("--type", type=str, choices=["script", "post"], default="script", help="Type of content (script or community post)")
    parser.add_argument("--all", action="store_true", help="Generate a comprehensive launch pack of predefined high-yield topics")
    
    args = parser.parse_args()
    
    # Check if Ollama is running
    try:
        urllib.request.urlopen("http://localhost:11434", timeout=5)
    except Exception:
        print("❌ Error: Ollama is not running. Please start Ollama first (e.g., `ollama serve`).", file=sys.stderr)
        sys.exit(1)
        
    if args.all:
        launch_topics = [
            ("DIY 5-gallon water filter", "script"),
            ("3 survival crops that require zero maintenance", "script"),
            ("How to preserve eggs for a year without refrigeration", "script"),
            ("The simplest backup solar setup for beginners", "script"),
            ("Starting preps on a tight $50 budget", "script"),
            ("Community Guide: Grid-down water security step-by-step", "post"),
            ("Community Guide: The true cost of off-grid homesteading", "post"),
            ("Community Guide: 5 traditional skills you must master today", "post")
        ]
        
        print(f"🎬 Starting comprehensive launch pack pipeline ({len(launch_topics)} pieces of content)")
        success_count = 0
        for topic, c_type in launch_topics:
            try:
                run_content_pipeline(topic, c_type)
                success_count += 1
            except Exception as e:
                print(f"❌ Failed to run pipeline for '{topic}': {e}", file=sys.stderr)
                
        print(f"\n🏆 Launch pack pipeline complete! Successfully generated {success_count}/{len(launch_topics)} files.")
        
    elif args.topic:
        run_content_pipeline(args.topic, args.type)
    else:
        parser.print_help()
        sys.exit(0)
