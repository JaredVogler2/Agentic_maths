#!/usr/bin/env python3
"""Red-team re-evaluation of F03's committed raw search outputs (work/A1_template/runs3_*.jsonl), floating point,
with the red team's own template formulas (not the discovery code), plus an independent SDP at S7's phases/masses.
  deg_u = sum_v p_v W_uv ; torque_u = sum_v p_v W_uv sin(phi_u - phi_v) ;
  class Hessian K_uv = -p_u p_v W_uv cos(.), K_uu = -sum_{v!=u} K_uv ; gap = lambda_min of K on 1-perp (Euclidean);
  lam_u = sum_v p_v W_uv cos(phi_u - phi_v).
Question checked: does any committed configuration have mu >= 0.69155376 with gap > 0 and zero torque (a missed
positive)? Do the reported numbers match?"""
import json, glob, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W_DIR = os.path.join(HERE, "..", "..", "work", "A1_template")

def evaluate(p, W, phi):
    p = np.array(p, float); W = np.array(W, float); phi = np.array(phi, float)
    m = len(p)
    D = phi[:, None] - phi[None, :]
    deg = W @ p
    torque = (W * np.sin(D)) @ p
    K = -(p[:, None] * p[None, :]) * W * np.cos(D)
    np.fill_diagonal(K, 0.0); np.fill_diagonal(K, -K.sum(1))
    Q, _ = np.linalg.qr(np.column_stack([np.ones(m), np.eye(m)[:, :m - 1]]))
    Q = Q[:, 1:]
    gap = np.linalg.eigvalsh(Q.T @ K @ Q).min()
    lam = (W * np.cos(D)) @ p
    return dict(mu=float(deg.min()), torque=float(np.abs(torque).max()), gap=float(gap), lam_min=float(lam.min()),
                sym=float(np.abs(W - W.T).max()), box=bool(W.min() >= -1e-9 and W.max() <= 1 + 1e-9), psum=float(p.sum()))

rows = []; skipped = []
files = sorted(glob.glob(os.path.join(W_DIR, "runs3_*.jsonl")))
assert files, "no committed run files found"
for f in files:
    for line in open(f):
        R = json.loads(line)
        if R.get("W") is None:
            skipped.append((os.path.basename(f), R.get("restart"), R.get("margin"))); continue
        e = evaluate(R["p"], R["W"], R["phi"])
        rows.append(dict(file=os.path.basename(f), restart=R.get("restart"), mu0=R["mu0"], reported_margin=R["margin"],
                         reported=R["report"], mine=e,
                         dmu=e["mu"] - R["report"]["mu"], dgap=e["gap"] - R["report"]["class_gap"]))
print(f"re-evaluated {len(rows)} committed configurations from {len(files)} files; skipped (no W: failed restart) {skipped}")
S7MU = 0.6915537605671237
missed = [r for r in rows if r["mine"]["mu"] >= S7MU and r["mine"]["gap"] > 0 and r["mine"]["torque"] < 1e-9 and r["mine"]["lam_min"] > 0]
print("configurations with mu >= S7 value, gap > 0, torque < 1e-9, lam > 0 (floating):", len(missed))
for r in missed:
    print("   ", r["file"], r["restart"], r["mine"])
print("max |mu mismatch| =", max(abs(r["dmu"]) for r in rows), "  max |gap mismatch| =", max(abs(r["dgap"]) for r in rows))
print("max torque =", max(r["mine"]["torque"] for r in rows), " max asym =", max(r["mine"]["sym"] for r in rows),
      " all in box:", all(r["mine"]["box"] for r in rows))
best = max(rows, key=lambda r: r["mine"]["gap"] if r["mine"]["mu"] >= 0.6916 - 1e-9 else -1)
print("best gap among mu >= 0.6916:", best["file"], best["restart"], best["mine"])
cal = [r for r in rows if r["mu0"] == 0.69]
print("calibration (mu0=0.69) best own gap:", max(r["mine"]["gap"] for r in cal), "over", len(cal), "restarts")

# independent SDP at S7's phases and masses (from verification/spec_s7_top_template.json numbers)
try:
    import cvxpy as cp
    from fractions import Fraction as Fr
    S = json.load(open(os.path.join(HERE, "..", "..", "verification", "spec_s7_top_template.json")))
    p = np.array([float(Fr(x)) for x in S["p"]]); phi = np.array([float(x) for x in S["phi"]]); m = len(p)
    W0 = np.array([[float(Fr(x)) for x in r] for r in S["W"]])
    print("S7 own point:", evaluate(p, W0, phi))
    D = phi[:, None] - phi[None, :]; C = np.cos(D); Sn = np.sin(D)
    Q, _ = np.linalg.qr(np.column_stack([np.ones(m), np.eye(m)[:, :m - 1]])); Q = Q[:, 1:]
    out = {}
    for mu0 in (0.69, 0.6915, 0.69155, 0.6915537, 0.6916, 0.692):
        W = cp.Variable((m, m), symmetric=True); t = cp.Variable()
        cons = [W >= 0, W <= 1, cp.diag(W) == 1]
        cons += [W @ p >= mu0]
        cons += [cp.multiply(W, Sn) @ p == 0]
        cons += [cp.multiply(W, C) @ p >= 1e-3]
        Kmat = -cp.multiply(np.outer(p, p) * C, W)
        Kfull = Kmat - cp.diag(cp.sum(Kmat, axis=1))
        A = Q.T @ Kfull @ Q
        cons += [(A + A.T) / 2 >> t * np.eye(m - 1)]
        prob = cp.Problem(cp.Maximize(t), cons)
        try:
            prob.solve(solver=cp.CLARABEL)
            out[mu0] = (prob.status, None if t.value is None else float(t.value))
        except Exception as ex:
            out[mu0] = ("error", str(ex)[:80])
        print(f"  SDP at S7 phases/masses, mu0={mu0}: status={out[mu0][0]} max Euclidean gap t={out[mu0][1]}")
except ImportError:
    out = "cvxpy missing"
json.dump(dict(rows=rows, missed=missed, sdp_at_s7=str(out)), open(os.path.join(HERE, "rt_f03_recheck.json"), "w"), indent=1, default=str)
