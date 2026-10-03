import json,sys
c=json.load(open(sys.argv[1])); p=c['p']; depth=int(sys.argv[2]) if len(sys.argv)>2 else 6
names={i:f"u{i}(p={p[i]})" for i in range(len(p))}
sizes=set()
def walk(n,ind,d,lab):
    if n is None: print(' '*ind+lab+'STOP'); return
    sizes.add(len(n['test']))
    if d<=depth: print(' '*ind+lab+'test '+'{'+','.join(names[i] for i in n['test'])+'}')
    walk(n['neg'],ind+2,d+1,'-: ') if d<depth else walk2(n['neg'])
    walk(n['pos'],ind+2,d+1,'+: ') if d<depth else walk2(n['pos'])
def walk2(n):
    if n: sizes.add(len(n['test'])); walk2(n['neg']); walk2(n['pos'])
walk(c['tree'],0,0,'')
print('test sizes used anywhere:',sorted(sizes))
