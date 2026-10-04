"""For a MINLPLib .sol point, evaluate each head-loss equation with the point's OWN flows/heads/areas:
absolute residual (as MINLPLib measures it) vs relative head-loss error. Explains 'infeas 8e-7' vs gross infeasibility."""
import re, sys
from wnd_instance import parse
gms, sol = sys.argv[1], sys.argv[2]
text = open(gms).read()
vals = {p[0]: float(p[1]) for p in (l.split() for l in open(sol)) if len(p) == 2}
n = 0; worst_abs = 0; worst_rel = 0; worst = None
for m in re.finditer(r'SignPower\((x\d+),1\.852\)\s*-\s*([\d.eE+-]+)\*\(1\.27323954473516\*(x\d+)\)\*\*2\.435\*\(\s*(x\d+)\s*-\s*(x\d+)\)', text.replace('\n', ' ').replace('  ', ' ')):
    q, K, A, i, j = m.group(1), float(m.group(2)), m.group(3), m.group(4), m.group(5)
    qv = vals.get(q, 0.0); lhs = (abs(qv) ** 1.852) * (1 if qv >= 0 else -1)
    dh = vals.get(i, 0.0) - vals.get(j, 0.0)
    rhs = K * (1.27323954473516 * vals[A]) ** 2.435 * dh
    absr = abs(lhs - rhs)
    R = 1 / (K * (1.27323954473516 * vals[A]) ** 2.435)
    dh_true = R * lhs  # head loss implied by the flow
    rel = abs(dh - dh_true)
    n += 1
    if rel > worst_rel: worst_rel, worst = rel, (q, qv, dh, dh_true, absr)
    worst_abs = max(worst_abs, absr)
print(f'{sol.split("/")[-1]}: head-loss equations checked {n}; max |abs residual| {worst_abs:.2e}; '
      f'max |dh - R*phi(q)| = {worst_rel:.4f} m at {worst}')
