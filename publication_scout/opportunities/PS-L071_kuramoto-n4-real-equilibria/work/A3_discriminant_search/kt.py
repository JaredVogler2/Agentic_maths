"""ctypes wrapper for ktrack.c (numerical screening only; certification uses verification/exact_count.py)."""
import ctypes, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_lib = ctypes.CDLL(os.path.join(HERE, 'ktrack.so'))
_dp = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
_ip = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
_lib.track_set.argtypes = [ctypes.c_int, _dp, _dp, _dp, _dp, _dp, _ip, ctypes.c_double]
_lib.residual.argtypes = [_dp, _dp]; _lib.residual.restype = ctypes.c_double


def c2r(a):
    a = np.ascontiguousarray(a, dtype=complex)
    return np.ascontiguousarray(a.view(np.float64).reshape(-1))


def load_start():
    d = json.load(open(os.path.join(HERE, '..', 'start_solutions.json')))
    p0 = np.array([complex(*v) for v in d['p0']])
    Z0 = np.array([[complex(*c) for c in row] for row in d['Z0']])
    return p0, Z0

P0, Z0 = load_start()


def track(Z, pa, pb, d, nsteps=20.0):
    m = Z.shape[0]
    out = np.zeros(m * 12); ok = np.zeros(m, dtype=np.int32)
    _lib.track_set(m, c2r(Z), c2r(pa), c2r(pb), c2r(d), out, ok, float(nsteps))
    return out.view(complex).reshape(m, 6), ok


def check(Z, p):
    pr = np.ascontiguousarray(np.real(p), dtype=np.float64)
    res = max(_lib.residual(c2r(z), pr) for z in Z)
    D = np.abs(Z[:, None, :] - Z[None, :, :]).max(axis=2) + np.eye(len(Z)) * 1e9
    return res < 1e-9 and D.min() > 1e-6 and np.all(np.isfinite(Z))


def solve_all(p1, rng, tries=3, scale_d=1.0):
    p1 = np.asarray(p1, dtype=complex)
    for _ in range(tries):
        d = (rng.normal(size=9) + 1j * rng.normal(size=9))
        d *= scale_d * np.linalg.norm(p1 - P0) / np.linalg.norm(d)
        Z, ok = track(Z0, P0, p1, d)
        if ok.all() and check(Z, p1):
            return Z
    return None


def retrack(Z, pa, pb, rng, eps=0.05):
    """track a full solution set from pa to nearby pb (small complex detour)."""
    pa = np.asarray(pa, complex); pb = np.asarray(pb, complex)
    d = (rng.normal(size=9) + 1j * rng.normal(size=9))
    d *= eps * np.linalg.norm(pb - pa) / np.linalg.norm(d)
    Zb, ok = track(Z, pa, pb, d, 8.0)
    if ok.all() and check(Zb, pb):
        return Zb
    return None


def imtheta(Z):
    """per-solution max |Im theta_i| (zero iff the solution is real)."""
    w = np.stack([Z[:, 0] + 1j * Z[:, 1], Z[:, 2] + 1j * Z[:, 3], Z[:, 4] + 1j * Z[:, 5]], axis=1)
    im = np.abs(np.log(np.abs(w))).max(axis=1)
    isreal = np.abs(Z.imag).max(axis=1) < 1e-7
    return np.where(isreal, 0.0, np.maximum(im, 1e-9)), isreal


def score(Z):
    im, isreal = imtheta(Z)
    nr = int(isreal.sum())
    nonreal = np.sort(im[~isreal])
    return nr, nonreal
