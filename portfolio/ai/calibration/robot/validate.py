"""Independent check of the primal and dual bounds saved in plans/.
No optimizer, scientific package, network or source downloads needed.
"""
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
import csv

HERE=Path(__file__).resolve().parent
DATA=HERE/'plans'
CORNERS={
 'verdict':[(0,0),(389,64)],
 'task':[(0,0),(5,5),(8,7),(15,11),(81,42),(102,48),(199,57),(235,59),
         (299,62),(334,63),(389,64)],
 'score':[(0,0),(34,34),(39,38),(46,43),(49,45),(55,48),(62,51),(67,53),
          (70,54),(78,56),(87,58),(97,60),(108,62),(114,63),(122,64),(389,64)],
 'run':[(0,0),(61,61),(67,64),(389,64)]}


def table(level):
    detail=('verdict','task','score','run').index(level)
    c=defaultdict(lambda:[0,0])
    with (HERE/'pairs.csv').open() as f:
        for r in csv.DictReader(f):
            group=(r['task'] if detail>0 else '',int(r['run']) if detail==3 else 0)
            u=(int(r['a']),F(r['p_a']) if detail>=2 else F(0))
            v=(int(r['b']),F(r['p_b']) if detail>=2 else F(0))
            x=c[group,u,v]
            x[0]+=int(r['attempts'])
            x[1]+=int(r['failures'])
    return [(g,u,v,*c[g,u,v]) for g,u,v in sorted(c)]


def feasible(rows,y):
    check=Counter()
    assert len(rows)==len(y)
    for (g,u,v,n,h),a in zip(rows,y):
        assert 0<=a<=n
        check[g,0,u]+=a-h
        check[g,1,v]+=a-h
    assert not any(check.values())


def verify_lower(rows,y,which,goal):
    # y is a feasible fractional assignment from the adjacent segment.
    # The achieved objective equals the guaranteed value when residual
    # arcs for this particular objective have no negative-cost cycle.
    assert sum(x*z for x,z in zip(y,which,strict=True))==goal
    dist=defaultdict(int)
    for g in sorted({row[0] for row in rows}):
        arcs=[]
        for j,(t,u,v,n,h) in enumerate(rows):
            if t!=g:
                continue
            a=(0,u)
            b=(1,v)
            if y[j]<n:
                arcs.append((a,b,which[j]))
            if y[j]:
                arcs.append((b,a,-which[j]))
        # Dynamic programming from all vertices with zero initial costs,
        # using one additional arc per pass.
        V=set(x for r in arcs for x in r[:2])
        dist={v:0 for v in V}
        for _ in V:
            nxt=dist.copy()
            for u,v,c in arcs:
                nxt[v]=min(nxt[v],dist[u]+c)
            if nxt==dist:
                break
            dist=nxt
        else:
            raise AssertionError('Negative residual cycle')
        assert all(dist[v]<=dist[u]+c for u,v,c in arcs)


def check_segments(level):
    rows=table(level)
    assert sum(x[3] for x in rows)==1472
    corners=CORNERS[level]
    files=defaultdict(dict)
    with (DATA/(level+'_certificate.csv')).open() as f:
        for r in csv.DictReader(f):
            x=(int(r['left']),int(r['value']))
            v=(int(r['right']),int(r['nextvalue'])) if r['right'] else None
            assert x in corners and v==(corners+[None])[corners.index(x)+1]
            j=int(r['row'])
            assert j not in files[x] and 0<=j<len(rows)
            files[x][j]=int(r['selected']),F(r['failures'] or 0)
    assert set(files)==set(corners)
    schedules={}
    for x,d in files.items():
        s=[d.get(i,(0,0))[0] for i in range(len(rows))]
        assert all(0<=z<=r[1][0] for r,z in zip(rows,s))
        assert sum(r[3]*z for r,z in zip(rows,s))==x[0]
        schedules[x]=s
    for a,b in zip(corners,corners[1:]):
        y=[files[a].get(i,(0,0))[1] for i in range(len(rows))]
        feasible(rows,y)
        lo,hi=a[0],b[0]
        t=F(b[1]-a[1],hi-lo)
        assert 0<=t<=1
        penalty=sum(max(0,f-t*r[3]) for r,f in zip(rows,y) if r[1][0])
        # Every hidden permutation of the attempts within a score pair is
        # allowed. Use uniform per-entry fractional weight y_i / n_i.
        for z in [a,b]:
            assert penalty==z[1]-t*z[0]
            verify_lower(rows,y,schedules[z],z[1])
    if level=='score':
        cert={(t,str(pa),str(b),str(pb)):n
              for ((t,run),(a,pa),(b,pb),n,h),d in zip(rows,schedules[39,38]) if d}
        with (DATA/'score_39.csv').open() as f:
            recipe=list(csv.reader(f))[1:]
        assert len(recipe)==len(cert)
        for t,p,b,q,n in recipe:
            assert cert.pop((t,p,b,q))==int(n)
        assert not cert
    return len(corners)-1


def cell_floor(q,n,review):
    # Minimal catch for q failures in n slots. Entries unlisted on every
    # ticket come first, then those visited by fewest tickets.
    assert len(review)<=n
    return sum(sorted(review)[:max(0,q+len(review)-n)])


def check_tickets(m,goal):
    original=table('task')
    counts={(g[0],v[0]):n for g,u,v,n,h in original if u[0]}
    tickets=defaultdict(set)
    bycell=defaultdict(Counter)
    with (DATA/f'task_{m}.csv').open() as f:
        for i,t,b,p in list(csv.reader(f))[1:]:
            key=t,int(b)
            assert 1<=int(p)<=counts[key]
            assert 1<=int(i)<=m and (*key,int(p)) not in tickets[int(i)]
            tickets[int(i)].add((*key,int(p)))
            bycell[key][int(p)]+=1
    assert len(tickets)==m and {len(s) for s in tickets.values()}=={39}
    total=0
    for task in sorted({k[0] for k in counts}):
        n=Counter()
        h=Counter()
        for (t,r),(a,_),(b,_),c,f in original:
            if t==task:
                n[a,b]+=c
                h[a,b]+=f
        choices=[]
        for z in range(-1472,1473):
            adjusted={ij:h[ij]+z*(1 if ij[0]==ij[1] else -1)
                      for ij in [(0,0),(0,1),(1,0),(1,1)]}
            if all(0<=f<=n[k] for k,f in adjusted.items()):
                choices.append(sum(cell_floor(adjusted[1,b],n[1,b],list(bycell[task,b].values()))
                                   for b in (0,1)))
        total+=min(choices)
    assert total==goal


def verify():
    segments=sum(check_segments(level) for level in CORNERS)
    for m,h in [(1,17),(2,42),(11,245),(12,263)]:
        check_tickets(m,h)
    return segments


if __name__=='__main__':
    print('PASS independent envelope segments',verify(),'and four menus.')
