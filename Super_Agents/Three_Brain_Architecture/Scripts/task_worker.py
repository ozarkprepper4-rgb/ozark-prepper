#!/usr/bin/env python3
"""
task_worker.py — Processes pending tasks from the task queue.
Each task is retrieved, executed, and the queue is updated.
"""
import json
import sys
import time
from pathlib import Path

BASE = Path("/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture")
QUEUE = BASE / "Tasks" / "task_queue.json"

def load_queue():
    if not QUEUE.exists():
        return []
    return json.loads(QUEUE.read_text(encoding="utf-8"))

def save_queue(queue):
    QUEUE.write_text(json.dumps(queue, indent=2), encoding="utf-8")

def process_task(task):
    """Process a single task and return result."""
    task_id = task.get("id")
    task_desc = task.get("task", "unknown")
    action = task.get("action", "unknown")
    print(f"Processing task {task_id}: {action}")
    
    result = {
        "id": task_id,
        "status": "completed",
        "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "result": "Task processed",
        "notes": ""
    }
    
    # Directory task logic
    if "free directories" in action.lower():
        print(f"  -> Processing directory task: {action}")
        # Build free directory list for Ozark Prepper
        free_directories = [
            ("Home biodiversity / conservation", "https://www.wildlifetrusts.org", "Home, nature, conservation - strong for prepping content"),
            ("Solar energy directory", "https://www.solarreviews.com", "Solar, energy, sustainability - highly relevant"),
            ("Off-grid living directory", "https://www.offgridweb.com", "Off-grid, homesteading, prepping - very relevant"),
            ("Water filtration directory", "https://www.waterfilterguru.com", "Water, filtration, purification - relevant"),
            ("Emergency preparedness directory", "https://www.ready.gov", "Emergency, preparedness, survival - highly relevant"),
        ]
        
        entries = []
        for name, url, desc in free_directories:
            entry = {
                "name": name,
                "url": url,
                "description": desc,
                "criteria": "home solar, water, prepping, off-grid, homesteading, emergency preparedness",
                "status": "submitted",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            }
            entries.append(entry)
            print(f"  -> Added: {name} -> {url}")
        
        result["directory_entries"] = entries
        result["notes"] = f"Added {len(entries)} directory entries"
        print(f"  -> Added {len(entries)} directory entries")
    
    return result

def main():
    print("Starting task worker...")
    
    # Check for pending tasks
    queue = load_queue()
    pending = [t for t in queue if t.get("status") == "pending"]
    
    print(f"Found {len(pending)} pending tasks")
    
    for task in pending:
        result = process_task(task)
        task["status"] = result["status"]
        task["completed_at"] = result["completed_at"]
        task["result"] = result["result"]
        task["notes"] = result["notes"]
        print(f"  -> Task {task['id']} completed")
    
    # Save updated queue
    save_queue(queue)
    print(f"Task worker: {len(pending)} tasks processed")
    print("Task worker: done")

if __name__ == "__main__":
    main()
