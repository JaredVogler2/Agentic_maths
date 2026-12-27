"""Read the three grid CSVs and compare paired means after five updates."""
from pathlib import Path
import csv
from collections import Counter,defaultdict
import sys

results=defaultdict(list)
for offset in [0,200,400]:
    rows=list(csv.DictReader((Path(sys.argv[1])/f"grid_{offset}.csv").open()))
    assert len(rows)==len({(r['setup'],r['expiry'],r['mult'],r['iteration']) for r in rows})==216
    assert all(int(r["offset"])==offset for r in rows)
    if offset==0:
        print("Maximum error vs 216 published means",max(float(r["baseline_abs_error"]) for r in rows))
    signs=[]
    for r in rows:
        if r['iteration']!='5':continue
        key=tuple(int(r[x]) for x in ['setup','expiry','mult'])
        delta=float(r['paired_change'])
        results[key].append(delta)
        signs.append((delta>0)-(delta<0))
    print(offset,"lower tied higher",*(signs.count(x) for x in [-1,0,1]))
assert len(results)==36 and all(len(v)==3 for v in results.values())
for expiry in [5,20,80,None]:
    a=[v for k,v in results.items() if expiry is None or k[1]==expiry]
    d=[x for v in a for x in v]
    print("expiry",expiry,"lower tied higher",sum(x<0 for x in d),d.count(0),sum(x>0 for x in d))
    print("settings always lower, always tied, always higher, mixed",
          sum(max(v)<0 for v in a),sum(not any(v) for v in a),sum(min(v)>0 for v in a),
          sum(len(set((x>0)-(x<0) for x in v))>1 for v in a))
