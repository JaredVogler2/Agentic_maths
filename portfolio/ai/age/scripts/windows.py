"""Exact tests for global convergence, noisy windows and local width contraction.

The main engine uses descending service on integer cohort masses. A second
engine computes the conditional-mean transition by an ascending threshold
sweep from each restart of the finite runs. Python 3.10+, standard library.
"""
import json
import random
import sys
from collections import deque
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from pathlib import Path


def score(weight=1, degree=1):
    """Whittle index from the geometric first and second moments."""
    def value(n, p):
        if n == 0:
            return F(0)
        if degree == 1:
            b = n + 1 + (1-p)/p
            f = F(n*(n+1), 2)
        elif degree == 2:
            b = (n + 1/p)**2 + (1-p)/p**2
            f = F(n*(n+1)*(2*n+1), 6)
        else:
            raise ValueError(degree)
        return weight*p*(n*b-f)
    return value


def setup(gamma, alpha, p, index):
    """Original class zero wins ties even when it is the faster link."""
    def key(k,n):
        return index[k](n,p[k]), 1-k

    def rates(d):
        return [gamma[k]/(1+p[k]*d[k]) for k in (0,1)]
    H = [0,0]
    while sum(rates(H)) > alpha:
        G = H.copy()
        b = min(range(2),key=lambda k: key(k,H[k]+1))
        H[b] += 1
    mu = rates(H)
    mu[b] = alpha - mu[1-b]
    assert all(rates(H)[k] <= mu[k] <= rates(G)[k] for k in (0,1))
    assert mu[b] < rates(G)[b]
    B = int(1/(min(p)*alpha)) + 1
    delta = (min(p)*alpha-F(1,B))/4

    def ceiling(n):
        limit = max(key(k,n)[0] for k in (0,1))
        j = n
        while min(key(k,j+1)[0] for k in (0,1)) <= limit:
            j += 1
        return j
    R = ceiling(B)
    K = max(*H,ceiling(R+B))
    return key,tuple(G),tuple(H),tuple(mu),B,R,K,delta


def deterministic_step(hist,scale,alpha,where,numer,factor):
    """Ascending cutoff plus a separate within-class age sweep."""
    cap = int(alpha*scale)
    mass = list(map(lambda r:sum(r.values()),hist))
    assert sum(mass) == scale and F(cap,scale) == alpha
    order = sorted((where[c,n],c,n) for c in (0,1) for n,v in hist[c].items() if v)
    for _,c,n in order:
        mass[c] -= hist[c][n]
        if sum(mass) <= cap:
            mass[c] += cap-sum(mass)
            break
    assert sum(mass) == cap
    nxt = [{1:0},{1:0}]
    for c in (0,1):
        left = mass[c]
        for n in sorted(hist[c],reverse=True):
            x = hist[c][n]
            used = min(x,left)
            left -= used
            ok = numer[c]*used
            nxt[c][1] += ok
            if x*factor > ok:
                nxt[c][n+1] = x*factor-ok
        assert not left
    return [F(m,scale) for m in mass],nxt,scale*factor


def all_tail_gap(x,n,y,m):
    """Every change point in either tail, including ages beyond the cut."""
    peak = 0
    for left,right in zip(x,y):
        running = 0
        for age in sorted(set(left)|set(right),reverse=True):
            running += left.get(age,0)*m-right.get(age,0)*n
            peak = max(peak,abs(running))
        assert running == 0
    return F(peak,n*m)


def width(hist,scale,gamma,p,G,H,mu):
    lo = hi = F(0)
    for i in (0,1):
        x = int(gamma[i]*scale)
        for j in range(H[i]+1):
            # Width is invariant to adding cumulative discrepancy everywhere.
            upper,lower = (H[i],G[i]) if i==0 else (G[i],H[i])
            for role,d in enumerate((upper,lower)):
                if j > d:
                    continue
                value = (1-2*i)*(F(x,scale)-mu[i]*(1+p[i]*(d-j)))/p[i]
                if role:
                    lo = min(lo,value)
                else:
                    hi = max(hi,value)
            x -= hist[i].get(j+1,0)
    return hi-lo


