"""What if the reported nominal budget is known to be the exact nominal peak?
Independent reconstruction from numerical prefix geometry, including comparison to
stored checksums of all primary endpoints and selected fixed-index decisions.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from itertools import accumulate
import gzip
import json

BASE = Path(__file__).resolve().parents[1] / "evidence/sharing"


def join(x,y):
    return [max(u,v) for u,v in zip(x,y,strict=True)]


def geometry(p,d,h):
    """Incremental unions from all pairwise common-prefix lengths.
    Insert longer-lived jobs first and use given rank to break ties.
    """
    n = len(d)
    a = [x//16 for x in p]
    before = [0]*n
    later = [0]*n
    for i in range(1,n):
        shared = a[i]
        for k in range(i-1,-1,-1):
            shared = min(shared,h[k+1])
            if shared==0:
                break
            j = i if d[k]>=d[i] else k
            before[j] = max(before[j],shared)
            if d[i]!=d[k]:
                later[j] = max(later[j],shared)
    rows = []
    curve = [0]
    C = W = 0
    for t in sorted(set(d),reverse=True):
        g = [i for i,r in enumerate(d) if r==t]
        late = [i for i,r in enumerate(d) if r>t]
        A = max([a[i] for i in late]+[0])
        M = max(A,max(a[i] for i in g))
        B = sum(1+(p[i]%16+t)//16 for i in late)
        P = sum(1+(p[i]%16+t-1)//16 for i in late+g)
        items = [(a[i],1+(p[i]%16+t)//16) for i in g]
        rows.append((g,P,B,M,A,sum(a[i] for i in g),items))
        W = max(W,curve[-1]+B+max(a[i]-later[i]+v for i,(_,v) in zip(g,items,strict=True)))
        curve.append(curve[-1]+sum(a[i]-before[i] for i in g))
        C = max(C,curve[-1]+P)
    assert all(v+u<=C for *_,items in rows for u,v in items)
    return rows[::-1],curve[::-1],C,max(C,W)


class Model:
    def __init__(self,rows,C):
        self.rows = rows
        self.C = C
        self.h = [u-M+A for _,_,_,M,A,u,_ in rows]
        self.H = H = list(accumulate(self.h,initial=0))
        free = [C-P-M for _,P,_,M,A,u,_ in rows]+[0]
        assert min(free)>=0
        self.top = [min(v+max(0,w-h) for v,w in zip(free,H,strict=True)) for h in H]
        self.saturations = [self.cone(j,c) for j,c in enumerate(free[:-1]) if self.top[j]==c]
        self.bad = []
        self.guard = []
        self.terms = []
        for j,(_,P,B,M,A,u,items) in enumerate(rows):
            for length,v in items:
                l = max(0,C+1-B-v-max(A,length))
                r = max(0,C+1-B-v-A-length)
                if l <= self.top[j] and r <= self.top[j+1]:
                    self.bad.append((j,l,r))
            # Reverse A3 via the sum of the largest private-plus-length terms.
            # Each inequality is c1*X_j + c2*X_{j+1} <= bound.
            base = max(v+max(0,length-A) for length,v in items)
            totals = list(accumulate(sorted((v+length for length,v in items),reverse=True)))
            self.terms.append((base,totals))
            self.guard.append((j,0,1,C-B-A-base))
            for k,s in enumerate(totals,1):
                self.guard.append((j,1,k-1,k*(C-B-A)+self.h[j]-s))

    def cone(self,j,x):
        return [max(0,x-max(0,h-self.H[j])) for h in self.H]

    def potential(self,x):
        return any(x[j]>=l and x[j+1]>=r for j,l,r in self.bad)

    def necessary(self,x):
        return any(a*x[j]+b*x[j+1]>c for j,a,b,c in self.guard)

    def endpoints(self,x):
        lo = hi = 0
        for j,(_,P,B,M,A,u,items) in enumerate(self.rows):
            now = M+x[j]
            later = A+x[j+1]
            base,totals = self.terms[j]
            low = max(base,max((now-later-u+s+k-1)//k for k,s in enumerate(totals,1)))
            high = max(v+min(later+a,x[j]+max(A,a)) for a,v in items)
            lo = max(lo,now+P,B+later+low)
            hi = max(hi,now+P,B+high)
        assert (lo>self.C)==self.necessary(x)
        assert (hi>self.C)==self.potential(x)
        return max(0,lo-self.C),max(0,hi-self.C)

    def readings(self,x):
        if self.potential(x):
            if not self.necessary(x):
                return 'unknown','unknown'
            if self.necessary([0]*len(x)):
                return 'positive_0','positive_0'
            cones = [self.cone(j,c) for j,c in enumerate(x[:-1]) if c]
            standard = 1 if any(map(self.necessary,cones)) else 2
            exact = standard
            if all(map(self.necessary,self.saturations)):
                exact = 0
            elif standard==2:
                for j,v in enumerate(x[:-1]):
                    r = self.cone(j,v)
                    if all(self.necessary(join(r,z)) for z in self.saturations if z[j]<=v):
                        exact = 1
                        break
            return 'positive_'+str(standard),'positive_'+str(exact)
        # Safe. Determine each interval by direct comparison to a violating cone.
        # Longest chain of disjoint intervals via a suffix dynamic program.
        by_start = [[] for _ in x]
        for j,l,r in self.bad:
            y = join(self.cone(j,l),self.cone(j+1,r))
            diff = [i for i,(p,q) in enumerate(zip(x,y,strict=True)) if p<q]
            assert diff and diff[-1]-diff[0]+1==len(diff)
            by_start[diff[0]].append(diff[-1])
        score = [0]*len(x)
        for j in reversed(range(len(x)-1)):
            score[j] = max([score[j+1]]+[1+score[e+1] for e in by_start[j]])
        key = 'zero_'+str(score[0])
        return key,key

    def fixed(self):
        # A feasible one-block decrement from a violating to a safe vector.
        usual = set()
        exact = set()
        n = len(self.rows)
        for j,l,r in self.bad:
            y = join(self.cone(j,l),self.cone(j+1,r))
            for k in (j,j+1):
                if y[k]==0:
                    continue
                b = e = k
                while b>0 and self.h[b-1]==0:
                    b -= 1
                while e<n and self.h[e]==0:
                    e += 1
                if b in exact or y[e]==y[e+1] or (b and y[b-1]-y[b]==self.h[b-1]):
                    continue
                w = y.copy()
                for i in range(b,e+1):
                    w[i] -= 1
                if self.potential(w):
                    continue
                usual.add(b)
                if any(not self.potential(join(w,z)) for z in self.saturations):
                    exact.add(b)
        return tuple(sorted(usual)),tuple(sorted(exact))


def run_one(folder,name,aggregate,disclosure,fixed):
    expected = json.loads((folder/(name+'.json')).read_text())
    raw = gzip.decompress((folder/(name+'.txt.gz')).read_bytes())
    assert sha256(raw).hexdigest()==expected['geometry_sha256']
    obs = Counter()
    cert = Counter()
    cert_exact = Counter()
    nom = Counter()
    hist = Counter()
    pre = Counter()
    hashes = [sha256() for _ in range(3)]
    for line in raw.splitlines():
        ov,di,*v = map(int,line.split())
        p,d,h = v[::3],v[1::3],v[2::3]
        assert len(p)==len(d)==len(h)==32
        rows,curve,C,W = geometry(p,d,h)
        m = Model(rows,C)
        assert m.saturations
        x = [c-r[3] for c,r in zip(curve[:-1],rows,strict=True)]+[0]
        lo,hi = m.endpoints(x)
        empty = [0]*len(x)
        low = m.endpoints(empty)[0]
        high = m.endpoints(m.top)[1]
        assert low<=lo<=W-C<=hi<=high
        val = (C,W-C,lo,hi,low,high,1,int(len(rows)==len(p)))
        hashes[0].update((','.join(map(str,val))+'\n').encode('ascii'))
        usual,exact = m.readings(x)
        cert[usual] += 1
        cert_exact[exact] += 1
        regular,equality = m.fixed()
        hist[str(len(regular))] += 1
        pre[str(len(equality))] += 1
        hashes[1].update((','.join(map(str,regular))+' '+str(int(hi>0))+'\n').encode('ascii'))
        hashes[2].update((','.join(map(str,equality))+' '+exact+'\n').encode('ascii'))
        obs['available'] += len(rows)
        obs['fixed_ordinary'] += len(regular)
        obs['fixed_exact'] += len(equality)
        obs['fewer_fixed'] += int(len(equality)<len(regular))
        obs['batches'] += 1
        obs['actual_positive'] += int(W>C)
        obs['full_ambiguous'] += int(lo==0<hi)
        obs['full_exact_amount'] += int(lo==hi)
        obs['full_possible'] += int(hi>0)
        obs['ordinary_ambiguous'] += int(low==0<high)
        obs['exact_ambiguous'] += int(high>0 and exact!='positive_0')
        obs['overlap'] += ov
        obs['overlap_ordinary_ambiguous'] += ov*int(low==0<high)
        obs['overlap_exact_ambiguous'] += ov*int(high>0 and exact!='positive_0')
        obs['overlap_full_identified'] += ov*int(lo==hi)
        obs['max_margin_full'] = max(obs['max_margin_full'],hi-W+C)
        obs['max_margin_ordinary'] = max(obs['max_margin_ordinary'],high-W+C)
        nom[str(len(m.saturations))] += 1
    assert hashes[0].hexdigest()==aggregate[name]['digest']
    assert hashes[1].hexdigest()==fixed[name]['records']
    assert dict(cert)==disclosure[name]['outcomes']['all']
    assert dict(hist)==fixed[name]['histogram']
    return dict(results=dict(obs), certificates=dict(cert), certificates_exact=dict(cert_exact),
                fixed_exact=dict(pre), saturable_nominal_rows=dict(nom),
                exact_digest=hashes[2].hexdigest())


def run(base=BASE):
    res = {}
    for sub,mode,decision in (('','primary','primary'),('overlap','overlap','priority_overlap')):
        a = json.loads((base/'aggregate.json').read_text())[mode]
        c = json.loads((base/'disclosure.json').read_text())[decision]
        f = json.loads((base/'fixed_counts.json').read_text())[mode]
        res[mode] = {name:run_one(base/sub,name,a,c,f) for name in ('freeinference','chutes')}
    return res


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
