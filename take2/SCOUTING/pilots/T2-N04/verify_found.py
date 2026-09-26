"""Re-verify every point file in data/ls_found/ (name arc_q{q}_r{r}_n{n}_*.txt) with checker 1 (pg2.py) and the
independent checker 2 (checker2.gp in PARI/GP)."""
import glob, re, subprocess, sys
from pg2 import check_arc
files = sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else 'data/ls_found/*.txt'))
for fn in files:
    q, r, n = map(int, re.search(r'q(\d+)_r(\d+)_n(\d+)', fn).groups())
    P = [tuple(map(int, l.split())) for l in open(fn) if l.strip()]
    n1, mx1, spec = check_arc(P, q)
    prog = 'read("checker2.gp"); v=arccheck(%d,%s); print(v[1]," ",v[2]," ",v[3]);' % (q, str([list(p) for p in P]).replace(' ', ''))
    g = subprocess.run(['gp', '-q', '-f'], input=prog, capture_output=True, text=True, timeout=120).stdout.split()
    ok = (n1 == n and mx1 <= r and int(g[0]) == n and int(g[1]) <= r and int(g[2]) == q*q+q+1)
    print(f"{fn}: checker1 n={n1} max={mx1}; checker2 n={g[0]} max={g[1]} lines={g[2]} -> {'VALID (%d,%d)-arc in PG(2,%d)' % (n, r, q) if ok else 'INVALID'}; spectrum={spec}")
