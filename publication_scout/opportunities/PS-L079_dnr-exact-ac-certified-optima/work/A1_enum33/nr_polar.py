"""Implementation B (independent of bfs.py): full Newton-Raphson power flow in polar coordinates on the bus
admittance matrix (numpy), flat start, constant-power loads, slack bus 1 at 1.0 p.u. angle 0.
Loss = P injected at slack - total P load (from the network equations, not from branch currents)."""
import sys, json, time
import numpy as np
sys.path.insert(0, '../common'); sys.path.insert(0, 'common')
from mpcase import load

def ybus(n, br, closed):
    Y = np.zeros((n, n), dtype=complex)
    for k in closed:
        f, t, r, x, _ = br[k]; y = 1.0 / complex(float(r), float(x))
        Y[f, f] += y; Y[t, t] += y; Y[f, t] -= y; Y[t, f] -= y
    return Y

def nr(Y, P, Q, tol=1e-12, maxit=30):
    n = Y.shape[0]; G, B = Y.real, Y.imag
    th = np.zeros(n); vm = np.ones(n); pq = np.arange(1, n)
    for it in range(maxit + 1):
        V = vm * np.exp(1j * th); S = V * np.conj(Y @ V)
        mis = np.concatenate([S.real[pq] + P[pq], S.imag[pq] + Q[pq]])  # injection = -load
        if np.max(np.abs(mis)) < tol:
            return True, it, V
        # Jacobian (standard polar formulas via complex derivatives)
        Ibus = Y @ V; dV = np.diag(V); dI = np.diag(Ibus); dVn = np.diag(V / np.abs(V))
        dS_dth = 1j * dV @ np.conj(dI - Y @ dV)
        dS_dvm = dV @ np.conj(Y @ dVn) + np.conj(dI) @ dVn
        J = np.block([[dS_dth.real[np.ix_(pq, pq)], dS_dvm.real[np.ix_(pq, pq)]],
                      [dS_dth.imag[np.ix_(pq, pq)], dS_dvm.imag[np.ix_(pq, pq)]]])
        try:
            dx = np.linalg.solve(J, -mis)
        except np.linalg.LinAlgError:
            return False, it, V
        th[pq] += dx[:n - 1]; vm[pq] += dx[n - 1:]
        if not np.all(np.isfinite(vm)) or np.min(vm) <= 0:
            return False, it, V
    return False, maxit, V

if __name__ == '__main__':
    case, trees, out = sys.argv[1:4]
    d = load(case); n = d['n']; br = d['branches']; m = len(br); base = float(d['baseMVA']) * 1000
    P = np.array([float(x) for x in d['Pd']]); Q = np.array([float(x) for x in d['Qd']])
    T = json.load(open(trees)); t0 = time.time(); res = []
    for opens in T:
        s = set(o - 1 for o in opens)
        Y = ybus(n, br, [k for k in range(m) if k not in s])
        ok, it, V = nr(Y, P, Q)
        Sg = V[0] * np.conj(Y[0] @ V)
        loss = (Sg.real - P.sum()) * base
        res.append([opens, float(loss) if ok else None, float(np.min(np.abs(V))) if ok else None, it, ok])
    json.dump(res, open(out, 'w'))
    good = sorted([r for r in res if r[4]], key=lambda r: r[1])
    print('NR: configurations evaluated', len(res), 'converged', len(good), 'time %.1fs' % (time.time() - t0))
    for r in good[:10]:
        print(r[0], '%.6f kW' % r[1], 'Vmin %.6f' % r[2], 'it', r[3])
