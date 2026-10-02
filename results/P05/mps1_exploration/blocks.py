import json,sys
def blocks(f):
    d=json.load(open(f)); n=d['n']
    cl=sorted((tuple(range(a,n+1,m)),m) for a,m in d['classes'])
    # greedy: maximal runs (in low-point order) of same size with constant step vector
    bl=[];cur=[cl[0]]
    for c in cl[1:]:
        prev=cur[-1]
        if len(c[0])==len(prev[0]):
            step=tuple(x-y for x,y in zip(c[0],prev[0]))
            if len(cur)==1 or step==cur_step:
                if len(cur)==1: cur_step=step
                cur.append(c); continue
        bl.append(cur); cur=[c]
    bl.append(cur)
    return n,bl
for f in sys.argv[1:]:
    n,bl=blocks(f)
    big=[b for b in bl if len(b)>=3]
    print(f,n,'blocks',len(bl),'len>=3:',len(big),'covering',sum(len(b) for b in big),'of',sum(len(b) for b in bl))
