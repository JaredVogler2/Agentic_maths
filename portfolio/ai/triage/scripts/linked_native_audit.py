"""Independent linked-row check. Pass evidence directory, NASA ZIP and Yan ZIP."""
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile


NAMES = ("cnn_lstm_dualattn","functional_mlp","lgbm","lstm","transformer")
MAIN = "regime_conformal_rul/results/runs/20260707_190352_104b1180_081591bd/prediction_cache/"
NASA = "74bef434a34db25c7bf72e668ea4cd52afe5f2cf8e44367c55a82bfd91a5a34f"
DEPOT = "8cd12ee0a2d77575de2272c7d5f9e7a0831cf230b7f9488e8ce49ce727d3718b"


def read(file,digest):
    raw = file.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return ZipFile(BytesIO(raw))


def totals(p, y):
    sq,v = D(0),D(0)
    for x,t in zip(p,y):
        e = x-t
        sq += e*e
        v += (e/(10 if e>0 else -13)).exp()-1
    return sq,v


def reconcile(root,truth,source):
    import pyarrow.parquet as pq
    labels = read(truth,NASA)
    predictions = read(source,DEPOT)
    data = json.loads((root/'distributions.json').read_text())
    cert = json.loads((root/'linked.json').read_text())
    result = {}
    for cohort in sorted(cert):
        actual = [min(125,int(s)) for s in labels.read("RUL_"+cohort+".txt").split()]
        assert Counter(actual)==dict(data[cohort]["truth_counts"])
        n = len(actual)
        all_y = [v for group in cert[cohort]["assignments"] for v in group.values()]
        scores = [int(k) for group in cert[cohort]["assignments"] for k in group]
        tally = Counter()
        observed = 0
        max_radius = F(0)
        margins = []
        for j,name in enumerate(NAMES):
            path = MAIN+name+"_"+cohort+".parquet"
            # Read serialized test rows, never execute code from the ZIP.
            items = pq.ParquetFile(BytesIO(predictions.read(path))).read(use_threads=False).to_pylist()
            rows = [a for a in items if a['split']=='test']
            assert [a["y_true"] for a in rows]==actual
            idx = [(a['regime'],a['y_true']) for a in rows]
            if j==0:
                order_info = idx
            assert idx==order_info
            x = [a["y_pred"] for a in rows]
            order = sorted(range(n),key=lambda i:x[i])
            assert len(set(x))==n
            if not j:
                canonical = order.copy()
                true_list = [actual[i] for i in canonical]
                assert true_list not in all_y
            model = data[cohort]['runs'][name]
            assert [canonical[i] for i in sorted(range(n),key=cert[cohort]['ranks'][j].__getitem__)]==order
            labels_by_rank = [actual[i] for i in order]
            for t,h in enumerate(model['quartile_truth_counts']):
                lo,hi = (t*n+3)//4,((t+1)*n+3)//4
                assert Counter(labels_by_rank[lo:hi])==dict(h)
            observed += sum(y<=15 for y in labels_by_rank[(n+4)//5:])
            ticks = [round(10000*F(x[i])) for i in order]
            assert ticks==model['forecast_ticks']
            max_radius = max(max_radius,max(abs(t-10000*F(x[i])) for i,t in zip(order,ticks)))
            assert max_radius <= F(1,2)
            rawq,rawa = totals([D(t)/10000 for t in ticks],labels_by_rank)
            budget = model['score_budget']
            assert rawq*10**8 == budget['squared']
            lo,hi = budget['common']
            assert lo <= rawa*10**22 <= hi
            native = [D.from_float(x[i]) for i in canonical]
            q,a = totals(native,true_list)
            selected = set(order[:(n+4)//5])
            for r,y in enumerate(all_y):
                tally[r] += sum(t<=15 and i not in selected for t,i in zip(y,canonical))
                v,w = totals(native,y)
                assert q>v and a>w
                margins.append(((q/n).sqrt()-(v/n).sqrt(),(a-w)/n))
        assert [tally[i] for i in range(len(all_y))]==scores
        result[cohort] = dict(rows=n, forecasts=n*5,observed_misses=observed,
                              distinct_truth_regime=len(set(order_info)),
                              largest_duplicate_group=max(Counter(order_info).values()),
                              witnesses=len(all_y),native_comparisons=len(margins)*2,
                              largest_tick_error=str(max_radius),
                              min_margin_RMSE=f"{min(z[0] for z in margins):.12g}",
                              min_margin_mean_A=f"{min(z[1] for z in margins):.12g}")
    return result


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with localcontext() as ctx:
        ctx.prec=65
        print(json.dumps(reconcile(*(Path(a) for a in sys.argv[1:])),indent=2))
