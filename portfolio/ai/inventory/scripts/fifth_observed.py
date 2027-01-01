"""Exploratory check of the critical observation in the archived county data.

Use the study's untouched archived input and frozen profile counts.
No external query and no identifiers in the output.
"""
import csv
from collections import Counter,defaultdict
from fractions import Fraction as F
import gzip
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"evidence"


def run(folder=ROOT):
    payload=gzip.decompress((folder/"sales.csv.gz").read_bytes())
    ledger=json.loads((folder/"sales_source.json").read_bytes())
    assert hashlib.sha256(payload).hexdigest()==ledger["data_sha256"]
    profiles=json.loads((folder/"sales.json").read_bytes())["profiles"]
    histories=defaultdict(dict)
    seen=0
    for row in csv.DictReader(io.StringIO(payload.decode())):
        group=histories[row["calendar_year"],row["item_code"]]
        month=int(row["cal_month_num"])
        assert month not in group and month in (6,7,8,9,11)
        group[month]=(row["whs_sales"],row["rtl_sales"])
        seen+=1
    assert seen==118899
    observed=[]
    for year in ("2026","2019"):
        for column,field in enumerate(("whs_sales","rtl_sales")):
            matches=set()
            zs=[]
            for (y,code),hist in histories.items():
                if y!=year:
                    continue
                cells=[hist[m][column] for m in range(6,10) if m in hist and hist[m][column]]
                if len(cells)!=4:
                    continue
                values=list(map(F,cells))
                a=min(values)
                span=max(values)-a
                if a<0 or span<=0:
                    continue
                if Counter(6*(v-a) for v in values)!=Counter((0,span,span,6*span)):
                    continue
                matches.add(code)
                if 11 in hist and hist[11][column]:
                    new=F(hist[11][column])
                    if new>=0:
                        zs.append(6*(new-a)/span)
            profile=profiles[year][field]
            assert sorted(matches)==profile["matched_item_codes"]
            assert len(zs)==profile["november"]
            assert sum(z not in (0,1,6) for z in zs)==profile["outside"]
            assert all(z==2 or z<=1 or z>=3 for z in zs)
            observed.append((len(matches),len(zs),zs.count(2)))
            print(year,field,"matches",len(matches),"usable",len(zs),"critical",zs.count(2))
    assert observed==[(12,12,1),(3,3,0),(12,10,2),(2,2,0)]
    assert (F("0.000433")-F("0.006"))/2 < -F("0.0025")
    print("PASS all 27 usable fifth observations, 3 critical by panel count")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    run()
