#!/usr/bin/env python3
"""P06 R1: Cheballah-Biane (arXiv:1105.4986, SLC 66 B66d, sec. 3.3-3.4) (n,2) map
Gog -> GOGAm, with the paper's explicit inverse (sec. 3.4.1), in diagonal coordinates.

    u_t = Z[0][t] = X_{n-t,n-t}   (t = 0..n-1),    v_t = Z[1][t] = X_{n-t+1,n-t}  (t = 1..n-1)

Step t adds the NW-SE diagonal j = n-t with new entries (a_t, b_t); fixed value f = n-t.
Rules (i), (ii), (iiia), (iiib), (iva), (ivb) exactly as printed; the inverse uses CB12's
Lemma 7 criterion  l = 1 + max{j : v'_{t-j} = f},  v'_{t-l} + l < u'_t  <=> (ivb).

The composite Gog(n,2) -> Magog(n,2) is  c = S(CB12(rho(d))).

CLI:  python3 cb12.py NMAX [--cert DIR]   (verifies n = 3..NMAX; optionally writes certificates)
Label: EXPERIMENTAL_SIGNAL / VERIFIED_FINITE_RESULT only for the n actually checked; this is a
reproduction of a published bijection, not a new result.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402


def _gt_ok(u, v, f, t):
    for i in range(1, t + 1):
        if u[i] > u[i - 1]:
            return False
        if i >= 2 and v[i] > v[i - 1]:
            return False
        if v[i] > u[i] or v[i] < f:
            return False
    return True


def cb12_forward_Z(Zg, n, log=None):
    """Zg = [U, V] of a right (n,2) Gog trapezoid -> [U', V'] of a right GOGAm trapezoid."""
    A, B = Zg[0], Zg[1]
    u = [A[0]]
    v = [None]
    for t in range(1, n):
        f = n - t
        a, b = A[t], B[t]
        if a == f and b == f:
            u = [x - 1 for x in u] + [a]
            v = [None] + [x - 1 for x in v[1:]] + [b]
            r = "i"
        elif b == f < a:
            u = u + [a]
            v = [None] + [x - 1 for x in v[1:]] + [b]
            r = "ii"
        elif f < b == a:
            u2 = [x - 1 for x in u] + [a]
            v2 = v + [b]
            if _gt_ok(u2, v2, f, t):
                u, v = u2, v2
                r = "iiia"
            else:
                u = u2
                v = [None] + [x - 1 for x in v[1:]] + [f]
                r = "iiib"
        elif f < b < a:
            if t == 1 or b <= v[t - 1]:
                u = u + [a]
                v = v + [b]
                r = "iva"
            else:
                u = u + [a]
                l = max(i for i in range(1, t) if v[t - i] <= b - i)
                v2 = v + [b]
                for s in range(t - l + 1, t + 1):
                    v2[s] = f
                v2[t - l] = b - l
                v = v2
                r = "ivb"
        else:
            raise ValueError(f"not a Gog diagonal at step {t}: a={a} b={b} f={f}")
        if log is not None:
            log.append(r)
    return [u, v]


def cb12_inverse_Z(Zy, n, log=None):
    """Inverse (CB12 sec. 3.4.1).  Zy = [U', V'] of a right (n,2) GOGAm trapezoid."""
    u = list(Zy[0])
    v = list(Zy[1])
    A = [None] * n
    B = [None] * n
    for t in range(n - 1, 0, -1):
        f = n - t
        up, vp = u[t], v[t]
        a, b = up, vp
        if vp == f and up == f:
            for i in range(0, t):
                u[i] += 1
            for i in range(1, t):
                v[i] += 1
            r = "i"
        elif vp == f and up > f:
            if all(v[i] < u[i] for i in range(1, t)):
                for i in range(1, t):
                    v[i] += 1
                r = "ii"
            else:
                j = 0
                while t - (j + 1) >= 1 and v[t - (j + 1)] == f:
                    j += 1
                l = 1 + j
                vl = v[t - l] if t - l >= 1 else None
                if vl is None or vl + l >= up:
                    for i in range(0, t):
                        u[i] += 1
                    for i in range(1, t):
                        v[i] += 1
                    b = up
                    r = "iiib"
                else:
                    b = vl + l
                    for i in range(t - l, t):
                        v[i] = f + 1
                    r = "ivb"
        elif f < vp == up:
            for i in range(0, t):
                u[i] += 1
            r = "iiia"
        elif f < vp < up:
            r = "iva"
        else:
            raise ValueError(f"not a GOGAm diagonal at step {t}: u'={up} v'={vp} f={f}")
        A[t], B[t] = a, b
        if log is not None:
            log.append(r)
        u = u[:t]
        v = v[:t]
    A[0] = u[0]
    return [A, B]


# ---- composite maps in canonical coordinates -----------------------------------------------

def gog_to_magog(n, k, d):
    assert k == 2
    X = core.gog_to_gt(d, n, 2)
    Zy = cb12_forward_Z(core.gt_to_Z(X, 2), n)
    Y = core.gogam_Z_to_gt(Zy, n, 2)
    return core.gt_to_magog(core.schutz(Y), n, 2)


def magog_to_gog(n, k, c):
    assert k == 2
    Y = core.schutz(core.magog_to_gt(c, n, 2))
    Zg = cb12_inverse_Z(core.gt_to_Z(Y, 2), n)
    X = core.gog_Z_to_gt(Zg, n, 2)
    return core.gt_to_gog(X, n, 2)


def verify(n, cert_dir=None):
    from collections import Counter
    k = 2
    gogam = core.gogam_set(n, k)
    seen = set()
    rc = Counter()
    x11 = 0
    pairs = [] if cert_dir else None
    for d, X in core.iter_gog_gt(n, k):
        log = []
        Zy = cb12_forward_Z(core.gt_to_Z(X, k), n, log)
        key = core.Z_key(Zy, n, k)
        assert key in gogam, ("image not in GOGAm", n, d)
        assert key not in seen, ("not injective", n, d)
        seen.add(key)
        for r in set(log):
            rc[r] += 1
        Zg = cb12_inverse_Z(Zy, n)
        assert core.gog_Z_to_gt(Zg, n, k) == X, ("inverse failed", n, d)
        Y = core.gogam_Z_to_gt(Zy, n, k)
        x11 += (Y[0][0] == X[0][0])
        if pairs is not None:
            pairs.append((d, core.gt_to_magog(core.schutz(Y), n, k)))
    assert seen == gogam
    out = {"n": n, "k": k, "count": len(seen), "X11_preserved": x11, "rule_usage": dict(sorted(rc.items()))}
    if cert_dir:
        path = os.path.join(cert_dir, f"cb12_n{n}_k2.jsonl")
        info = core.gm.write_certificate(path, n, k, pairs, "CB12 (Cheballah-Biane 2012) Gog->GOGAm then S",
                                         {"source": "src/p06/synth/r1/cb12.py"})
        out["cert"] = path
        out["cert_sha256"] = info["sha256"]
    return out


if __name__ == "__main__":
    import json
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    cert_dir = None
    if "--cert" in sys.argv:
        cert_dir = sys.argv[sys.argv.index("--cert") + 1]
        os.makedirs(cert_dir, exist_ok=True)
    for n in range(3, NMAX + 1):
        print(json.dumps(verify(n, cert_dir)), flush=True)
