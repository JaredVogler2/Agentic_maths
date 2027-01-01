"""Check the positive-lead family by arithmetic and direct pipeline enumeration."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def law(L):
    c = F(1,4*L)
    theta = F(1,(2**18)*L**3)
    eps = F(1,(2**23)*L**2)
    M = 8*L*(24 + 2*(L-1).bit_length())
    return (1-2*c,c,c), M, theta, eps


def bounds():
    leads = list(range(1,129))+[255,256,257,1024,10000,1000000]
    for L in leads:
        (a,b,c), M, theta, eps = law(L)
        h,p = c+theta,1-c-theta
        assert min(a,b,c,h,p) > 0 and b+c*M > 1
        assert 5*L/(1-L*c) + L*(b/(1-c)+eps) <= (7+eps)*L < M
        K = 8*L
        low = b*c*(1-L*(1-a))**8 * (K-(7+eps)*L-K*eps)/K
        assert low >= theta*5*L
        r = 1-F(1,8*L)
        # Use r^(8L) <= 1/2 from (1-x)^n <= exp(-nx).
        power = F(1, 2**(M//(8*L)))
        assert power <= F(1,(2**24)*L**2)
        assert c*r/(1-r)*(1-power/r) > a
        if L <= 12:
            assert r**M < power
            assert a**K >= F(1,2**8)
        overflow = power/(1-r)
        gap = min(low,5*L*theta)-theta*(4*L-1)-h*overflow-eps
        assert gap > F(1,2**19*L**2)
    return {"count":len(leads),"maximum":max(leads),"direct_powers":12}


def pipeline_checks():
    totals = {"settings":0, "histories":0, "forecast_pairs":0, "low_run_blocks":0}
    for L in (1,2,3):
        prob, M, _, eps = law(L)
        for shift in (F(0),eps):
            demand = tuple(shift+x for x in (0,1,M))
            @lru_cache(maxsize=None)
            def forecast(state):
                stock, *incoming = state
                if not incoming:
                    return stock
                return sum(p*forecast((max(F(0),stock+incoming[0]-d), *incoming[1:]))
                           for p,d in zip(prob,demand))
            def independent(state):
                # Max of suffix net inputs, including initial inventory only on
                # the full suffix. Compare against the chronological recursion.
                value = F(0)
                for path in product(range(3),repeat=L):
                    likelihood, running, peak = F(1), F(0), F(0)
                    for j in reversed(range(L)):
                        i = path[j]
                        likelihood *= prob[i]
                        running += state[j+1]-demand[i]
                        if j==0:
                            running += state[0]
                        peak = max(peak,running)
                    value += likelihood*peak
                return value
            for U in (F(0),F(1),F(4*L-1),F(5*L)):
                totals["settings"] += 1
                def step(state, d):
                    due = U-forecast(state)
                    assert 0 <= due <= U
                    assert sum(state) <= (7+eps)*L
                    nxt = (max(F(0),state[0]+state[1]-d), *state[2:], due)
                    return nxt
                nodes = [(F(1),(F(0),)*(L+1))]
                checked = set()
                for t in range(L+4):
                    assert sum(p for p,_ in nodes) == 1
                    if t>=L:
                        assert sum(p*(z[0]+z[1]) for p,z in nodes) == U
                    totals["histories"] += len(nodes)
                    nxt = []
                    for w,state in nodes:
                        if len(checked)<36 and state not in checked:
                            assert forecast(state) == independent(state)
                            totals["forecast_pairs"] += 1
                            checked.add(state)
                        if t+1<L+4:
                            for p,d in zip(prob,demand):
                                nxt.append((w*p,step(state,d)))
                    if t == L+3:
                        # Use several starts, including extreme-demand histories.
                        for _,state in (nodes[0],nodes[len(nodes)//2],nodes[-1]):
                            deficits = F(0)
                            for _ in range(8*L):
                                recovered = step(state,demand[-1])
                                state = step(state,demand[0])
                                assert recovered[0] == 0 and recovered[1] == state[1]
                                deficits += max(F(0),1-recovered[1])
                            assert deficits >= (1-9*eps)*L
                            totals["low_run_blocks"] += 1
                    nodes = nxt
    return totals
