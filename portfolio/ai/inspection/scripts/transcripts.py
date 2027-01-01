"""Independent checks of the short-transcript inequality and coupled experiments."""
from collections import Counter, defaultdict
from itertools import product
import json
from math import log, sqrt, prod, exp
from random import Random


def kl(x, y):
    if x == y:
        return 0.0
    return ((x*log(x/y) if x else 0) +
            ((1-x)*log((1-x)/(1-y)) if x < 1 else 0))


def leaf_kl(a,b):
    return sum((w/sum(a.values()))*log(w*sum(b.values())/(b[k]*sum(a.values()))) for k,w in a.items() if w)


def walk_tree(n,T,rng):
    branches = {}
    def visit(prefix, available):
        if len(prefix)==T or (len(prefix)>=5 and rng.random()<.08):
            return
        v=rng.choice(available)
        branches[prefix]=v
        for i in (0,1):
            visit(prefix+(i,),[b for b in available if b!=v])
    visit((),list(range(n)))
    for x in range(1<<n):
        t=()
        while t in branches:
            t+=((x>>branches[t])&1,)
        yield x,tuple((branches[t[:k]],out) for k,out in enumerate(t))


def check_lemma(seed=953):
    rng=Random(seed)
    counts=Counter()
    L,T,n=16,9,10
    for tree in range(15):
        p=[rng.randint(2,4) for _ in range(n)]
        inputs=list(walk_tree(n,T,rng))
        mass=[prod(p[i] if x>>i&1 else 6-p[i] for i in range(n)) for x,t in inputs]
        den=sum(mass)
        leaf=Counter()
        z={}
        for x,t in inputs:
            leaf[t]+=mass[x]
            z[t]=sum(6*y-p[i] for i,y in t)
        assert den==6**n and sum(v*z[t] for t,v in leaf.items())==0
        bad=sum(v for t,v in leaf.items() if z[t]*64 < -L*6)
        assert bad/den<=exp(-L*L/(8192*T))
        use=Counter()
        union=set()
        for i in range(16):
            # Threshold determined by one exceptional coordinate. Conditional on it
            # the event is a downset of a positive weighted sum.
            special=rng.randrange(n)
            w=[rng.randint(1,5) for _ in range(n)]
            w[special]=0
            level=[rng.randrange(sum(w)//3,3*sum(w)//4+1) for _ in range(2)]
            E=[(x,t) for x,t in inputs if sum(b for v,b in enumerate(w) if x>>v&1)<=level[x>>special&1]]
            R=Counter()
            for x,t in E:
                use[x]+=1
                R[t]+=mass[x]
            # Adversarial rare transcript event: greedily include whole rare
            # leaves with high conditional probability under E, including ties.
            B=set()
            budget=den//(1<<(L//2))
            for t in sorted(R,key=lambda t:(-R[t]/leaf[t],-z[t],rng.random())):
                if budget>=leaf[t]:
                    B.add(t)
                    budget-=leaf[t]
            assert sum(leaf[t] for t in B)*(1<<(L//2))<=den
            G=Counter()
            for x,t in E:
                if t in B:
                    union.add(x)
                    if z[t]*64>=-L*6:
                        G[t]+=mass[x]
            if not G:
                continue
            eg,ee=sum(G.values()),sum(R.values())
            qp=leaf_kl(G,leaf)
            qr=leaf_kl(G,R)
            assert L*log(2)/2<=qp+1e-11 and qr<=log(ee/eg)+1e-11
            steps=defaultdict(lambda: [0,0,0,0])
            for t,weight in R.items():
                for k,(v,y) in enumerate(t):
                    row=steps[t[:k],v]
                    row[y]+=weight
                    row[2+y]+=G[t]
            chainp=chainr=absdiff=positive=absolute=drift=0
            for (_,v),(r0,r1,q0,q1) in steps.items():
                if v!=special:
                    assert r1*6<=p[v]*(r0+r1)
                    counts['downbias_checks']+=1
                if not q0+q1:
                    continue
                q,r,b=q1/(q0+q1),r1/(r0+r1),p[v]/6
                scale=(q0+q1)/eg
                dp,dr=kl(q,b),kl(q,r)
                assert 2*(q-r)**2<=dr+1e-12 and dp<=2*abs(q-b)+1e-12
                chainp+=scale*dp
                chainr+=scale*dr
                drift+=scale*(q-b)
                absdiff+=scale*abs(q-r)
                positive+=scale*max(q-b,0)
                absolute+=scale*abs(q-b)
                counts['queried_histories_under_G']+=1
            assert abs(chainp-qp)<1e-10 and abs(chainr-qr)<1e-10
            assert abs(drift-sum(m*z[t]/6 for t,m in G.items())/eg)<1e-10
            assert qp<=2*absolute+1e-10 and abs(absolute-2*positive+drift)<1e-10
            assert positive<=L/16+absdiff+1e-10
            assert absdiff<=sqrt(T*qr/2)+1e-10
            assert eg<=ee*exp(-L*L/(2048*T))
            counts['conditioned_events']+=1
        assert sum(mass[x] for x in union)/den <= (max(use.values())+1)*exp(-L*L/(8192*T))
        counts['trees']+=1
    # A large example with a nonvacuous RHS. Query T bits in order, require
    # E = the first T/2 bits all zero, B = 0^(T/2)1^(T/2). Also verify the
    # failure of (A) if every E_i may designate all T bits.
    T,L=6000,12000
    bound=2*exp(-L*L/(8192*T))
    assert -T*log(2)<log(bound)<0 and -T*log(2)/2 < -L*L/(2048*T)
    # Counterexample to dropping the restriction on designated bits.
    # Index all fair length-T inputs by i and set E_i = B_i = {transcript i}.
    # They partition the input space with K=1 and each probability 2^(-L/2).
    # Every coordinate can be designated, making off-set monotonicity vacuous.
    # The claimed upper bound would be strictly less than their union mass, 1.
    assert 2*T==L and T>L//16 and (1<<T)==(1<<(L//2)) and 1>bound
    return dict(counts, bound_for_nonvacuous_control=round(bound,11),
                unrestricted_designation_counterexample=True)


def control_mask(k):
    return (1<<k)-1


def works(terms,x):
    return any(t&x==t for t in terms)


def path(terms,x,fixed,ones):
    frames=[]
    while True:
        active=[t&~fixed for t in terms if not t&fixed&~ones]
        if not active or 0 in active:
            return tuple(frames),bool(active)
        # Adaptive search changes variable priority as branches die.
        focus=min(active,key=lambda t:(t.bit_count(),t))
        v=focus&-focus
        frames.append((v,int(bool(x&v))))
        fixed|=v
        ones|=x&v


def shifted(seed=3821):
    rng=Random(seed)
    count=Counter()
    c=6
    h=2
    nd=3
    H=control_mask(c)
    for _ in range(24):
        terms=[rng.randrange(1,1<<(c+nd)) for _ in range(13)]
        K=rng.randint(1,4)
        r=2
        b=rng.randint(2,4)
        cap=rng.randint(1,5)
        D=max(sum(bool(t&(1<<(c+j))) for t in terms) for j in range(nd))
        # First query is bit 0. Second is bit 1 after failure or bit 2 after success.
        for a,d in product(range(2), repeat=2):
            seed_mask=1 | (1<<(a+1))
            ones=a | (d<<(a+1))
            if not path(terms,ones,seed_mask,ones)[0]:
                continue
            active=[1<<j for j in range(c) if not seed_mask&(1<<j)]
            labels=[x for x in range(1<<(c+nd)) if x&seed_mask==ones]
            live={x:[t for t in terms if t&H&x==t&H] for x in labels}
            small={x:[t for t in live[x] if t&x==t and (t&~H).bit_count()<=r] for x in labels}
            paths={x:path(terms,x,seed_mask,ones) for x in labels}
            results=[Counter(),Counter(),Counter()]
            changed=[0,0]
            rev=defaultdict(Counter)
            down=defaultdict(Counter)
            shifted_probability=Counter()
            grid=[(0,0,0,2),(0,0,1,1),(0,1,1,1),(1,1,1,2)]
            for gridrow in product(grid,repeat=len(active)):
                weight=prod(a[3] for a in gridrow)
                for data in range(1<<nd):
                    base=ones|(data<<c)
                    xm,x,xp=[base|sum(v*entry[col] for v,entry in zip(active,gridrow)) for col in range(3)]
                    for i,y in enumerate((xm,x,xp)):
                        out=paths[y][1]
                        assert out==works(terms,y)
                        shifted_probability[i]+=out*weight
                        results[i][paths[y][0]]+=weight
                    changed[0]+=weight*(paths[xm][1]!=paths[x][1])
                    changed[1]+=weight*(paths[xp][1]!=paths[x][1])
                    rev[xp][x]+=weight
                    down[x][xm]+=weight
            den=(6**(c-h))<<nd
            for i in (0,1,2):
                assert sum(results[i].values())==den
            assert changed==[abs(shifted_probability[i]-shifted_probability[1]) for i in (0,2)]
            fair=results[1]
            A=sum(len(t)*w for t,w in fair.items())/den
            nc=sum(sum(bool(v&H) for v,y in t)*w for t,w in fair.items())/den
            for i in (0,2):
                s=results[i]
                k=leaf_kl(fair,s)
                assert abs(k+nc*log(1-4/36)/2)<1e-10
                v=sum(abs(fair[t]-s[t]) for t in fair)/(2*den)
                assert v<=sqrt(k/2)+1e-10 and v<=2*sqrt(A)/6+1e-10
                count['transcript_tilts']+=1
            for xp,entries in rev.items():
                total=sum(entries.values())
                for t in live[xp]:
                    num=sum(w for x,w in entries.items() if t in live[x])
                    m=(t&H&~seed_mask).bit_count()
                    assert num*4**m==total*3**m
                    count['reverse_conditional_terms']+=1
                if len(live[xp])<=D*cap:
                    got=sum(w for x,w in entries.items() if any((t&H).bit_count()>b for t in live[x]))
                    assert got*4**(b-h)<=total*D*cap*3**(b-h)
                    count['reverse_tail_cells']+=1
            for x,entries in down.items():
                total=sum(entries.values())
                for t in small[x]:
                    num=sum(w for y,w in entries.items() if t in small[y])
                    m=(t&H&~seed_mask).bit_count()
                    assert num*3**m==total*2**m
                    count['forward_conditional_terms']+=1
                if len(small[x])<=K:
                    got=sum(w for y,w in entries.items() if any((t&H).bit_count()>b for t in small[y]))
                    assert got*3**(b-h)<=total*K*2**(b-h)
                    count['forward_tail_cells']+=1
            count['continuing_prefixes']+=1
    return dict(count)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    print(json.dumps(dict(short_transcript=check_lemma(), conditional_experiments=shifted()),
                     sort_keys=True,indent=2))
