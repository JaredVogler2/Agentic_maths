"""Offline deterministic replay. This script reads, compares and never rewrites evidence."""
from pathlib import Path
import sys
import json
from scripts import moving,cyclic,multi,cross,threshold_audit

from quickcheck import main as quickcheck
from scripts.checks import run
from scripts.finite_checks import run as finite
from scripts.charging import run as charging
from scripts.allowance import run as allowance
from scripts.trace import evaluate
from scripts.current import evaluate as current

ROOT = Path(__file__).resolve().parent / "evidence"


def compare(name, observed):
    if observed != (ROOT / name).read_text(encoding="utf-8"):
        raise AssertionError("Replay differs from " + name)


def main():
    if not __debug__:
        raise SystemExit("Please run without -O.")
    if sys.argv[1:]:
        raise SystemExit("Usage: python -B replay.py")
    quickcheck()
    checks = run()
    compare("checks.txt", checks)
    print(checks, end="", flush=True)
    extra = finite()
    compare("finite_checks.txt", extra)
    print(extra, end="", flush=True)
    cases, summary = evaluate()
    compare("trace_cases.csv", cases)
    compare("trace_summary.txt", summary)
    print(summary, end="")
    cases, summary = current()
    compare("current_cases.csv", cases)
    compare("current_summary.txt", summary)
    print(summary, end="")
    extra = charging()
    compare("charging.txt", extra)
    print(extra, end="")
    extra = allowance()
    compare("allowance.txt", extra)
    print(extra, end="")
    for name,observed in [('moving',moving.stress()),
                          ('multi',multi.run()), ('cross',cross.run()),
                          ('threshold_audit',threshold_audit.run()),
                          ('cyclic',dict(audit=cyclic.replay(),drop=cyclic.small_control()))]:
        compare(name+'.json',json.dumps(observed,indent=2,sort_keys=True)+'\n')
        print(name,'certificate and independent stress cases passed.')
    from scripts import sharing,shared_bound,shared_witness
    assert shared_bound.run()==json.loads((sharing.BASE/'bounds.json').read_text())
    assert shared_witness.tiny()==json.loads((sharing.BASE/'unrolled.json').read_text())
    print('PASS shared-page examples, threshold checks and direct time enumeration',flush=True)
    for sub in ('','overlap'):
        folder=sharing.BASE/sub
        expected=json.loads((folder/'shared.json').read_text())
        assert sharing.report(folder)==expected
        assert sharing.report(folder,shared_witness.compute)==expected
        print('PASS shared/private peaks and deletion masks',sub or 'primary',flush=True)
    from scripts import (shared_cycle, shared_floor, shared_sparse,
                         shared_group_budget, shared_remainder, shared_retention, shared_regimes,
                         aggregate, aggregate_test, disclosure, disclosure_test,
                         fixed_counts, fixed_counts_test)
    for module in (shared_cycle, shared_floor, shared_sparse,
                   shared_group_budget, shared_remainder, shared_retention, shared_regimes):
        assert module.run()==json.loads(module.OUTPUT.read_text())
        print("PASS",module.__name__,flush=True)
    for module in (aggregate, aggregate_test, disclosure, disclosure_test, fixed_counts, fixed_counts_test):
        data=module.both() if module is disclosure else module.run()
        assert data==json.loads(module.OUT.read_text()), module.__name__
        print("PASS",module.__name__,flush=True)
    from scripts import before_budget, budget_check, exact_counts, count_check
    for module in (before_budget, budget_check, exact_counts, count_check):
        tag=module.__name__.split('.')[-1]
        expected=json.loads((sharing.BASE/(tag+'.json')).read_text())
        assert module.run()==expected,tag
        print('PASS',tag,flush=True)
    print("PASS: all offline evidence matches.")


if __name__ == "__main__":
    main()
