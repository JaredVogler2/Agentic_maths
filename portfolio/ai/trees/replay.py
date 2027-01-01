"""Offline deterministic replay over mathematical fixtures and frozen rank data."""
import os
import sys
import io
from contextlib import redirect_stdout
from pathlib import Path

for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[key]="1"

from quickcheck import main as quickcheck
from scripts import audit,empirical,drift,siblings,ties,dispatch,transfer,frontier
from scripts import refresh,recheck_refresh
from scripts.design import checked_flow

HERE=Path(__file__).resolve().parent/"evidence"


def compare(folder,name,text,emit=True):
    if (folder/name).read_text(encoding="utf-8")!=text:
        raise ValueError("Different result for "+name)
    if emit:
        print(text,end="",flush=True)


def main():
    if not __debug__ or len(sys.argv)!=1:
        raise SystemExit("Usage: python -B replay.py (without -O)")
    quickcheck()
    compare(HERE,"checks.txt",audit.run())
    compare(HERE,"topk_tests.txt",siblings.tests())
    compare(HERE,"frontier.txt",frontier.run())
    out=io.StringIO()
    with redirect_stdout(out):
        dispatch.small(dispatch.designs()['dispatch'][:64])
        print('PASS. Replayed all held-out means and certified both sibling examples.')
    compare(HERE,"dispatch.txt",out.getvalue())
    for model,folder in [("0.8B",HERE),("2B",HERE/"larger")]:
        checked_flow.cache_clear()
        print("Panel",model,flush=True)
        records,hist,report=empirical.evaluate(folder)
        compare(folder,"designs.csv",records,False)
        compare(folder,"histograms.csv",hist,False)
        compare(folder,"empirical.txt",report)
        compare(folder,"drift.txt",drift.report(folder))
        records,report=ties.bounds(folder)
        compare(folder,"ties.csv",records,False)
        compare(folder,"ties.txt",report)
        records,report=siblings.audit(folder)
        compare(folder,"topk.csv",records,False)
        compare(folder,"topk.txt",report)
    rows,report=transfer.summary(HERE)
    compare(HERE,"transfer.csv",rows,False)
    compare(HERE,"transfer.txt",report)
    rows,report=refresh.run(HERE)
    compare(HERE,"refresh.csv",rows,False)
    compare(HERE,"refresh.txt",report)
    compare(HERE,"refresh_check.txt",recheck_refresh.verify(HERE))
    from scripts import all_ties,cross_family,chain_control,native_check
    folder=HERE/'dory'
    checked_flow.cache_clear()
    print("Panel Dory 2.0 4B",flush=True)
    records,hist,report=empirical.evaluate(folder)
    compare(folder,"designs.csv",records,False)
    compare(folder,"histograms.csv",hist,False)
    compare(folder,"empirical.txt",report)
    print(native_check.summary(folder),flush=True)
    rows,report=all_ties.run(HERE)
    compare(HERE,'all_ties.csv',rows,False)
    compare(HERE,'all_ties.txt',report)
    rows,report,fresh,detail=cross_family.run(HERE)
    compare(HERE,'cross.csv',rows,False)
    compare(HERE,'cross.txt',report)
    compare(HERE,'cross_refresh.csv',fresh,False)
    compare(HERE,'cross_refresh.txt',detail)
    compare(HERE,'chain.txt',chain_control.run(HERE))
    import json
    from scripts import protection_test,tickets
    for module,name in [(protection_test,'protection'),(tickets,'tickets')]:
        result=module.run()
        assert result==json.loads((HERE/(name+'.json')).read_text())
        print('PASS',name,result.get('totals',result.get('menus')),flush=True)
    print("PASS: all offline replay results match.")


if __name__=="__main__":
    main()
