"""2026 supplement. All complete groups by model, no original request identifiers."""
import csv
import hashlib
import io
from collections import Counter

from .freeinference import EXTRACTS, MODELS
from .independent import audit_optimum
from .model import Job, peak, robust_optimum


def evaluate():
    B = 16
    N = 32
    buf = io.StringIO()
    write = csv.writer(buf, lineterminator="\n").writerow
    write(["label","first_zero_based","Gamma","cap_rule","nominal_pages",
           "robust_pages","tail_pages","minimum_drops","one_larger_subsets_retested",
           "omitted_zero_based"])
    values = {}
    digest = hashlib.sha256()
    checks = cases = batches = rows = 0
    for name in MODELS:
        raw = (EXTRACTS/(name+".csv")).read_text(encoding="utf-8")
        digest.update((name+"\n"+raw).encode())
        data = [(int(r["prompt"]), int(r["generated"])) for r in csv.DictReader(io.StringIO(raw))]
        rows += len(data)
        for start in range(0,len(data)-N+1,N):
            batches += 1
            for rule in ("+1","2d"):
                jobs = [Job(i,p,d,d+1 if rule=="+1" else 2*d)
                        for i,(p,d) in enumerate(data[start:start+N])]
                C = peak(jobs,B,1,"nominal")
                for G in (1,4):
                    U = peak(jobs,B,G,"tail")
                    Z = peak(jobs,B,G)
                    kept = robust_optimum(jobs,B,C,G)
                    trials = audit_optimum(jobs,kept,B,G,C,Z)
                    checks += trials
                    loss = N - len(kept)
                    drops = sorted(j.i for j in set(jobs).difference(kept))
                    assert len(drops) == loss
                    write([name,start,G,rule,C,Z,U,loss,trials," ".join(map(str,drops))])
                    for key in (name,"all"):
                        values.setdefault((key,G,rule),[]).append((C,Z-C,U>C,loss))
                    cases += 1
    report = ["label G rule cohorts any >1page >1pct max_extra tail_violations loss_hist"]
    for (label,G,rule),v in sorted(values.items()):
        hist = Counter(loss for _,_,_,loss in v)
        item = ",".join(f"{k}={hist[k]}" for k in sorted(hist))
        report.append(" ".join(map(str,[label,G,rule,len(v),
                     sum(x>0 for _,x,_,_ in v),sum(x>1 for _,x,_,_ in v),
                     sum(100*x>C for C,x,_,_ in v),max(x for _,x,_,_ in v),
                     sum(fail for _,_,fail,_ in v),item])))
    report.append(f"Positive rows {rows}, complete cohorts {batches}, cases {cases}, one-larger subsets retested {checks}")
    report.append("Combined ordered input SHA256 " + digest.hexdigest())
    return buf.getvalue(),"\n".join(report)+"\n"
