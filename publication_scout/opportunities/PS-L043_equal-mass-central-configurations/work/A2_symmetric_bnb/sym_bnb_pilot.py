"""FEASIBILITY PILOT (not a proof): interval branch-and-bound exclusion for the
reflection-symmetric subclass of planar equal-mass CCs.

Reduced symmetric system (symmetry axis = x-axis), masses 1, lambda = 1:
  a bodies on the axis at (x_i, 0), p mirror pairs at (u_k, +-v_k), v_k > 0,
  n = a + 2p unknowns: x_1..x_a, (u_1,v_1)..(u_p,v_p);
  equations: x-component of F for each axis body, both components of F for the
  upper body of each pair (the others follow by symmetry).
Domain: Theorem 11 of Moczurad-Zgliczynski 2019 (M=1: max|q_i| <= n-1), rescaled
to unit masses by n^{1/3}; pair separation 2 v_k >= delta from Theorem 6
(r_ij > m_i m_j/(M R^2) in M=1 units), also rescaled.  Symmetry reduction:
x_1 <= ... <= x_a and u_1 <= ... <= u_p.
Interval arithmetic here is plain numpy float WITHOUT outward rounding, so this
script only measures the cost (number of boxes) of the exclusion search; a proof
would need directed rounding (e.g. arb or CAPD) and Krawczyk on the residual boxes.

usage: python3 sym_bnb_pilot.py a p wmin maxboxes [time_limit_s]
Output: number of boxes processed, number of residual boxes of width < wmin,
number of residual clusters, time.
"""
import sys, time
import numpy as np


def imul(al, ah, bl, bh):
    c = np.stack([al * bl, al * bh, ah * bl, ah * bh])
    return c.min(0), c.max(0)


def isqr(l, h):
    lo = np.where((l <= 0) & (h >= 0), 0.0, np.minimum(l * l, h * h))
    return lo, np.maximum(l * l, h * h)


TLIM = 1e9


def run(a, p, wmin, maxboxes):
    n = a + 2 * p
    s = n ** (1 / 3)
    R = (n - 1) * s                      # Theorem 11 (first branch), unit masses
    R_mz = n - 1
    delta = (1.0 / n ** 2) / (R_mz ** 2) * s   # Theorem 6 with m=1/n, M=1, rescaled
    dim = n
    lo = np.full(dim, -R); hi = np.full(dim, R)
    for k in range(p):
        lo[a + 2 * k + 1] = delta / 2
    boxes_lo = lo[None, :].copy(); boxes_hi = hi[None, :].copy()
    processed = 0
    residual = []
    t0 = time.time()
    while len(boxes_lo) and processed < maxboxes:
        L, H = boxes_lo, boxes_hi
        B = len(L)
        processed += B
        # body coordinate intervals: list of (xl,xh,yl,yh)
        bx_l, bx_h, by_l, by_h = [], [], [], []
        for i in range(a):
            bx_l.append(L[:, i]); bx_h.append(H[:, i]); by_l.append(np.zeros(B)); by_h.append(np.zeros(B))
        for k in range(p):
            u = a + 2 * k
            bx_l += [L[:, u], L[:, u]]; bx_h += [H[:, u], H[:, u]]
            by_l += [L[:, u + 1], -H[:, u + 1]]; by_h += [H[:, u + 1], -L[:, u + 1]]
        keep = np.ones(B, bool)
        # ordering constraints
        for i in range(a - 1):
            keep &= L[:, i] <= H[:, i + 1]
        for k in range(p - 1):
            keep &= L[:, a + 2 * k] <= H[:, a + 2 * k + 2]
        # equations to test: (body index, component)
        eqs = [(i, 0) for i in range(a)] + [(a + 2 * k, c) for k in range(p) for c in (0, 1)]
        for (i, comp) in eqs:
            sl = np.zeros(B); sh = np.zeros(B)
            for j in range(n):
                if j == i:
                    continue
                dxl, dxh = bx_l[i] - bx_h[j], bx_h[i] - bx_l[j]
                dyl, dyh = by_l[i] - by_h[j], by_h[i] - by_l[j]
                x2l, x2h = isqr(dxl, dxh); y2l, y2h = isqr(dyl, dyh)
                r2l = np.maximum(x2l + y2l, delta ** 2); r2h = x2h + y2h
                # distance lower bound violated -> exclude box
                keep &= r2h >= delta ** 2
                il, ih = r2h ** -1.5, r2l ** -1.5
                if comp == 0:
                    tl, th = imul(dxl, dxh, il, ih)
                else:
                    tl, th = imul(dyl, dyh, il, ih)
                sl += tl; sh += th
            if comp == 0:
                fl, fh = bx_l[i] - sh, bx_h[i] - sl
            else:
                fl, fh = by_l[i] - sh, by_h[i] - sl
            keep &= (fl <= 0) & (fh >= 0)
        L, H = L[keep], H[keep]
        w = H - L
        small = w.max(1) < wmin
        residual.append(L[small])
        L, H = L[~small], H[~small]
        # bisect along widest coordinate
        k = w[~small].argmax(1)
        mid = 0.5 * (L[np.arange(len(L)), k] + H[np.arange(len(L)), k])
        L1, H1 = L.copy(), H.copy(); H1[np.arange(len(L)), k] = mid
        L2, H2 = L.copy(), H.copy(); L2[np.arange(len(L)), k] = mid
        boxes_lo = np.concatenate([L1, L2]); boxes_hi = np.concatenate([H1, H2])
        if len(boxes_lo) > 4_000_000:
            break
        if time.time() - t0 > TLIM:
            break
    res = np.concatenate(residual) if residual else np.zeros((0, dim))
    # cluster residual boxes (single linkage on box lower corners, distance < 3 wmin)
    clusters = []
    for r in res:
        for c in clusters:
            if np.max(np.abs(c - r)) < 3 * wmin:
                break
        else:
            clusters.append(r)
            if len(clusters) > 2000:
                break
    done = len(boxes_lo) == 0
    print(f"a={a} p={p} n={n} dim={dim} R={R:.3f} delta={delta:.2e} wmin={wmin} "
          f"finished={done} boxes_processed={processed} residual_boxes={len(res)} "
          f"clusters={len(clusters)} pending={len(boxes_lo)} seconds={time.time()-t0:.1f}")


if __name__ == "__main__":
    a, p = int(sys.argv[1]), int(sys.argv[2])
    if len(sys.argv) > 5:
        TLIM = float(sys.argv[5])
    run(a, p, float(sys.argv[3]), int(float(sys.argv[4])))
