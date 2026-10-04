"""Chen & Hall, arXiv:2609.28751v1, Section 3.1 construction, transcribed literally.

Every quantity is a Python int (exact). Equation numbers refer to the v1 PDF
(sha256 f3731e74...283f).

build_instance(n, Delta) takes a coefficient array Delta[(a,b)] (a<b, 1-based,
positive integers) over ALL pairs of the complete graph K_n (Proposition 2 form).
graph_delta(n, F) gives the graph-specific choice (2): Delta = 1 + Gamma*[e in F].
"""
from itertools import combinations


def graph_delta(n, F):
    Gamma = n * n // 4 + 1                        # (2)
    Fs = {tuple(sorted(e)) for e in F}
    return {(a, b): 1 + Gamma * (1 if (a, b) in Fs else 0)
            for a, b in combinations(range(1, n + 1), 2)}, Gamma


def build_instance(n, Delta):
    m = n - 1
    M = n * m
    E_list = list(combinations(range(1, n + 1), 2))   # lexicographic order, t_e = 1..E
    E = len(E_list)
    assert E == M // 2
    t = {e: i + 1 for i, e in enumerate(E_list)}
    # (3)
    ell, h = {}, {}
    run = 0
    for e in E_list:
        ell[e] = t[e] + run
        h[e] = ell[e] + Delta[e]
        run += Delta[e]
    V = E + sum(Delta[e] for e in E_list)             # (4)
    assert max(h.values()) == V

    def k_rank(v, e):
        a, b = e
        return b - 1 if v == a else a

    def g_rank(v, e):
        return (v - 1) * m + k_rank(v, e)

    P0, L0 = 2 * M, 2
    q = {e: M - 2 * t[e] for e in E_list}
    # (5): f_v = sum_{e in E_v} Delta_e [P0 (q_e + 3/2) + L0 (g_{v,e} - 1)]
    # P0*(q+3/2) = P0*q + 3*P0/2 = P0*q + 3M  (integer)
    f = {}
    for v in range(1, n + 1):
        s = 0
        for e in E_list:
            if v in e:
                s += Delta[e] * (P0 * q[e] + 3 * P0 // 2 + L0 * (g_rank(v, e) - 1))
        f[v] = s
    fmin = min(f.values())
    U = 1 + V * (2 * M + 1) * P0 + sum(f.values())   # (6)
    G = 0                                             # (7)
    for e in E_list:
        a, b = e
        G += (U + h[e]) * (P0 * (2 * q[e] + 3) + L0 * (g_rank(a, e) + g_rank(b, e) - 2))
    Q = G // (2 * P0 * fmin) + 1                      # (8)
    P = Q * P0
    L = Q * L0
    Fw = {v: Q * f[v] for v in f}                     # (9)
    K = Q * G
    bnd = {s: (s - 1) * ((m + 2) * P + 1) for s in range(1, n + 2)}   # (10)
    H = bnd[n + 1]
    jobs = []   # dicts: name, r, d, w
    inc = {}    # g -> (v, e)
    for v in range(1, n + 1):
        for e in E_list:
            if v not in e:
                continue
            k = k_rank(v, e)
            g = g_rank(v, e)
            inc[g] = (v, e)
            dg = H - (g - 1) * L
            jobs.append(dict(name=f"A{g}", r=bnd[v] + (k - 1) * P, d=dg, w=U + ell[e], kind="A", g=g, v=v))
            jobs.append(dict(name=f"B{g}", r=bnd[v] + (k - 1) * P + 1, d=dg, w=U + h[e], kind="B", g=g, v=v))
    for v in range(1, n + 1):
        jobs.append(dict(name=f"Z{v}", r=bnd[v] + m * P, d=bnd[v] + (m + 1) * P, w=Fw[v], kind="Z", v=v))
        jobs.append(dict(name=f"R{v}", r=bnd[v] + (m + 1) * P + 1, d=bnd[v + 1], w=K + 1, kind="R", v=v))
    assert len(jobs) == 2 * n * n
    assert sorted(inc) == list(range(1, M + 1))
    par = dict(n=n, m=m, M=M, E=E, V=V, P0=P0, L0=L0, U=U, G=G, Q=Q, P=P, L=L, K=K, H=H,
               fmin=fmin, f=f, F=Fw, ell=ell, h=h, q=q, t=t, bnd=bnd, inc=inc, Delta=Delta)
    return jobs, par


def claimed_opt(n, Delta, par):
    """Proposition 2 / (29): OPT = K - (P/2) max_x sum Delta_ab |x_a - x_b|."""
    best = 0
    for mask in range(1 << n):
        x = [(mask >> (i - 1)) & 1 for i in range(1, n + 1)]
        s = sum(D for (a, b), D in Delta.items() if x[a - 1] != x[b - 1])
        best = max(best, s)
    assert par["P"] % 2 == 0
    return par["K"] - par["P"] // 2 * best, best


def canonical_schedule(n, x, jobs, par):
    """Canonical schedule for mode vector x (x_i=1: A-mode), as in Sec. 5 / Lemma 5.
    Returns dict name->start."""
    m, P, H, bnd = par["m"], par["P"], par["H"], par["bnd"]
    byname = {j["name"]: j for j in jobs}
    start = {}
    tail = []
    for v in range(1, n + 1):
        off = 0 if x[v - 1] == 1 else 1
        for k in range(1, m + 1):
            g = (v - 1) * m + k
            early, late = (f"A{g}", f"B{g}") if x[v - 1] == 1 else (f"B{g}", f"A{g}")
            start[early] = bnd[v] + (k - 1) * P + off
            tail.append(late)
        start[f"Z{v}"] = bnd[v] + m * P + off
        start[f"R{v}"] = bnd[v] + (m + 1) * P + 1
    tail.sort(key=lambda nm: -byname[nm]["w"])
    for i, nm in enumerate(tail):
        start[nm] = H + i * P
    return start


def cost(jobs, P, start):
    """Definition-level objective with feasibility check (raises on infeasible)."""
    iv = sorted((start[j["name"]], j) for j in jobs)
    for (s, j) in iv:
        if s < j["r"]:
            raise ValueError("release violated " + j["name"])
    for (s1, j1), (s2, j2) in zip(iv, iv[1:]):
        if s2 < s1 + P:
            raise ValueError("overlap %s %s" % (j1["name"], j2["name"]))
    return sum(j["w"] * max(0, start[j["name"]] + P - j["d"]) for j in jobs)
