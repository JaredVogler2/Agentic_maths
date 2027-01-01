"""Exact independent controls for the adaptive witness, tilted counts and path charge.

All computations use integers and fractions, including the certificates for the
exponential bound and for the logarithmic path statistic. Requires Python 3.10+.
Run directly for JSON or import run() from the study replay.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import prod
import json


def multiply(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j]+=x*y
    return out


def scale(f,a):
    return [a*x for x in f]


def add(a,b):
    assert len(a)==len(b)
    return [x+y for x,y in zip(a,b)]


def value(f,z):
    return sum(x*z**k for k,x in enumerate(f))


def stars():
    """Exact local generating function checks, including supercritical nodes."""
    counts=Counter()
    grid=(F(1,2**24),F(1,17),F(1,4),F(1,2),F(2,3),F(15,16),1-F(1,2**24))
    for width in range(1,7):
        for t in combinations_with_replacement(grid,width):
            # N counts active branches, not successful terminals.
            law=[F(1)]
            for x in t:
                law=multiply(law,[1-x,x])
            lam=sum(t)
            s=1-law[0]
            target=sum(k*x*F(2,2**k) for k,x in enumerate(law))
            raw=tilted=F(0)
            for i,x in enumerate(t):
                rest=t[:i]+t[i+1:]
                raw+=x*prod(1-y/2 for y in rest)
                tilted+=x*prod((1-3*y/4)/(1-y/4) for y in rest)
                assert lam <= s*(1+lam-x)
            assert tilted<=raw==target<=s
            assert (lam-s)**2<=lam*s*(lam-s)  # (y-1)^2/y <= lam-s
            counts['profiles']+=1
            counts['supercritical']+=int(lam>1)
            counts['two_way_equality']+=int(width==2 and raw==s)
    for width in (2,3,8,17,64,127,512,1024):
        for t in (*grid,F(1,width)):
            s=1-(1-t)**width
            ratio=(1-3*t/4)/(1-t/4)
            # Four times the exact tilted count for a star of sure terminals.
            assert width*t*ratio**(width-1)<=s
            # Incorrectly substituting a factor 2^{-K} for 4^{-K}.
            weak=width*t*((1-t/2)/(1-t/4))**(width-1)
            counts['penalty_two_fails_rescaled_bound']+=int(weak>s)
            counts['symmetric_stars']+=1
    assert counts['penalty_two_fails_rescaled_bound']>0
    return dict(counts)


def path_controls():
    """Long, compressed witnesses with a constant success probability at each vertex."""
    counts=Counter()
    for root in (F(1,4096),F(1,2),F(3,4),F(15,16),F(4095,4096)):
        p=root**2
        # The selected child succeeds from entry with probability 1/2.
        # The other child is a sure terminal with edge probability side.
        s=F(1,2)
        side=s*(1-p)/(1-s*p)
        assert 1-(1-s*p)*(1-side)==s
        g=(1-p)*s
        assert side==s*p+side-s+g
        for length in (1,2,7,31,127,512,1024):
            for k in sorted({1,2,min(6,length+1),min(19,length+1)}):
                # z_e is the product of these factors strictly after e.
                r=1-g/(5*k)
                assert r**k>=1-g/5 and (1-g/5)*(1+g/4)>=1
                assert 1+g/4<=1/(1-side/4)
                zn=r**length
                left=g*(1-zn)/(1-r)
                right=(1-p)/(p*s)*(1/zn-1)/(1/r-1)
                assert left==5*k*(1-zn)
                surrogate=length*(1-p)/root
                assert surrogate**2<=left*right<=5*k*right
                counts['witnesses']+=1
                counts['edge_positions']+=length
                # Dropping the factor K from the telescoping bound.
                counts['omit_K_failures']+=int(left>5)
    assert counts['omit_K_failures']>0
    return dict(counts)


def failure_tilt(child,p,terminals,frontiers,denom,counts):
    """Mark each reached outgoing failure by z and test the induced cluster law."""
    q=[None]*len(child)
    for v in reversed(range(len(child))):
        if not child[v]:
            q[v]=[F(0),1-terminals.get(v,F(1))]
            continue
        q[v]=[F(1)]
        for i in child[v]:
            branch=scale(q[i],p[i])
            branch[1]+=1-p[i]
            q[v]=multiply(q[v],branch)
    by_size=Counter()
    for (_,cut),weight in frontiers.items():
        by_size[len(cut)]+=weight
    for b,mass in enumerate(q[0]):
        assert mass*denom==by_size[b]
        counts['failure_pgf_coefficients']+=1
    plain={}
    for m in (None,1,3,20):
        z=F(m,m+1) if m else F(1)
        norm=value(q[0],z)
        adjusted=[F(0)]*len(p)
        for i in range(1,len(child)):
            a=p[i]*value(q[i],z)
            adjusted[i]=a/(a+(1-p[i])*z)
            assert adjusted[i]<=p[i]
        # Terminals with an extra test can only fail it on a reached branch.
        for (passed,cut),weight in frontiers.items():
            law=prod(adjusted[i] for i in passed)*prod(1-adjusted[i] for i in cut)
            b=len(cut)
            assert weight*z**b==denom*norm*law
            counts['tilted_cluster_checks']+=1
            if m:
                assert 1-z**b<=min(1,F(b,m)) and b*z**b<=min(b,m)
                counts['ignoring_tilt_mismatches']+=int(law!=plain[passed,cut])
            else:
                plain[passed,cut]=law


# An incoming edge is specified by (parent, square root of its probability).
# The vertices 1,2,... are supplied in a topological order. At a terminal,
# the optional probability represents a separate omitted-subtree success bit.
MODELS={
    'two': ([(0,F(1,2)),(0,F(3,4))],{}),
    'chain': ([(0,F(1,256)),(1,F(255,256)),(2,F(3,5)),(3,F(31,32))],
              {4:F(1,257)}),
    'near_one': ([(j,F(1023,1024)) for j in range(8)]+[(8,F(1,16))],{}),
    'crown': ([(0,F(9,10)),(0,F(3,4)),(0,F(7,8)),(0,F(1,128)),
               (0,F(63,64)),(0,F(4,5)),(0,F(2,3)),(0,F(5,6))],
              {2:F(3,5),5:F(1,2),7:F(1,10)}),
    'forks': ([(0,F(3,4)),(0,F(1,2)),(1,F(2,3)),(1,F(9,10)),
               (2,F(5,6)),(2,F(1,8)),(3,F(1,2)),(3,F(2,5))],
              {4:F(2,3),5:F(1,37),6:F(1,2)}),
    'spine': ([(0,F(7,8)),(1,F(1,2)),(1,F(1,2)),(2,F(1,64)),
               (2,F(63,64)),(4,F(2,3)),(4,F(127,128)),(4,F(3,4))],
              {3:F(1,2),5:F(4,5),7:F(2,11),8:F(1,5)}),
    'nested': ([(0,F(31,32)),(0,F(3,5)),(1,F(3,4)),(1,F(5,6)),
                (1,F(7,8)),(3,F(7,9)),(3,F(1,4)),(4,F(5,6)),
                (4,F(3,4)),(4,F(8,9))],{2:F(1,3),7:F(3,8)}),
}


def exact_model(rows,terminals):
    n=len(rows)
    child=[[] for _ in range(n+1)]
    path=[()]
    p=[F(1)]
    root=[F(1)]
    for i,(v,r) in enumerate(rows,1):
        assert 0<=v<i and 0<r<1
        child[v].append(i)
        path.append(path[v]+(i,))
        root.append(r)
        p.append(r*r)
    leaves=[v for v in range(1,n+1) if not child[v]]
    assert set(terminals)<=set(leaves)
    route={w:path[w] for w in leaves}
    for w,chance in sorted(terminals.items()):
        route[w]+= (len(p),)
        p.append(chance)
    bit=[0]+[1<<(j-1) for j in range(1,len(p))]
    witness={w:sum(bit[j] for j in route[w]) for w in leaves}
    inside=[0]*(n+1)
    masks=[{} for _ in child]
    prefix={}
    for w,seq in route.items():
        for j,e in enumerate(seq):
            prefix[e]=seq[:j+1]
        for v in (0,)+path[w]:
            masks[v][w]=witness[w]^sum(bit[j] for j in path[v])
            inside[v]|=masks[v][w]|bit[v]

    # Two marked generating functions. G(z)=E z^K, U(z)=E z^K sum R(path).
    s=[F(0)]*(n+1)
    g=[F(0)]*(n+1)
    R=[F(1)]*(n+1)
    h=[F(0)]*(n+1)
    excess=[F(0)]*(n+1)
    G=[None]*(n+1)
    U=[None]*(n+1)
    for v in reversed(range(n+1)):
        if not child[v]:
            s[v]=terminals.get(v,F(1))
            G[v]=[1-s[v],s[v]]
            U[v]=[F(0),s[v]]
            continue
        t={i:p[i]*s[i] for i in child[v]}
        lam=sum(t.values())
        s[v]=1-prod(1-x for x in t.values())
        f,u=[F(1)],[F(0)]
        for i in child[v]:
            g[i]=(1-p[i])*s[i]
            h[i]=lam-s[v]+g[i]
            excess[i]=lam-t[i]
            assert h[i]==excess[i]+s[i]-s[v] and h[i]>=g[i]
            R[i]=prod(1/(1-x/4) for j,x in t.items() if i!=j)
            branch=scale(G[i],p[i])
            branch[0]+=1-p[i]
            u=add(multiply(u,branch),multiply(f,scale(U[i],p[i]*R[i])))
            f=multiply(f,branch)
        G[v],U[v]=f,u
    mgf=[value(u,F(1,4)) for u in U]
    for v in range(n+1):
        assert sum(G[v])==1 and G[v][0]==1-s[v]
        assert mgf[v]<=s[v]/4

    # Enumerate all assignments independently of the generating recursions.
    # masks[v][w] is the mask of the path from v, ignoring earlier edges.
    denom=prod(x.denominator for x in p)
    weights=[1]
    for x in p[1:]:
        weights=[w*(x.denominator-x.numerator) for w in weights]+[w*x.numerator for w in weights]
    assert sum(weights)==denom
    counts=Counter()
    raw=[Counter() for _ in child]
    marked=[Counter() for _ in child]
    query=[0]*len(p)
    seen=[{} for _ in child]
    selected=Counter()
    frontiers=Counter()
    expected=0
    charged_failures=0
    for mask,mass in enumerate(weights):
        local=[]
        for v,choices in enumerate(masks):
            hits=[w for w,m in choices.items() if mask&m==m]
            k=len(hits)
            local.append(k)
            raw[v][k]+=mass
            for w in hits:
                marked[v][k,w]+=mass
        # The original witness policy inspects a live path backwards.
        # The physical evaluator exposes its ancestors before answering.
        known=physical=0
        while True:
            live=[w for w,m in witness.items() if not (m&known&~mask)]
            done=[w for w in live if not (witness[w]&~known)]
            if done or not live:
                break
            choose=max(live,key=lambda w:((known&witness[w]).bit_count(),len(route[w]),-w))
            request=next(j for j in reversed(route[choose]) if not known&bit[j])
            for j in prefix[request]:
                physical|=bit[j]
                if not mask&bit[j]:
                    break
            if not physical&bit[request]:
                counts['private_answers']+=1
            known|=bit[request]
        counts['assignments']+=1
        assert bool(done)==bool(local[0])
        assert (physical&~mask).bit_count()<=known.bit_count()
        expected+=known.bit_count()*mass
        charged_failures+=(physical&~mask).bit_count()*mass
        for i in range(1,len(p)):
            reached=bool(physical&bit[i])
            if reached:
                query[i]+=mass
            if i<=n:
                before=sum(bit[j] for j in path[i][:-1])
                assert reached==bool((mask&before)==before and known&inside[i])
                outside=mask&~inside[i]
                assert seen[i].setdefault(outside,reached)==reached
                counts['query_invariance']+=1
        if done:
            w=done[0]
            assert witness[w]&physical==witness[w]
            assert len(path[w])<=known.bit_count()
            selected[w,local[0],tuple(local[i] for i in path[w])]+=mass
            counts['successes']+=1
            counts['multiple_successes']+=int(local[0]>1)
            counts['local_below_global']+=int(any(local[i]<local[0] for i in path[w]))
        else:
            passed,cut=set(),set()
            for seq in route.values():
                for i in seq:
                    if not mask&bit[i]:
                        cut.add(i)
                        break
                    passed.add(i)
            assert cut and len(cut)<=known.bit_count()
            frontiers[frozenset(passed),frozenset(cut)]+=mass

    failure_tilt(child,p,terminals,frontiers,denom,counts)
    for v in range(n+1):
        for k,(x,y) in enumerate(zip(G[v],U[v])):
            assert raw[v][k]==denom*x
            test=F(0)
            for w in masks[v]:
                suffix=path[w][len(path[v]):]
                factor=prod(R[i] for i in suffix)
                test+=marked[v][k,w]*factor
                assert sum(h[i] for i in suffix)==s[w]-s[v]+sum(excess[i] for i in suffix)
                counts['suffix_identities']+=1
            assert test==denom*y
            counts['exact_pgf_coefficients']+=2
    charge=sum((1-p[i])*query[i] for i in range(1,n+1))
    assert sum((1-p[i])*query[i] for i in range(1,len(p)))==charged_failures<=expected

    # A purely rational Cauchy certificate for the log path statistic.
    # Geometric means are unnecessary because p_i has rational square root.
    direct=F(0)
    routed=[F(0)]*(n+1)
    for (w,k,local),mass in selected.items():
        z=R_suffix=g_suffix=F(1)
        first=second=length=F(0)
        for i,ki in reversed(list(zip(path[w],local))):
            assert 1<=ki<=k
            assert z**(-k)<=g_suffix<=F(4,3)*R_suffix
            assert 1/z<=4*(1+F(1,4**ki)*g_suffix)
            first+=g[i]*z
            second+=(1-p[i])/(p[i]*s[i]*z)
            length+=(1-p[i])/root[i]
            routed[i]+=mass/z
            R_suffix*=R[i]
            g_suffix*=1+g[i]/4
            z*=1-g[i]/(5*k)
            counts['weighted_suffix_checks']+=1
        assert first==5*k*(1-z)
        assert length**2<=first*second<=5*k*second
        direct+=mass*length**2/k
        counts['weighted_path_cases']+=1
    upper=F(0)
    for i in range(1,n+1):
        assert routed[i]<=4*query[i]*p[i]*(s[i]+F(4,3)*mgf[i])
        upper+=5*(1-p[i])*routed[i]/(p[i]*s[i])
    assert direct<=upper<=F(80,3)*charge<=40*expected
    # The unweighted cost of a physical simulation can exceed twice the
    # cost of the requested transcript, even for a single route.
    counts['unweighted_factor_two_fails']=int(sum(query)>2*expected)
    counts['physical_over_request_ppm']=10**6*sum(query)//expected
    counts['root_mgf_ratio_ppm']=int(10**6*mgf[0]/s[0])
    counts['path_envelope_over_cost_ppm']=int(10**6*direct/expected)
    return dict(counts)


def run():
    if not __debug__:
        raise SystemExit("Run without -O to enable the exact checks.")
    assignments={name:exact_model(*spec) for name,spec in MODELS.items()}
    assert assignments['near_one']['unweighted_factor_two_fails']==1
    assert sum(x.get('ignoring_tilt_mismatches',0) for x in assignments.values())>0
    totals=Counter()
    for x in assignments.values():
        totals.update({k:v for k,v in x.items() if not k.endswith('_ppm')})
    return dict(stars=stars(),long_paths=path_controls(),
                totals=dict(totals),assignments=assignments)


if __name__=='__main__':
    print(json.dumps(run(),indent=2,sort_keys=True))
