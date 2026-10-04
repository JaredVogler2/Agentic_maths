"""Certified optimum table for the regular family a = (N+1, N, ..., 2) (S1 Examples 1-3), N = 5..27.
C values (venum, regular_flip.txt + regular_noflip.txt) are re-derived independently in Python (pdef.v_shapes +
total_completion, exact ints) for N <= PYMAX, and the optimum's rank pattern is compared with the period-4 pattern
R L L R R L L ... (c_1 on the right). Output: markdown table regular_table.md."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'verification'))
from pdef import total_completion, v_shapes
PYMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 21
rows = {}
for f in ('regular_flip.txt', 'regular_noflip.txt'):
    for line in open(f):
        kv = dict(t.split('=', 1) for t in line.split()); rows[int(kv['N'])] = kv
out = ['| N | n = N-1 | optimum sum C_j (exact) | #optimal V-shapes | |V_II| | optimal schedule (one of the mirror pair) | period-4 pattern | Python re-check |', '|---|---|---|---|---|---|---|---|']
npy = 0
for N in sorted(rows):
    kv = rows[N]; n = N - 1
    a = list(range(N + 1, 1, -1)); mx = a[0]; rest = a[1:]
    c = rest  # descending
    seq = [int(x) for x in kv['optseq'].split(',')]
    L = seq[:seq.index(2)]; side = {x: 'L' for x in L}
    s = ''.join(side.get(x, 'R') for x in c[:-1])
    if s[0] == 'L': s = s.translate(str.maketrans('LR', 'RL'))
    p4 = ''.join('RLLR'[i % 4] for i in range(n - 1))
    chk = '-'
    if N <= PYMAX:
        best = None; cnt = 0
        for v in v_shapes(rest):
            val = total_completion([mx] + v)
            if best is None or val < best: best, cnt = val, 1
            elif val == best: cnt += 1
        chk = 'agree' if (best == int(kv['opt']) and cnt == int(kv['nopt']) and total_completion([mx] + seq) == best) else 'DISAGREE'
        npy += 1
    out.append(f"| {N} | {n} | {kv['opt']} | {kv['nopt']} | {kv['nVII']} | ({mx}, {', '.join(map(str, seq))}) | {'yes' if s == p4 else 'NO'} | {chk} |")
if PYMAX >= 23:  # the committed table records the full Python re-check; smaller runs (verify_all.sh) only print
    open('regular_table.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[-4:]))
print(f"rows={len(rows)} python_rechecked={npy} disagreements={sum('DISAGREE' in r for r in out)} non_period4={sum('| NO |' in r for r in out)}")
