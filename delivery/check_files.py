import sys, os
sys.path.insert(0, '/home/destiny/ozark_prepper/delivery')
import deliver_watcher as dw
EB = '/home/destiny/ozark_prepper/delivery/ebooks'
for prod in ['bundle', 'solar', 'tight budget', 'eggs', 'woodsman', 'water filter', 'checklist']:
    stems = dw.files_for(prod)
    print('product', prod, '->', stems)
missing = []
for prod in ['bundle', 'solar', 'tight budget', 'eggs', 'woodsman', 'water filter', 'checklist']:
    stems = dw.files_for(prod)
    if not stems:
        print('NO MAP for', prod)
        continue
    for s in stems:
        if not os.path.exists(os.path.join(EB, s + '.pdf')):
            missing.append((prod, s, '.pdf'))
        if not os.path.exists(os.path.join(EB, s + '.epub')):
            missing.append((prod, s, '.epub'))
print('missing files:', missing if missing else 'NONE')