def direct_case(gamma,alpha,p,index,start='one',mode='fluid',seed=0):
    key,G,H,mu,B,R,K,delta = setup(gamma,alpha,p,index)
    L = max(H)
    s = int(p[1]<p[0])
    f = 1-s
    P = p[f]
    q = 1-P
    nslots = 5*K + 5
    # Include empty ranks on both sides of the cutoff. After K slots it is
    # sufficient to keep all ranks through K and all actual ages.
    oldest = 1 if start=='one' else 3*K+3
    length = nslots + oldest + 2
    ranks = sorted(((k,j) for k in (0,1) for j in range(1,length+1)),
                   key=lambda v: key(*v))
    pre = []
    below = [0,0]
    for k,j in ranks:
        pre.append(tuple(below))
        below[k] += 1
    factor = lcm(*(v.denominator for v in p))
    numer = [int(pp*factor) for pp in p]
    size = lcm(*(x.denominator for x in (*gamma,alpha)))
    if mode=='coin':
        size *= max(1,4096//size)
    if mode=='round':
        size *= 8192
    rng = random.Random(seed)
    hist = [dict() for _ in p]
    for k in (0,1):
        mass = int(gamma[k]*size)
        if start=='one':
            hist[k][1] = mass
        else:
            hist[k][1] = mass//3
            hist[k][oldest-k] = mass-mass//3
    scale = size
    new_scale = factor if mode=='fluid' else 1
    # Stable lookup for direct descending service. Priority uses no tails.
    where = {pair:i for i,pair in enumerate(ranks)}
    history = []
    nu = []
    cuts = []
    e = []
    fast_attempts = []
    fast_successes = []
    fast_births = []
    maxima = deque()
    peak_history = []
    widths = []
    switches = 0
    slow_drops = []
    maxnoise = F(0)
    step_count = certificate_count = kpositive = backchecks = 0
    safe = bad = strict = 0
    oldest_cut = 0
    C = max(1/delta, 2+3*K*K/q**K)
    screened = all((1-p[i]/P)*(min(alpha,gamma[i])-mu[i]) <= p[i]*mu[i] for i in (0,1))
    local_limit = min(p[i]*mu[i] for i in (0,1))
    original_width = []
    eta = []
    late_blocks = screened_blocks = untested = 0
    coupled_steps = strict_gaps = 0
    empty_s = empty_f = 0
    for t in range(nslots):
        amount = int(alpha*scale)
        assert F(amount,scale)==alpha
        order = sorted((where[k,j] for k in (0,1) for j in hist[k] if hist[k][j]),reverse=True)
        used = [{},{}]
        left = amount
        total = [0,0]
        for pos in order:
            k,j = ranks[pos]
            num = min(left,hist[k][j])
            used[k][j] = num
            total[k] += num
            left -= num
            if left==0:
                pivot = pos
                break
        assert left==0
        j = pre[pivot][s] + int(ranks[pivot][0]==s)
        k = pre[pivot][f]
        cuts.append((j,k))
        a = [F(total[c],scale) for c in (0,1)]
        def tail(c,d):
            return F(sum(z for u,z in hist[c].items() if u>d),scale)
        assert tail(s,j)<=a[s] and tail(f,k)>=a[f]
        if t:
            j0,k0=cuts[-2]
            assert a[s]<=max(tail(s,j0),alpha-tail(f,k0))
        assert a[s]<=max(tail(s,H[s]),alpha-tail(f,G[f]))
        assert a[s]>=min(tail(s,G[s]),alpha-tail(f,H[f]))
        if t>=B:
            empty_s += int(j==0)
            empty_f += int(k==0)
        original_width.append(width(hist,scale,gamma,p,G,H,mu))
        e.append(a[s]-mu[s])
        history.append(a[s])
        while maxima and maxima[0]<t-K:
            maxima.popleft()
        while maxima and history[maxima[-1]]<=a[s]:
            maxima.pop()
        maxima.append(t)
        peak_history.append(history[maxima[0]])
        widths.append(max(F(0),e[maxima[0]]))
        if t>=B and max(nu[t-B:t])<=delta:
            assert tail(0,R+B)+tail(1,R+B)<alpha
            assert max(j,k)<=K
            oldest_cut = max(oldest_cut,j,k)
        if t>=2*K:
            err = max(nu[t-2*K:t])
            if k and k<=K:
                birth = P*(alpha-history[t-k])
                fast_age = F(hist[f].get(k,0),scale)
                kpositive += 1
                assert fast_age>=birth-(1+3*K*K/q**K)*err or err>delta
                if mode=='fluid':
                    assert fast_age==birth
                backchecks += int(err<=delta)
                raw = sum(fast_attempts[t-k+r].get(r,0) for r in range(1,k))
                if mode=='fluid':
                    assert raw==0  # All terms are nonnegative, even with different scales.
                prior = F(raw,size)
                if err<=delta:
                    assert prior<=3*K*K*err/q**K
                if mode=='fluid':
                    assert not prior
                if prior:
                    switches += 1
                lost = F(sum(fast_successes[t-k+r].get(r,0) for r in range(1,k)),size)
                assert lost<=prior
                assert fast_age+lost==fast_births[t-k]
            if j and j<=K:
                assert F(hist[s].get(j,0),scale)<=p[s]*history[t-j]+nu[t-j]
            prev_plus = widths[t-1]
            assert e[t]>=-L*P*prev_plus-L*max(nu[t-L:t])
        if t and t-1>=2*K:
            dt = max(nu[t-1-2*K:t])
            peak = peak_history[t-1]
            rhs = q*history[t-1]+P*peak
            assert a[s]<=rhs+C*dt
            step_count += 1
            if dt<=delta:
                safe += 1
                assert alpha-a[s]>=q*(alpha-history[t-1])-2*dt
            else:
                bad += 1
            if a[s]<(1-p[s])*history[t-1]:
                slow_drops.append([t,f"{float(history[t-1]):.10f}",f"{float(a[s]):.10f}"])
            if mode=='fluid' and a[s]<rhs:
                strict += 1
        fast_attempts.append({j:(1 if mode=='fluid' else x) for j,x in used[f].items() if j<=K})
        fast_successes.append({})
        # Advance every occupied cohort by one slot, moving successes to 1.
        nxt = [{1:0},{1:0}]
        innovation = local_noise = all_noise = F(0)
        for c in (0,1):
            err = {}
            for age,x in hist[c].items():
                tried = used[c].get(age,0)
                if mode=='fluid':
                    ok = numer[c]*tried
                elif mode=='coin':
                    ok = sum(rng.randrange(factor)<numer[c] for _ in range(tried))
                elif mode=='round':
                    ok = (2*numer[c]*tried+factor)//(2*factor)
                else:
                    raise ValueError(mode)
                assert 0<=ok<=new_scale*tried
                nxt[c][1] += ok
                if x*new_scale>ok:
                    nxt[c][age+1] = x*new_scale-ok
                if mode!='fluid' and c==f and tried and age<=K:
                    fast_successes[t][age]=ok
                if tried and mode!='fluid':
                    err[age] = numer[c]*tried*new_scale-ok*factor
            running = sum(err.values())
            # Innovation at depth r uses those attempted at ages >= r.
            for r in (range(1,K+1) if err else []):
                current = F(abs(running),factor*new_scale*scale)
                innovation = max(innovation,current)
                if r<=L:
                    local_noise = max(local_noise,current/p[c])
                running -= err.get(r,0)
            # All nonzero tail innovations occur at selected-age prefixes.
            running = 0
            for age in sorted(err,reverse=True):
                running += err[age]
                all_noise = max(all_noise,F(abs(running),factor*new_scale*scale))
            assert sum(nxt[c].values())==gamma[c]*scale*new_scale
        fast_births.append(F(nxt[f][1],scale*new_scale))
        assert innovation==0 or mode!='fluid'
        maxnoise = max(maxnoise,innovation)
        nu.append(innovation)
        eta.append(local_noise)
        if mode!='fluid':
            assert all_noise >= innovation
            if t%7==0:
                shadow,dscale,bound = hist,scale,F(0)
            current_gap = all_tail_gap(hist,scale,shadow,dscale)
            pred,future,new_dscale = deterministic_step(shadow,dscale,alpha,where,numer,factor)
            assert abs(a[0]-pred[0]) <= current_gap
            assert abs(a[1]-pred[1]) <= current_gap
            next_gap = all_tail_gap(nxt,scale*new_scale,future,new_dscale)
            bound = (1+P)*bound+all_noise
            assert next_gap <= (1+P)*current_gap+all_noise <= bound
            coupled_steps += 1
            strict_gaps += int(current_gap > 0)
            shadow,dscale = future,new_dscale
        hist = nxt
        scale *= new_scale
    rho=1-q**L
    for u in range(nslots-L):
        if not screened and any(abs(y)>local_limit for y in e[u:u+L]):
            untested += 1
            continue
        assert original_width[u+L] <= rho*original_width[u]+2*sum(eta[u:u+L])
        screened_blocks += int(screened)
        late_blocks += int(not screened)
    for u in range(L,nslots):
        local=max(nu[u-L:u])
        assert any(z<=L*local for z in e[u-L:u+1])
    for t in range(2*K,nslots-K-L):
        window=max(nu[t-2*K:t+K+L])
        assert widths[t+K+L]<=rho*widths[t]+(L+(K+L)*C)*window
        certificate_count += 1
    return dict(K=K,L=L,B=B,slots=nslots,steps=step_count,strict_fluid_steps=strict,
                short_blocks_screened=screened_blocks,short_blocks_local=late_blocks,
                short_blocks_outside_test=untested,all_tail_comparisons=coupled_steps,
                unequal_profiles=strict_gaps,zero_s_cuts=empty_s,zero_f_cuts=empty_f,
                outside_short_test=int(not screened),
                safe_steps=safe,large_noise_steps=bad,blocks=certificate_count,
                positive_fast_boundaries=kpositive,verified_births=backchecks,
                previously_attempted_fast_boundaries=switches,
                oldest_checked_cut=oldest_cut,max_innovation=str(maxnoise),
                first_slow_drop=slow_drops[0] if slow_drops else None,
                total_slow_drops=len(slow_drops),
                G=list(G),H=list(H),mu=list(map(str,mu)))


def merged(prefix):
    """Every interleaving of two four-element priority lists, then tied ages."""
    loc=[[],[]]
    for i in range(8):
        loc[int(i not in prefix)].append(i+1)
    def named(k):
        def fun(n,p):
            return 0 if n==0 else (loc[k][n-1] if n<=4 else 2*n)
        return fun
    return (named(0),named(1))


def grid():
    # Calibrate 720 cuts with linear costs. This only checks the threshold
    # geometry and applicability of the shorter from-start width guarantee.
    count=old=unequal=interior=ties=zero=0
    for first,(a,b),h1,h2,pivot,inside in product(
            [F(1,5),F(1,2),F(3,4)],
            [(F(1,8),F(3,4)),(F(3,4),F(1,8)),(F(2,3),F(5,6)),
             (F(1,4),F(1,2)),(F(1,2),F(1,2))],
            [0,1,3,4],[0,1,2,5],[0,1],[False,True]):
        h=(h1,h2)
        if h[pivot]==0:
            continue
        before=tuple(t-(j==pivot) for j,t in enumerate(h))
        g=(first,1-first)
        p=(a,b)
        P=max(p)
        mu=[g[j]/(1+p[j]*h[j]) for j in range(2)]
        if inside:
            mu[pivot]=(mu[pivot]+g[pivot]/(1+p[pivot]*before[pivot]))/2
        alpha=sum(mu)
        passes=all((1-p[j]/P)*(min(g[j],alpha)-mu[j])<=p[j]*mu[j] for j in range(2))
        count+=1
        old+=passes
        unequal+=a!=b
        interior+=inside
        zero+=min(h)==0
        other=1-pivot
        price=score()(h[pivot],p[pivot])
        wi=score()(h[other],p[other])
        wj=score()(h[other]+1,p[other])
        if inside and (pivot==1 or h[other]>0):
            ratio=price/(wj if pivot==1 else wi)
            ties+=1
        else:
            ratio=2*price/(wi+wj)
        funcs=[score(),score()]
        funcs[other]=score(ratio)
        _,G,H,m,_,_,_,_=setup(g,alpha,p,funcs)
        assert (G,H,m)==(before,h,tuple(mu))
    return dict(calibrated_cuts=count,satisfying_short_condition=old,
                outside_short_condition=count-old,unequal=unequal,
                interior=interior,pivot_ties=ties,zero_wait_cuts=zero)


def run():
    columns=['slots','steps','strict_fluid_steps','safe_steps','large_noise_steps',
             'blocks','positive_fast_boundaries','verified_births','previously_attempted_fast_boundaries','total_slow_drops',
             'short_blocks_screened','short_blocks_local','short_blocks_outside_test',
             'all_tail_comparisons','unequal_profiles','zero_s_cuts','zero_f_cuts','outside_short_test']
    def batch(cases):
        values=list(cases)
        d={k:sum(row[k] for row in values) for k in columns}
        d['histories']=len(values)
        d['max_K']=max(v['K'] for v in values)
        d['max_innovation']=str(max(F(v['max_innovation']) for v in values))
        return d
    order_check = batch(
        direct_case((F(2,5),F(3,5)),F(1,2),links,merged(prefix),start)
        for prefix,links,start in product(combinations(range(8),4),
            [(F(1,4),F(3,4)),(F(3,4),F(1,4)),(F(1,2),F(1,2))],['one','old']))
    settings=[
        ((F(2,5),F(3,5)),F(1,5),(F(1,8),F(63,64)),(score(4),score())),
        ((F(2,5),F(3,5)),F(1,5),(F(3,4),F(1,2)),(score(),score())),
        ((F(1,2),F(1,2)),F(1,2),(F(1,4),F(1,2)),(score(),score(F(4,3)))),
        ((F(1,2),F(1,2)),F(1,2),(F(1,4),F(3,4)),(score(),score(2))),
        ((F(1,2),F(1,2)),F(2,3),(F(1,2),F(1,2)),(score(),score(F(6,5)))),
        ((F(1,3),F(2,3)),F(5,6),(F(1,2),F(1,2)),(score(2),score())),
        ((F(2,5),F(3,5)),F(1,2),(F(3,4),F(7,8)),(score(3,2),score(2,2))),
        ((F(1,4),F(3,4)),F(4,7),(F(2,3),F(3,4)),(score(3),score(1,2))),
        ((F(3,4),F(1,4)),F(3,5),(F(7,8),F(1,4)),(score(),score(3))),
        ((F(1,2),F(1,2)),F(54,91),(F(3,4),F(1,8)),(score(F(25,11)),score())),
    ]
    whittle=[direct_case(*x,start=initial) for x in settings for initial in ['one','old']]
    noisy=batch(direct_case(*settings[i],start=start,mode=mode,seed=140+i)
                for i,start,mode in product([1,2,3,4,5,6,8],['one','old'],['coin','round']))
    assert order_check['histories']==420
    assert whittle[0]['first_slow_drop'][0]==252
    assert whittle[-1]['H']==[1,5]
    return {'cuts_only':grid(),'all_first_four_age_merges':order_check,
            'whittle_fluid':batch(whittle),'finite_populations':noisy,
            'slow_drop_witness':whittle[0]}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable Python assertions for this verifier.")
    result=json.dumps(run(),sort_keys=True,indent=2)+'\n'
    if '--print' in sys.argv:
        print(result,end='')
    else:
        path=Path(__file__).resolve().parents[1]/'evidence/windows.json'
        if result!=path.read_text(encoding='utf-8'):
            raise RuntimeError("Results differ from the saved evidence.")
        print("All exact comparisons passed. Evidence reproduced.")
