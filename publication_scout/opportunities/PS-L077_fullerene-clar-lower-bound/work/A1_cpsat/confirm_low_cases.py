"""Method A cross-check for the sweep: CP-SAT exact Clar number for every graph the C engine listed with C <= T
(v = 72..110), asserting equality with the C engine's exact value."""
import sys, io, subprocess, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullerene_io import read_planar_code
from clar_cpsat import clar_cpsat
tot = 0
for v in map(int, sys.argv[1:]):
    f = f'A2_cengine/out/v{v}.txt'
    if not os.path.exists(f): continue
    want = {int(a): int(b) for a, b in (l.split() for l in open(f))}
    if not want: print(f'v={v}: no listed graphs'); continue
    data = subprocess.run(['buckygen/buckygen-1.1/buckygen', '-d', f'{v}d'], capture_output=True).stdout
    got = {}
    for i, adj in enumerate(read_planar_code(io.BytesIO(data))):
        if i in want: got[i] = clar_cpsat(adj)
    bad = [i for i in want if got[i] != want[i]]
    tot += len(want)
    print(f'v={v}: {len(want)} listed graphs, CP-SAT agrees on {len(want)-len(bad)}', flush=True)
    assert not bad, bad
print(f'TOTAL {tot} low-Clar graphs confirmed by CP-SAT')
