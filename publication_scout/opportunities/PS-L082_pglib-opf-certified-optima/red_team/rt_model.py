"""Red-team independent AC-OPF model (does not import research code).
Own MATPOWER parser; polar AC equations; MATPOWER/PowerModels pi-model with complex tap."""
import re, math, cmath
import numpy as np

def parse(path):
    txt = open(path).read()
    txt = re.sub(r'%[^\n]*', '', txt)
    def block(name):
        m = re.search(r'mpc\.' + name + r'\s*=\s*\[(.*?)\]', txt, re.S)
        rows = [r.split() for r in m.group(1).replace(';', '\n').split('\n') if r.strip()]
        return [[s for s in r] for r in rows]   # keep decimal strings
    base = re.search(r'mpc\.baseMVA\s*=\s*([0-9.]+)', txt).group(1)
    return dict(base=base, bus=block('bus'), gen=block('gen'), gencost=block('gencost'), branch=block('branch'))

def build(d):
    B = float(d['base'])
    bus = d['bus']; n = len(bus)
    ids = [int(float(r[0])) for r in bus]; idx = {b: i for i, b in enumerate(ids)}
    Pd = np.array([float(r[2]) / B for r in bus]); Qd = np.array([float(r[3]) / B for r in bus])
    Gs = np.array([float(r[4]) / B for r in bus]); Bs = np.array([float(r[5]) / B for r in bus])
    Vmax = np.array([float(r[11]) for r in bus]); Vmin = np.array([float(r[12]) for r in bus])
    ref = [i for i, r in enumerate(bus) if int(float(r[1])) == 3][0]
    gens = []
    for r, c in zip(d['gen'], d['gencost']):
        if int(float(r[7])) <= 0: continue
        assert int(float(c[0])) == 2
        nc = int(float(c[3])); coef = [float(x) for x in c[4:4 + nc]]
        coef = [0.0] * (3 - nc) + coef  # c2,c1,c0
        gens.append(dict(bus=idx[int(float(r[0]))], Pmax=float(r[8]) / B, Pmin=float(r[9]) / B,
                         Qmax=float(r[3]) / B, Qmin=float(r[4]) / B,
                         c2=coef[0] * B * B, c1=coef[1] * B, c0=coef[2]))
    brs = []
    for r in d['branch']:
        if int(float(r[10])) <= 0: continue
        R, X, b = float(r[2]), float(r[3]), float(r[4])
        tap = float(r[8]) or 1.0; sh = math.radians(float(r[9]))
        t = tap * cmath.exp(1j * sh); ys = 1 / complex(R, X)
        Ytt = ys + 1j * b / 2; Yff = Ytt / (tap * tap); Yft = -ys / t.conjugate(); Ytf = -ys / t
        brs.append(dict(f=idx[int(float(r[0]))], t=idx[int(float(r[1]))], Yff=Yff, Yft=Yft, Ytf=Ytf, Ytt=Ytt,
                        rate=float(r[5]) / B, amin=math.radians(float(r[11])), amax=math.radians(float(r[12])),
                        raw=r))
    Y = np.zeros((n, n), complex)
    for br in brs:
        f, t = br['f'], br['t']
        Y[f, f] += br['Yff']; Y[f, t] += br['Yft']; Y[t, f] += br['Ytf']; Y[t, t] += br['Ytt']
    for i in range(n): Y[i, i] += Gs[i] + 1j * Bs[i]
    return dict(n=n, Pd=Pd, Qd=Qd, Gs=Gs, Bs=Bs, Vmax=Vmax, Vmin=Vmin, ref=ref, gens=gens, brs=brs, Y=Y, B=B)
