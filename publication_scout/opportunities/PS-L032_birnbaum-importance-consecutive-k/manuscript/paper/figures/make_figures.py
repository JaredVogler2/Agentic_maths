"""Figures for the PS-A01 manuscript (deterministic). Run from the paper/ directory: python3 figures/make_figures.py"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mpmath as mp
from fractions import Fraction as Fr

certs = json.load(open("supplementary/first_counterexamples.json"))
ks = [c["k"] for c in certs]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
ax[0].plot(ks, [c["n"] for c in certs], "o", ms=4, label="smallest failing n (exact search)")
ax[0].plot(ks, [2 * k * (k - 1) for k in ks], "-", lw=1, label="2k(k−1)")
ax[0].set_xlabel("k"); ax[0].set_ylabel("n"); ax[0].legend(); ax[0].set_title("Smallest counterexample to (2.34)")
ax[1].plot(ks, [c["log10_rel_gap_BI"] for c in certs], "s", ms=4)
ax[1].set_xlabel("k"); ax[1].set_ylabel("log10 [(I(j) − I(i)) / I(j)]"); ax[1].set_title("Relative size of the violation")
ax[1].axhline(-15.95, ls="--", lw=0.8, color="gray"); ax[1].text(20, -40, "double-precision resolution ≈ 1e−16", fontsize=8, color="gray")
fig.tight_layout(); fig.savefig("figures/fig1_smallest_counterexamples.png", dpi=160)

# Fig 2: normalised Binet error e(3t)/|w*|^t for k = 3 (the rotation behind Lemma 5)
mp.mp.dps = 260  # e(3t) ~ |w*|^t ~ 1e-80 at t = 100: needs far more than double precision
k = 3
N = [2 ** m for m in range(k)]
while len(N) < 3 * 100 + 1:
    N.append(sum(N[-k:]))
roots = mp.polyroots([1] + [-1] * k, maxsteps=400, extraprec=1000)
phi = max(roots, key=lambda z: abs(z)).real
dpsi = lambda y: k * y ** (k - 1) - sum(j * y ** (j - 1) for j in range(1, k))
C1 = phi ** k / dpsi(phi)
ystar = [r for r in roots if abs(r.imag) > 1e-30][0]
w = (2 - phi) / (2 - ystar)
ts = list(range(2, 101)); vals = []
for t in ts:
    e = mp.mpf(N[3 * t]) / (C1 * phi ** (3 * t)) - 1
    vals.append(float(e / abs(w) ** t))
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(ts, vals, color=["tab:red" if v > 0 else "tab:blue" for v in vals], width=0.8)
ax.axhline(0, color="k", lw=0.6)
ax.set_xlabel("t"); ax.set_ylabel("e(3t) / |w*|^t")
ax.set_title("k = 3: sign of the Binet relative error at multiples of k (red: (2.34) fails for large n with j = 3t+1)")
ax.title.set_fontsize(8)
fig.tight_layout(); fig.savefig("figures/fig2_binet_error_k3.png", dpi=160)
print("figures written; theta =", float(-mp.arg(2 - ystar)), " first positive t:", next(t for t, v in zip(ts, vals) if v > 0))
