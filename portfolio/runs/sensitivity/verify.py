"""Replay all sensitivity checks and compare coefficients and transcripts."""

from pathlib import Path
import subprocess
import sys
from fractions import Fraction as F
from importlib.util import spec_from_file_location, module_from_spec

if not __debug__:
    raise SystemExit("Run with assertions enabled.")
root = Path(__file__).resolve().parent


def module(name):
    spec = spec_from_file_location(name, root / (name + ".py"))
    code = module_from_spec(spec)
    spec.loader.exec_module(code)
    return code


r = module("radius")
s = module("run_states")
for k in range(3, 14):
    assert r.exact(k) == s.fair(k)
print("All gap and gradient entries agree for k from 3 through 13", flush=True)
for name in ["radius", "run_states"]:
    result = subprocess.check_output(
        [sys.executable, "-I", "-S", "-B", str(root / (name + ".py"))], text=True
    )
    assert result == (root / (name + ".txt")).read_text(), name
    print(name, "transcript reproduced", flush=True)


def fingerprints(name):
    return {
        int(row.split()[1]): row.split()[-1]
        for row in (root / name).read_text().splitlines()
        if row.startswith("k ")
    }


a = fingerprints("radius.txt")
assert a == fingerprints("run_states.txt") and set(a) == {33, 34, 40, 64}
print("Full gradient fingerprints agree for k = 33, 34, 40, 64")
for k in a:
    assert r.gap(k) > 0
    d, g = r.exact(k)
    n = len(g)
    assert F(d, 1 << n) == r.gap(k)
    assert r.gradient_fingerprint(g, n) == a[k]
precision = F(1, 10**8)
d, g = r.exact(33)
i = 33 * 32
assert F("5.04431e-316") < F(d, -g[i + 2]) < F("5.04432e-316")
for L, target in [
    (sum(map(abs, g)), "8.13599719e-317"),
    (sum(map(abs, g)) - 2 * g[i], "1.20102816e-316"),
    (2 * g[i], "2.52215913e-316"),
]:
    assert abs(F(d, L) / F(target) - 1) < precision
for label in ("all", "others", "pair"):
    pairs = [
        line.split()
        for line in (root / "run_states.txt").read_text().splitlines()
        if line.startswith(label + " distance")
    ]
    assert len(pairs) == 2
    assert F(pairs[0][-1]) > F("3.5e-330") and F(pairs[1][-1]) < F("-3.5e-330")
print("Six outward-rounded signs and three rounded radii passed")
