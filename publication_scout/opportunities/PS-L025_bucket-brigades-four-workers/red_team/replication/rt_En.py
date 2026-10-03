"""Float probe of Lemma E_n (n=5,6): face return maps of rigid patterns are expanding for decreasing speeds.
Own construction: linear part of L_Z (y_i = y_{i+1} if i in Z else x_i + r_i s), composed n times,
restricted to the face direction space. Float only."""
import numpy as np, itertools, random, sys
def LZ_lin(Z, r, n):
    # u = (x2..xn) ; returns matrix of linear part
    M = np.zeros((n-1, n-1))
    yrow = {n: np.zeros(n-1)}
    for i in range(n-1, 0, -1):
        if i in Z: yrow[i] = yrow[i+1].copy()
        else:
            row = np.zeros(n-1)
            if i >= 2: row[i-2] += 1
            row[n-2] -= r[i-1]
            yrow[i] = row
    for i in range(1, n): M[i-1] = yrow[i]
    return M
def face_basis(Z, n):
    rows = []
    for k in Z:
        row = np.zeros(n-1)
        if k+1 <= n: row[k-1] += 1
        if k >= 2: row[k-2] -= 1
        rows.append(row)
    if not rows: return np.eye(n-1)
    C = np.array(rows); _, s, Vt = np.linalg.svd(C)
    rank = (s > 1e-12).sum(); return Vt[rank:].T
rng = random.Random(3); worst = np.inf; cnt = 0
for n in (5, 6):
    for _ in range(300):
        v = sorted(rng.uniform(1, float(sys.argv[1]) if len(sys.argv)>1 else 10) for _ in range(n)); v = v[::-1]
        r = [x / v[-1] for x in v]
        for k in range(0, n-1):
            for Z in itertools.combinations(range(1, n+1), k):
                A = np.eye(n-1); Zc = set(Z)
                for _ in range(n):
                    A = LZ_lin(Zc, r, n) @ A; Zc = {(z % n) + 1 for z in Zc}
                B = face_basis(Z, n)
                R = np.linalg.lstsq(B, A @ B, rcond=None)[0]
                assert np.allclose(B @ R, A @ B, atol=1e-6*max(1, abs(A).max()))
                m = min(abs(np.linalg.eigvals(R))) if R.size else np.inf
                worst = min(worst, m); cnt += 1
    print(f"n={n}: checked faces so far {cnt}, smallest |eigenvalue| of face return maps {worst:.4f}")
