"""Run the unpruned, downward-rounded scan at the 12 supplementary planes."""
from fractions import Fraction as F
from pathlib import Path
from subprocess import run
import sys
from mixture import SUPPORT, parameters, forward

if not __debug__:
    raise SystemExit("Enable assertions")

swap = {68: (3, (30, 40, 49, 58, 67), (6, 10, 14, 18, 24)),
        69: (2, (22, 32, 45, 57, 68), (4, 8, 13, 18, 24)),
        71: (3, (39, 48, 58, 65, 71), (16, 22, 29, 35, 40)),
        72: (3, (25, 35, 48, 59, 71), (10, 16, 24, 31, 40))}
log = Path("results/referee.txt").read_text().splitlines()
ref = [F(z.split()[-1]) for z in log if z.startswith("increase ")]
inputs, expected = [], []
for ((h, M), rows), check in zip(SUPPORT.items(), ref, strict=True):
    k, times, cuts = swap[M]
    alt = list(rows)
    alt[k-1] = (times, cuts)
    w, v, A, B = parameters(h, rows)
    _, new, _, _ = parameters(h, alt)
    assert new-v == check > 0
    for j in range(3):
        # Solve two equalities e+U*a+V*b = new directly.
        (x, a, b), (y, c, d) = [forward(h, *r) for i, r in enumerate(rows) if i != j]
        U = ((new-x)*d-(new-y)*b)/(a*d-c*b)
        V = ((new-y)*a-(new-x)*c)/(a*d-c*b)
        assert 0 < U < 22000 and 0 < V < 22000
        inputs.append(f"{h} {M} {int(U*10**9)} {int(V*10**9)} {int((new+(U+V)/10)*10**12)+1}")
        expected.append({t for t, _ in rows} | ({times} if k == j+1 else set()))

p = run([sys.argv[1], "--tilts"], input="\n".join(inputs)+"\n", text=True,
        capture_output=True, check=True)
tests = 0
for i, (part, wanted) in enumerate(zip(p.stdout.split("p0=")[1:], expected, strict=True)):
    lines = part.splitlines()
    found = {tuple(map(int, line.split()[1:])) for line in lines[1:-1]}
    assert found == wanted
    tests += int(lines[-1].split()[1])
    print(lines[0], "tilt", i % 3+1, lines[-1], "all dates matched")
assert tests == 3*48674094
print("Five-look evaluations across all tilted comparisons", tests)
