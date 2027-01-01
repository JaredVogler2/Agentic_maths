"""Compare urgent omissions while the forecast cutoff moves with the horizon."""
from collections import Counter
from itertools import accumulate
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
TRADES = ROOT / "evidence/trades.json"


def matrices(frequencies, trades):
    # Two sparse tables in (truth, forecast) order.
    targets = sorted(frequencies.elements())
    k, r = (len(targets)+4)//5, sum(t <= 15 for t in targets)
    missing = Counter(zip(targets[r:r+k]+targets[:r]+targets[r+k:], targets))
    served = Counter({(y,y):n for y,n in frequencies.items()})
    for y, x, count in trades:
        served[y,y] -= count
        served[y,x] += count
    return targets[k-1]-15, (missing, served)


def curve(table, d):
    """Count the integer intervals [y, x-d) covering each horizon from 0 to 251."""
    assert -126 <= d <= 126
    delta = [0]*252
    for (y, x), count in table.items():
        assert 0 <= y <= 125 and 0 <= x <= 125 and count >= 0
        if y < x-d:
            delta[y] += count
            delta[x-d] -= count
    return list(accumulate(delta))


def verify(panels, trade_path):
    changes = json.loads(trade_path.read_text(encoding="ascii"))
    checks = 0
    for name, panel in panels.items():
        f = Counter(dict(panel["truth_counts"]))
        d, tables = matrices(f, changes[name]["good_trades"])
        areas = []
        for table in tables:
            errors = Counter()
            for (y,x),count in table.items():
                errors[x-y] += count
            a = {j:sum(curve(table,j)) for j in range(-126,127)}
            for j in range(-125,126):
                assert a[j-1]-2*a[j]+a[j+1] == errors[j]
                assert a[j] == sum(max(0,e-j)*n for e,n in errors.items())
            areas.append(a)
        assert areas[0] == areas[1]
        checks += len(areas[0])
        first, second = [curve(t,d) for t in tables]
        assert first[15] > second[15] and any(x < y for x,y in zip(first, second))
        assert areas[0][d] == {"FD001":135, "FD002":1219, "FD003":193, "FD004":705}[name]
        print(name, "forecast cutoff offset", d, "common missed-service area", areas[0][d])
        if name == "FD002" and trade_path.resolve() == TRADES.resolve():
            assert d == 3 and (first[15],second[15],first[68],second[68]) == (46,0,0,17)
            assert sum(v for t,v in f.items() if t <= 71) == 112
    print("Equal missed-service areas and error reconstruction across", checks, "offset cases")
