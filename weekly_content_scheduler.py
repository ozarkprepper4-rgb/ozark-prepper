#!/usr/bin/env python3
import os
import subprocess
import sys

# High-converting prepping topics
TOPICS = [
    "DIY 5-gallon water filter",
    "How to preserve eggs for a year without refrigeration",
    "The simplest backup solar setup for beginners",
    "Starting preps on a tight budget",
    "GRID-DOWN: 10 critical items you must stockpile today",
    "DIY emergency sanitation setup",
    "How to harvest rainwater safely on any budget",
    "The ultimate grid-down medicine cabinet guide",
    "Off-grid security: How to defend your home without power",
    "DIY rocket stove: Cook food with twigs and leaves"
]

def sanitize_filename(name):
    import re
    return re.sub(r'[^a-zA-Z0-9_\-]', '', name.replace(' ', '_')).lower()

def main():
    print("🚀 Running Ozark Prepper Weekly Autonomous Agent Content Scheduler...")
    
    # Directory paths
    obsidian_dir = "/home/destiny/Obsidian/Ozark Prepper"
    os.makedirs(obsidian_dir, exist_ok=True)
    
    # Find next ungenerated topic
    selected_topic = None
    for topic in TOPICS:
        safe_title = sanitize_filename(topic)
        pack_path = f"{obsidian_dir}/marketing_pack_{safe_title}.md"
        if not os.path.exists(pack_path):
            selected_topic = topic
            break
            
    if not selected_topic:
        print("💡 All topics in the current queue have been generated! Restarting queue...")
        # If all are done, just pick the first one or we can add dynamic ones
        selected_topic = TOPICS[0]
        
    print(f"🔥 Next Topic Selected: '{selected_topic}'")
    
    # Run the expanded multi-agent pipeline
    pipeline_script = "/home/destiny/ozark_prepper/run_expanded_pipeline.py"
    python_bin = "/home/destiny/video_env/bin/python3"
    
    try:
        cmd = [python_bin, pipeline_script, "--topic", selected_topic]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(result.stdout)
        
        # Log success to Obsidian
        status_log = f"{obsidian_dir}/Weekly_Content_Status.md"
        with open(status_log, "a", encoding="utf-8") as f:
            f.write(f"\n### ✅ Generated: {selected_topic}\n")
            f.write(f"- **Date:** 2026-07-18\n")
            f.write(f"- **Status:** Top-quality marketing, ebook guide, HTML landing page, and FLUX thumbnail successfully created and saved to Obsidian!\n")
            
        print("🎉 Scheduler execution completed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Pipeline execution failed: {e}")
        print(f"Command output:\n{e.output}")
        print(f"Command error:\n{e.stderr}")
        sys.exit(1)

if __name__ == "__main__":
    main()
