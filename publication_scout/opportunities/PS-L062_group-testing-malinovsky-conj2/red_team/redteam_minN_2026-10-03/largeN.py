"""Part 2c: exact gaps GPTA* - OPT for two-valued vectors (j units at a, N-j at b, a < b), N = 7..11, j = 1..N-1,
at three (a,b) points. Uses gscan (int128 exact; ADAPT also computed). Prints exact fractions."""
import subprocess
from fractions import Fraction as F
pts = [(1000, 300, 375), (1000, 293, 381), (1000, 330, 340)]
lines = []
for N in range(7, 12):
    for (M, ka, kb) in pts:
        for j in range(1, N):
            lines.append(f"{M} {N} " + ' '.join([str(ka)] * j + [str(kb)] * (N - j)))
out = subprocess.run(['nice', './gscan', '1'], input='\n'.join(lines) + '\n', capture_output=True, text=True, check=True).stdout.split('\n')
n = 0; nviol = 0; nad = 0
for ln in out:
    if not ln.strip(): continue
    t = ln.split(); M, N = int(t[0]), int(t[1]); ks = list(map(int, t[2:2+N]))
    o, g, ad, gap = (F(int(z), M**N) for z in t[2+N:6+N]); n += 1
    j = ks.count(ks[0]); nviol += gap > 0; nad += ad != o
    print(f"N={N:2d} a={ks[0]}/{M} x{j}, b={ks[-1]}/{M} x{N-j}: OPT={float(o):.10f} GPTA*={float(g):.10f} "
          f"gap={gap} ({float(gap):.6e}) {'VIOLATION' if gap > 0 else ''}")
assert n == len(lines)
print(f"checked {n} instances; violations {nviol}; ADAPT != OPT in {nad}")
