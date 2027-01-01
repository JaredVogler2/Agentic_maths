"""Exact finite checks for linked forecasting panels. Standard library only.

Rows follow increasing rank under predictor zero. All ranks start at zero.
No model is fitted. Inputs contain derived histograms, relative ranks,
synthetic assignments and prices. No engine identifiers are needed.
"""
from collections import Counter
from functools import lru_cache
from math import isqrt
from pathlib import Path
import json

from metrics import SCALE, TICKS, ceil_div, evaluate, expm1_interval

MODELS = ("cnn_lstm_dualattn", "functional_mlp", "lgbm", "lstm", "transformer")
P = 10**18
D = 2*TICKS
W = P*SCALE
assert SCALE % (D*D) == 0
if not __debug__:
    raise RuntimeError("Run without -O.")


def enclosure(budget, n):
    """Both sums at all forecasts within half a stored tick of the centers."""
    q = budget["squared"]
    a,b = budget["common"]
    # In half-tick units, difference from center SSE at most
    # 4*sum |error in ticks|+n. Bound the sum with Cauchy.
    radius = 4*(isqrt(n*q)+1)+n
    f = SCALE//(D*D)
    # The log of (1+loss) is 1/10-Lipschitz even across zero.
    # exp(-t) >= 1-t and exp(t) <= 1/(1-t).
    return ((4*q-radius)*f, a-ceil_div(a+n*SCALE,10*D)), (
            (4*q+radius)*f, b+ceil_div(b+n*SCALE,10*D-1))


def lower_cost(x, y):
    """Universal lower bounds at any forecast in the half-tick interval."""
    e = x-y*TICKS
    absolute = max(0, 2*abs(e)-1)
    return absolute*absolute*(SCALE//(D*D)), expm1_interval(
        absolute, D*(13 if e<0 else 10))[0]


