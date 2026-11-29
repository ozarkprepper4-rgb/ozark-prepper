import json
with open('/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture/Scripts/loop_decisions.json') as f:
    data = json.load(f)

print("Top-level keys:", list(data.keys()))
print()
print("Phases keys:", list(data.get("phases", {}).keys()))
print()
# Check queue_task phase
phases = data.get("phases", {})
for k, v in phases.items():
    print(k, "->", json.dumps(v)[:200])
print()
print("Queue task in phases:", "queue_task" in phases)
print("Recover was needed:", data.get("recovery_was_needed"))
