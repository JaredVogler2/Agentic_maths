"""Exact common extra tokens at unchanged nominal capacity.

For each possible omission, compute the allowance directly by page remainders.
Check optimality with an independent nominal-capacity greedy test. Equal
deadlines use original input order to choose the latest-deadline heuristic.
"""
from collections import Counter
from random import Random
from statistics import median

from .charging import groups
from .model import Job, repair


def simultaneous(group, extra, B):
    return max(sum((p+d+extra+B-1)//B for p,end in group if end>=d) for _,d in group)


def exact(group, C, B):
    """Return (no omission, vector by omission) for a nominally feasible batch."""
    m = len(group)
    assert m>=2
    full = [B*C+1]*(m+1)
    for t in {d for p,d in group}:
        charge = {i:(p+t+B-1)//B for i,(p,d) in enumerate(group) if d>=t}
        n = len(charge)
        slack = C-sum(charge.values())
        assert slack>=0
        rank = sorted((B*g-group[i][0]-t,i) for i,g in charge.items())
        q,s = divmod(slack,n)
        base = q*B+rank[s][0]
        for i in range(m+1):
            if i not in charge:
                full[i] = min(full[i],base)
        if n==1:
            continue
        for position,(_,i) in enumerate(rank):
            q,s = divmod(slack+charge[i],n-1)
            k = s+int(position<=s)
            full[i] = min(full[i],q*B+rank[k][0])
    return full[-1], full[:-1]


def check_small():
    rng = Random(3741)
    counts = 0
    for _ in range(400):
        B = rng.choice([1,2,3,7,16])
        group = [(rng.randint(1,19),rng.randint(1,9)) for _ in range(rng.randint(2,8))]
        C = simultaneous(group,0,B)+rng.randint(0,5)
        zero,one = exact(group,C,B)
        for i,w in enumerate(one+[zero]):
            kept = [row for j,row in enumerate(group) if j!=i]
            # Literal integer times and direct inequalities on either side.
            for h in (w,w+1):
                z = max(sum((p+t+B-1)//B for p,d in kept if t<=d+h)
                        for t in range(1,max(d for p,d in kept)+h+1))
                assert (z<=C)==(h==w)
            counts += 1
    return counts


def run():
    tests = check_small()
    scores = {"no_omission":[],"certified":[],"latest":[],"largest_prompt":[],"best":[]}
    stats = Counter()
    B = 16
    for name,_,group in groups():
        if name in ("code","conv"):
            continue
        m = len(group)
        C = simultaneous(group,0,B)
        zero,one = exact(group,C,B)
        latest = max(range(m),key=lambda j:group[j][1])
        largest = max(range(m),key=lambda j:group[j][0])
        best = max(range(m),key=lambda j:one[j])
        certificate = B*(((group[latest][0]+B)//B)//(m-1))
        stats["latest_optimal"] += int(one[latest]==one[best])
        stats["largest_optimal"] += int(one[largest]==one[best])
        stats["neither_optimal"] += int(max(one[latest],one[largest])<one[best])
        scores["no_omission"].append(zero)
        scores["certified"].append(certificate)
        scores["latest"].append(one[latest])
        scores["largest_prompt"].append(one[largest])
        scores["best"].append(one[best])
        assert simultaneous(group,zero,B)<=C<simultaneous(group,zero+1,B)
        assert certificate<=one[latest]
        for j in {latest,largest,best}:
            kept = group[:j]+group[j+1:]
            assert simultaneous(kept,one[j],B)<=C<simultaneous(kept,one[j]+1,B)
        # No one-job deletion can support one token beyond the optimum.
        shifted = [Job(i,p,d+one[best]+1,d+one[best]+1) for i,(p,d) in enumerate(group)]
        assert len(repair(shifted,B,C,m,"nominal"))<m-1
    assert len(scores["best"])==5946
    report = [f"Direct all-tick allowance boundaries in 400 small profiles: {tests}.",
              "FreeInference, B=16. Each remaining job may simultaneously exceed d by up to h.",
              "choice groups min_h median_h max_h h_at_least_112 h_at_least_256"]
    for label,v in scores.items():
        report.append(" ".join(map(str,[label,len(v),min(v),median(v),max(v),
                                        sum(x>=112 for x in v),sum(x>=256 for x in v)])))
    report.extend(f"{key} {stats[key]}" for key in sorted(stats))
    report.append("Every optimum is feasible. One more token fails the independent size test.")
    return "\n".join(report)+"\n"