class Panel:
    def __init__(self, source, cert):
        self.cert = cert
        self.counts = dict(source["truth_counts"])
        self.values = sorted(self.counts)
        self.n = n = sum(self.counts.values())
        self.r = sum(c for y,c in self.counts.items() if y<=15)
        self.rank = cert["ranks"]
        assert len(self.rank)==5 and self.rank[0]==list(range(n))
        self.f = []
        self.hist = []
        self.budgets = []
        for name,ranks in zip(MODELS,self.rank):
            assert sorted(ranks)==list(range(n))
            run = source["runs"][name]
            x = run["forecast_ticks"]
            assert len(x)==n and all(a<b for a,b in zip(x,x[1:]))
            for cut in [ceil_div(n,5)]+[ceil_div(i*n,4) for i in (1,2,3)]:
                assert x[cut]-x[cut-1]>1
            self.f.append([x[j] for j in ranks])
            self.hist.append([dict(h) for h in run["quartile_truth_counts"]])
            self.budgets.append(enclosure(run["score_budget"], n))
        self.bins = [[4*j//n for j in row] for row in self.rank]
        self.miss = [sum(order[i]>=ceil_div(n,5) for order in self.rank)
                     for i in range(n)]
        self.caps = [b[1][index] for index in (0,1) for b in self.budgets]
        # Also permit RMSE and mean exponential score each to rise by 0.001.
        # This covers "no worse after rounding" with a common 0.001 grid.
        for j,(_,u) in enumerate(self.budgets):
            self.caps[j] += ceil_div(2*(isqrt(n*u[0]*SCALE)+1),1000) + n*SCALE//1000000
            self.caps[j+5] += n*SCALE//1000
        self.candidates = [{} for _ in range(3)]
        self.evaluations = 0

    def primal(self):
        verified = 0
        for level, assignments in enumerate(self.cert["assignments"]):
            for count,labels in assignments.items():
                assert Counter(labels)==self.counts
                missed = sum(m for m,y in zip(self.miss,labels) if y<=15)
                assert int(count)==missed
                for rows,q,hist,(lo,hi) in zip(self.f,self.bins,self.hist,self.budgets):
                    scores = evaluate(x-TICKS*y for x,y in zip(rows,labels))
                    upper = enclosure(scores,self.n)[1]
                    assert all(a<b for a,b in zip(upper,lo))
                    if not level:
                        continue
                    for j,h in enumerate(hist):
                        actual = Counter(y for y,b in zip(labels,q) if b==j)
                        if level==2:
                            assert actual==h
                        assert sum(c for y,c in actual.items() if y<=15)==sum(
                                c for y,c in h.items() if y<=15)
                for j in range(level+1):
                    self.candidates[j][missed] = labels
                verified += 1
        return verified

    def prices(self, level, vector, sign):
        """Bound signed misses using only the specified histogram constraints."""
        n = self.n
        m = len(self.values)
        a = [0]*(n+m+([0,20,20*m][level]))
        for k,v in vector.items():
            assert 0<=int(k)<len(a) and isinstance(v,int)
            a[int(k)] = v
        total = sum(a[:n])+sum(a[n+j]*self.counts[y] for j,y in enumerate(self.values))
        if level:
            for b in range(5):
                for d,h in enumerate(self.hist[b]):
                    ix = 4*b+d
                    if level==1:
                        total += a[n+m+ix]*sum(c for y,c in h.items() if y<=15)
                    else:
                        total += sum(a[n+m+ix*m+j]*h.get(y,0)
                                     for j,y in enumerate(self.values))
        for i in range(n):
            blocks = [4*b+self.bins[b][i] for b in range(5)]
            for j,y in enumerate(self.values):
                bound = a[i]+a[n+j]
                if level==1 and y<=15:
                    bound += sum(a[n+m+k] for k in blocks)
                elif level==2:
                    bound += sum(a[n+m+k*m+j] for k in blocks)
                assert bound >= sign*self.miss[i]*int(y<=15)
                self.evaluations += 1
        return total

    def make_costs(self):
        """All possible labels at each row. Reuse across the separating prices."""
        def one(i,y):
            z = [lower_cost(row[i],y) for row in self.f]
            return tuple(a for a,b in z)+tuple(b for a,b in z)
        return [[one(i,y) for y in self.values] for i in range(self.n)]

    def costs_by_class(self, table, prices):
        weights, rent = prices
        assert len(weights)==10 and len(rent)==len(self.values)
        assert all(isinstance(w,int) and w>=0 for w in weights)
        assert all(isinstance(v,int) for v in rent)
        cap = sum(w*b for w,b in zip(weights,self.caps)) + SCALE*sum(
            p*self.counts[y] for p,y in zip(rent,self.values))
        split = sum(y<=15 for y in self.values)
        delta = []
        for row in table:
            pay = [v*SCALE+sum(w*k for w,k in zip(weights,c))
                   for c,v in zip(row,rent)]
            base = min(pay[split:])
            cap -= base
            delta.append(min(pay[:split])-base)
        return cap,delta

    def ceiling(self, target):
        table = self.make_costs()
        cap,delta = self.costs_by_class(table,self.cert["bound"])
        # Nonurgent costs have been subtracted on every row.
        # (score bound - total cost) plus attainable misses bounds the objective.
        bias = [m*W-d for m,d in zip(self.miss,delta)]
        support = cap+sum(max(0,t) for t in bias)
        ceiling = support//W
        extra = [self.costs_by_class(table,prices) for prices in self.cert["refine"]]
        # At fixed total K, only subsets with sum of penalties at most
        # support-K*W survive. A suffix recursion computes the minimum.
        n,r = self.n,self.r
        charge = [(max(0,t),max(0,-t)) for t in bias]
        limit = support-target*W+1
        assert ceiling>=target and limit>0
        @lru_cache(None)
        def lower(i,a,k):
            if a<0 or n-i<a or k<0 or k>5*a:
                return limit
            if not a:
                return sum(t[0] for t in charge[i:])
            e,f = charge[i]
            return min(limit,e+lower(i+1,a,k),f+lower(i+1,a-1,k-self.miss[i]))
        sizes = {}
        path = []
        def visit(i,a,k,slack,used):
            if lower(i,a,k)>slack:
                return
            if not a:
                assert k==0
                for j,(bound,arr) in enumerate(extra):
                    if sum(arr[u] for u in path)>bound:
                        used[j]+=1
                        return
                raise ArithmeticError(("unexcluded subset",path))
            e,f = charge[i]
            visit(i+1,a,k,slack-e,used)
            path.append(i)
            visit(i+1,a-1,k-self.miss[i],slack-f,used)
            path.pop()
        for k in range(target+1,ceiling+1):
            counts = [0]*len(extra)
            visit(0,r,k,support-k*W,counts)
            sizes[str(k)] = {"survive_first":sum(counts), "excluded":counts}
        states = lower.cache_info().currsize
        lower.cache_clear()
        return {"integer_upper":ceiling, "separations":sizes,
                "suffix_states":states, "extra_tests":len(extra)}

    def run(self):
        witnesses = self.primal()
        pairs = []
        for level,ps in enumerate(self.cert["prices"]):
            mn = -self.prices(level,ps[0],-1)
            mx = max(self.candidates[level])
            if level:
                assert mx==self.prices(level,ps[1],1)
            assert mn==min(self.candidates[level])
            pairs.append([mn,mx])
        info = self.ceiling(pairs[0][1])
        return dict(extremes=pairs, synthetic_lists=witnesses,
                    price_inequalities=self.evaluations, upper_audit=info)


def run(root):
    src = json.loads((root/"distributions.json").read_text())
    cert = json.loads((root/"linked.json").read_text())
    sets = [{0} for _ in range(3)]
    reports = {}
    assert sorted(src)==sorted(cert)==["FD001","FD002","FD003","FD004"]
    for key in sorted(src):
        panel = Panel(src[key],cert[key])
        reports[key] = panel.run()
        sets = [{a+b for a in S for b in choices}
                for S,choices in zip(sets,panel.candidates)]
        expm1_interval.cache_clear()
    for s in sets:
        assert s==set(range(min(s),max(s)+1))
    return dict(by_cohort=reports, all_counts=[[min(s),max(s)] for s in sets])


if __name__ == "__main__":
    print(json.dumps(run(Path(__file__).resolve().parents[1]/"evidence"),indent=2))
