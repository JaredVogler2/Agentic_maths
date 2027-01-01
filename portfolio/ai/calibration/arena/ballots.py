"""Turn each judge subset into integer intervals, with parity tracked per pair."""
from collections import Counter, defaultdict
from itertools import combinations
import csv, io, json
from flow import Graph, BASE, cut


def summaries(names, records):
    # Release only joint automated frequencies and global counts of unavoidable errors.
    models = sorted({s for _,u,v,_,_ in records for s in (u,v)})
    idx = dict(zip(models,range(len(models))))
    hist = Counter()
    absent, distance = Counter(), Counter()
    for _,u,v,h,js in records:
        pattern = tuple(2 if x==4 else int(x>0) for x in js)
        hist[(idx[u],idx[v],tuple(js))] += 1
        mask = sum(1<<i for i,j in enumerate(pattern) if j==h//2)
        absent[mask] += 1
        distance[min(abs(h//2-x) for x in pattern)] += 1
    buf = io.StringIO()
    w = csv.writer(buf,lineterminator='\n')
    w.writerow(['first_index','second_index','automated_quarter_points','count'])
    for (u,v,pattern),n in sorted(hist.items()):
        w.writerow([u,v,''.join(map(str,pattern)),n])
    d = {'all_judge_min_half_error':distance,'mask_of_exact_matches':absent}
    return buf.getvalue(),json.dumps(d,sort_keys=True,indent=1)+'\n'


def data(size):
    g = Graph(size)
    human, native = {}, {}
    with (BASE/f'arena_{size}_ties.csv').open(encoding='utf-8') as f:
        rows = csv.reader(f)
        next(rows)
        for a,b,n,h,*x in rows:
            pair = (g.models.index(a),g.models.index(b))
            human[pair] = int(h)//2
            assert int(h)%2==0
            native[pair] = [int(n), *[int(v)//2 for v in x]]
    outcomes = defaultdict(list)
    have = {p:[0]*(g.J+3) for p in native}
    with (BASE/f'arena_{size}_patterns.csv').open(encoding='utf-8') as f:
        rows = csv.reader(f)
        next(rows)
        for i,j,pattern,n in rows:
            e = (int(i),int(j))
            y = tuple(2 if x==4 else int(x>0) for x in map(int,pattern))
            assert len(y)==g.J and max(y)<=2
            outcomes[e].append((y,int(n)))
            for k,x in enumerate((1,min(y),max(y),*y)):
                have[e][k] += x*int(n)
    assert have==native
    return g,human,outcomes


def limits(hist, S):
    """Sum achievable half points for one pair. A single unit step fills the holes."""
    a=b=0
    step=2
    for w,n in hist:
        z={w[i] for i in S}
        a += n*min(z)
        b += n*max(z)
        if 1 in z and len(z)>1:
            step=1
    return a,b,step


def relaxed(g,h,intervals):
    d = [0]*g.m
    edges = []
    for e,(a,b,_) in intervals.items():
        u,v = e
        d[u] += a-h[e]
        d[v] -= a-h[e]
        edges.append((v,u,b-a))
    return cut(d,edges,True)[0]


def reachable(hist, S):
    """Independent bit set of sums by convolving one ballot at a time."""
    bits=1
    for w,n in hist:
        z={w[i] for i in S}
        for _ in range(n):
            nxt=0
            for p in z:
                nxt |= bits << p
            bits=nxt
    return bits


def check(size):
    g,h,patterns = data(size)
    cert = json.loads((BASE/f'arena_{size}_selection.json').read_bytes())
    sel = tuple(g.names.index(j) for j in cert['judges'])
    assert len(sel)==len(set(sel))
    errors = json.loads((BASE/f'arena_{size}_agreement.json').read_bytes())
    mask = sum(1<<i for i in sel)
    matches = errors['mask_of_exact_matches']
    assert sum(matches.values())==g.N
    forced = sum(n for m,n in matches.items() if not (int(m)&mask))
    assert sum(errors['all_judge_min_half_error'].values())==g.N
    assert matches['0']==g.N-errors['all_judge_min_half_error']['0']
    d = [0]*g.m
    assert len(h)==len(cert['half_points'])
    for e,y in zip(sorted(h),cert['half_points']):
        assert type(y) is int and y>=0
        bits = reachable(patterns[e],sel)
        assert (bits>>y)&1
        a,b,s = limits(patterns[e],sel)
        assert bits==sum(1<<i for i in range(a,b+1,s))
        u,v = e
        d[u] += y-h[e]
        d[v] -= y-h[e]
    assert not any(d)
    # To rule out smaller subsets, suffices to rule out all subsets one size smaller.
    loss = []
    for subset in combinations(range(g.J),len(sel)-1):
        bounds = {e:limits(z,subset) for e,z in patterns.items()}
        loss.append(relaxed(g,h,bounds))
    assert min(loss)>0
    return [g.N,len(sel),len(loss),min(loss),forced,matches['0']]
