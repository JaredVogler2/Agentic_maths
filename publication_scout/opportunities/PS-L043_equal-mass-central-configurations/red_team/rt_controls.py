"""Negative/positive controls for rt_krawczyk_mpiv.py and an independent float reflection-symmetry count."""
import json, sys, itertools
import numpy as np
from rt_krawczyk_mpiv import normalise, certify, P_enclosure

rad = 1e-10
data = json.load(open("../work/A1_multistart_krawczyk/out/n8_s1.json"))
rng = np.random.default_rng(20261004)
checked = 0; failures = 0

def run(label, q, k, keep, expect):
    global checked, failures
    ok, worst, msg = certify(q, k, keep, rad)
    checked += 1
    good = (ok == expect)
    failures += (not good)
    print(f"  [{'PASS' if good else 'FAIL'}] {label}: certified={ok} ({msg}), expected {expect}")

print("Negative controls (mutated n=8 inputs must be rejected):")
for idx in (0, 5, 12, 13):
    q, k, keep = normalise(data["classes"][idx]["q"])
    for eps in (1e-3, 1e-6, 1e-8):
        qm = q.copy(); b = (k + 1) % 8; qm[b, 0] += eps
        run(f"class {idx} body {b} x shifted by {eps:g}", qm, k, keep, False)
    run(f"class {idx} scaled by 1.0001", q * 1.0001, k, keep, False)
    qm = q.copy(); qm[[0, 1]] = qm[[1, 0]]; qm[1, 0] += 0.05  # swap + move (still nonsingular)
    run(f"class {idx} two bodies swapped then one moved by 0.05", qm, k if k not in (0, 1) else k, keep, False)
for t in range(5):
    qr = rng.normal(size=(8, 2)); qr -= qr.mean(0)
    kk = int(np.argmax(np.linalg.norm(qr, axis=1)))
    th = np.arctan2(qr[kk, 1], qr[kk, 0]); R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    qr = qr @ R.T; qr[kk, 1] = 0
    keep = [c for c in range(16) if c != 2 * kk + 1]
    run(f"random 8-point configuration {t}", qr, kk, keep, False)

print("Positive controls (known CCs, built from formulas, must be accepted):")
for name, pts in (("regular 8-gon", [(np.cos(2*np.pi*j/8), np.sin(2*np.pi*j/8)) for j in range(8)]),
                  ("regular 7-gon + centre", [(np.cos(2*np.pi*j/7), np.sin(2*np.pi*j/7)) for j in range(7)] + [(0, 0)])):
    q, k, keep = normalise(pts)
    run(name, q, k, keep, True)
    P = P_enclosure(q, k, rad)
    print(f"     P in [{float(P.a):.8f}, {float(P.b):.8f}]")

print("Duplicate detection (rotated+reflected+permuted copy must give overlapping P enclosure):")
q, k, keep = normalise(data["classes"][13]["q"])
P1 = P_enclosure(q, k, rad)
th = 1.234; R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) @ np.diag([1, -1])
q2 = (q @ R.T)[rng.permutation(8)] * 2.7
q2, k2, keep2 = normalise(q2)
ok, _, _ = certify(q2, k2, keep2, rad); P2 = P_enclosure(q2, k2, rad)
over = not (P1.b < P2.a or P2.b < P1.a); checked += 1; failures += (not (ok and over))
print(f"  [{'PASS' if ok and over else 'FAIL'}] copy certified={ok}, P enclosures overlap={over}")

print("Independent reflection-symmetry count (float, tol 1e-7), n=8:")
def n_axes(q):
    q = np.array(q, float); q -= q.mean(0); n = len(q)
    cands = []
    for i in range(n):
        if np.linalg.norm(q[i]) > 1e-9: cands.append(np.arctan2(q[i, 1], q[i, 0]))
    for i, j in itertools.combinations(range(n), 2):
        m = q[i] + q[j]
        if np.linalg.norm(m) > 1e-9: cands.append(np.arctan2(m[1], m[0]))
        d = q[i] - q[j]; cands.append(np.arctan2(d[1], d[0]) + np.pi / 2)
    axes = []
    scale = np.max(np.linalg.norm(q, axis=1))
    for a in cands:
        u = np.array([np.cos(a), np.sin(a)])
        r = 2 * np.outer(q @ u, u) - q
        D = np.linalg.norm(r[:, None, :] - q[None, :, :], axis=2).min(axis=1)
        if D.max() < 1e-7 * scale:
            a0 = a % np.pi
            if all(min(abs(a0 - b), np.pi - abs(a0 - b)) > 1e-6 for b in axes): axes.append(a0)
    return len(axes)
ax = [n_axes(c["q"]) for c in data["classes"]]
print("  axes per class:", ax)
print(f"  symmetric classes: {sum(1 for a in ax if a > 0)}, asymmetric: {sum(1 for a in ax if a == 0)}; reported axes agree: {ax == [c['axes'] for c in data['classes']]}")
print(f"checked objects: {checked} certification controls, {failures} control failures; {len(ax)} classes symmetry-checked")
