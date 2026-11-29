import json

d = json.load(open('/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture/Scripts/loop_decisions.json'))
print('Latest decision id:', d['id'])
print('Phases:', list(d['phases'].keys()))
print('Queue task count:', len(json.load(open('/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture/Tasks/task_queue.json'))))
print('Recovery needed:', d['recovery_was_needed'])
print('Verify status:', d['verify']['status'])
print('Verify checks:')
for c in d['verify']['checks']:
    print(' ', c['phase'], 'OK' if c['ok'] else 'FAIL', '|', str(c['detail'])[:80])
