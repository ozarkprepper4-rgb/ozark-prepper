import json

with open("/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture/Scripts/loop_decisions.json") as f:
    d = json.load(f)

print("id:", d.get("id"))
print("at:", d.get("at"))
phases = d.get("phases", {})
print("phase count:", len(phases))
for name, info in phases.items():
    print(name, "->", "ok=" + str(info.get("ok")), "attempt=" + str(info.get("attempt", "?")), "result=" + str(info.get("result", ""))[:200])
