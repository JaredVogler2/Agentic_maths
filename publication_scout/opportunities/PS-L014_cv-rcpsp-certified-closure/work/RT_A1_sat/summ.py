import json,sys
for f in sys.argv[1:]:
    print(f)
    for l in open(f): o=json.loads(l); print(' ',o['name'],o['lit'],'T=',o['T'],o['status'],o['wall'],o.get('test',''))
