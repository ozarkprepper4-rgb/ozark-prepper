import json
with open('/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture/Tasks/task_queue.json') as f:
    q = json.load(f)
pending = [t for t in q if t.get('status') != 'completed']
print('total tasks:', len(q))
print('pending tasks:', len(pending))
for t in pending:
    print(' ', t.get('id'), t.get('status'), (t.get('task') or '')[:80])
