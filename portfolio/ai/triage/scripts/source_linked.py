"""Reconcile the relative forecast ranks with both public archives.

Supply the same --nasa and --archive arguments as for extract.py. Reads
pinned data only, never executes code in the archives and writes nothing.
The output consists of aggregate test counts.
"""
from argparse import ArgumentParser
from fractions import Fraction
from io import BytesIO
from math import expm1, fsum
from pathlib import Path
import json

from extract import archive, BASE, NASA, ZENODO, MAIN, NAMES
from metrics import TICKS
from linked import MODELS


def main():
    import pyarrow.parquet as pq
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--nasa",type=Path)
    parser.add_argument("--archive",type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]/"evidence"
    cert = json.loads((root/"linked.json").read_text())
    data = json.loads((root/"distributions.json").read_text())
    truth = archive(NASA,args.nasa)
    forecasts = archive(ZENODO,args.archive)
    assert tuple(NAMES)==MODELS and __debug__
    for subset,meta in cert.items():
        actual = [min(125,int(s)) for s in truth.read("RUL_"+subset+".txt").split()]
        pred,groups = [],[]
        for model in MODELS:
            src = BASE+MAIN+"/prediction_cache/"+model+"_"+subset+".parquet"
            table = pq.read_table(BytesIO(forecasts.read(src)),use_threads=False).to_pydict()
            ids = [i for i,s in enumerate(table["split"]) if s=="test"]
            assert [table["y_true"][i] for i in ids]==actual
            groups.append([table["regime"][i] for i in ids])
            p = [table["y_pred"][i] for i in ids]
            assert len(set(p))==len(p)
            pred.append(p)
        assert all(g==groups[0] for g in groups)
        n = len(actual)
        order = sorted(range(n),key=pred[0].__getitem__)
        base = [actual[i] for i in order]
        assignments = [w for regime in meta["assignments"] for w in regime.values()]
        assert all(w!=base and sorted(w)==sorted(base) for w in assignments)
        totals = [0]*len(assignments)
        for j,name in enumerate(MODELS):
            p = [pred[j][i] for i in order]
            ranks = {z:k for k,z in enumerate(sorted(p))}
            assert [ranks[z] for z in p]==meta["ranks"][j]
            centers = data[subset]["runs"][name]["forecast_ticks"]
            assert all(abs(2*(Fraction(x)*TICKS-y))<=1 for x,y in zip(sorted(p),centers))
            picked = set(sorted(range(n),key=p.__getitem__)[:(n+4)//5])
            def scores(w):
                e = [x-y for x,y in zip(p,w)]
                return fsum(t*t for t in e),fsum(expm1(max(t/10,-t/13)) for t in e)
            q,e = scores(base)
            for k,w in enumerate(assignments):
                q1,e1 = scores(w)
                assert q1<q and e1<e
                totals[k]+=sum(y<=15 and i not in picked for i,y in enumerate(w))
        assert totals==[int(k) for regime in meta["assignments"] for k in regime]
        print(subset, n, "rows,", 5*n, "forecast intervals,", len(totals),
              "linked assignments verified with native forecasts")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O.")
    main()
