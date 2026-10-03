#!/usr/bin/env python3
"""Red-team A2 float screener (NOT a certificate), independent of work/A2_p0_exact/sample.py:
different conic parametrisation (lines through the triangle point (0:0:1)), batched companion eigenvalues.
Goal: find b with N_c - N_h > 4 (any class) or > 2 (0/4 negative triangles), or N_c = 6.
Modes: random sampling with several distributions, and hill-climbs maximising (N_c - N_h, N_c)."""
import numpy as np, sys, json, collections
E = (12,13,14,23,24,34)
def pmul(x, y):  # batched poly mult, coeff arrays low->high, shape (N,k)
    N = x.shape[0]; out = np.zeros((N, x.shape[1]+y.shape[1]-1))
    for i in range(x.shape[1]): out[:, i:i+y.shape[1]] += x[:, i:i+1]*y
    return out
def counts(Bm, tol=1e-6):
    """Bm: (N,6) couplings in order E. Returns N_c, N_h, ambiguous flag arrays."""
    b12,b13,b14,b23,b24,b34 = Bm.T
    A, B, C = 1/(b12*b34), 1/(b13*b24), 1/(b14*b23)
    N = len(A); z = np.zeros(N)
    a = np.stack([A-C, B-C, z], 1); bb = np.stack([z, A-C, B-C], 1); c = np.stack([z, -(A-B), z], 1)
    f = {12: a, 13: bb, 23: c, 14: -(a+bb), 24: a-c, 34: bb+c}
    p = {e: f[e]/Bm[:, [E.index(e)]] for e in f}
    U = pmul(pmul(p[12],p[13]),p[23]) - pmul(pmul(p[12],p[14]),p[24]) + pmul(pmul(p[13],p[14]),p[34]) - pmul(pmul(p[23],p[24]),p[34])
    U = U[:, :7]
    lead = U[:, 6]
    ok = np.abs(lead) > 1e-12*np.abs(U).max(1)
    Un = U/np.where(ok, lead, 1)[:, None]
    comp = np.zeros((N,6,6)); comp[:, 1:, :-1] = np.eye(5); comp[:, :, -1] = -Un[:, :6]
    r = np.linalg.eigvals(comp)
    sc = 1+np.abs(r)
    isreal = np.abs(r.imag) < tol*sc
    amb = (np.abs(r.imag) < 1e-3*sc) & ~isreal  # near-real complex pairs
    x = r.real
    def ev(P): return P[:, [0]] + P[:, [1]]*x + P[:, [2]]*x*x
    u, v, w = ev(p[12]), ev(p[13]), ev(p[23])
    H = 2*u*u*v*v+2*u*u*w*w+2*v*v*w*w-u**4-v**4-w**4
    Hs = H/((u*u+v*v+w*w)**2+1e-300)
    amb2 = isreal & (np.abs(Hs) < 1e-4)
    Nc = (isreal & (H > 0)).sum(1); Nh = (isreal & (H < 0)).sum(1)
    ambig = (~ok) | amb.any(1) | amb2.any(1) | (isreal.sum(1) % 2 == 1)
    return Nc, Nh, ambig
def ntri(Bm):
    b12,b13,b14,b23,b24,b34 = Bm.T
    return (np.stack([b12*b13*b23, b12*b14*b24, b13*b14*b34, b23*b24*b34],1) < 0).sum(1)
def sampler(rng, kind, n):
    if kind == 'gauss': return rng.standard_normal((n,6))
    if kind == 'logu': return np.exp(rng.uniform(-4,4,(n,6)))*rng.choice([-1,1],(n,6))
    if kind == 'cauchy': return rng.standard_cauchy((n,6))
    if kind == 'pos_logu': return np.exp(rng.uniform(-4,4,(n,6)))
    if kind == 'near_deg':  # A,B,C nearly equal: products of matchings close
        b = np.exp(rng.uniform(-2,2,(n,6)))*rng.choice([-1,1],(n,6)); t = b[:,0]*b[:,5]
        b[:,4] = t/b[:,1]*(1+rng.normal(0,0.05,n)); b[:,3] = t/b[:,2]*(1+rng.normal(0,0.05,n))*rng.choice([-1,1],n)
        return b
if __name__ == '__main__':
    mode = sys.argv[1]; seed = int(sys.argv[2]); rng = np.random.default_rng(seed)
    if mode == 'sample':
        n = int(sys.argv[3]); tot = 0; best = collections.Counter(); amb_tot = 0; hits = []
        for kind in ('gauss','logu','cauchy','pos_logu','near_deg'):
            for _ in range(n//100000):
                Bm = sampler(rng, kind, 100000); Nc, Nh, am = counts(Bm); t = ntri(Bm)
                tot += len(Bm); amb_tot += am.sum()
                for cls in (0,2,4):
                    s = (t == cls) & ~am
                    if s.any():
                        d = (Nc-Nh)[s]; best[(kind, cls, 'max_diff')] = max(best[(kind,cls,'max_diff')], int(d.max()))
                        best[(kind, cls, 'max_Nc')] = max(best[(kind,cls,'max_Nc')], int(Nc[s].max()))
                bad = (~am) & (((Nc-Nh) > 4) | (((t != 2)) & ((Nc-Nh) > 2)) | (Nc >= 6))
                for i in np.where(bad)[0][:20]: hits.append(dict(kind=kind, b=Bm[i].tolist(), Nc=int(Nc[i]), Nh=int(Nh[i]), ntri=int(t[i])))
        for k in sorted(best): print(k, best[k])
        print('candidate violations (float, unverified):', len(hits)); [print(json.dumps(h)) for h in hits[:40]]
        print('objects checked:', tot, 'ambiguous (excluded):', int(amb_tot))
    elif mode == 'climb':
        restarts, iters, cls_target = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        pop = 64; evals = 0; ends = collections.Counter()
        for r in range(restarts):
            kind = ['gauss','logu','cauchy','near_deg'][r % 4]
            if cls_target == 'pos': kind = 'pos_logu'
            b = sampler(rng, kind, 1)[0]
            def score(Bm):
                Nc, Nh, am = counts(Bm); t = ntri(Bm)
                s = (Nc - Nh)*10 + Nc
                s = np.where(am, -999, s)
                if cls_target == 'pos': s = np.where(np.all(Bm > 0, 1), s, -999)
                return s, Nc, Nh, t
            sb = score(b[None])[0][0]; step = 0.5
            for it in range(iters):
                cand = b[None]*np.exp(step*rng.standard_normal((pop,6)))
                if cls_target != 'pos':
                    flip = rng.random((pop,6)) < 0.02; cand = np.where(flip, -cand, cand)
                s, Nc, Nh, t = score(cand); evals += pop
                i = int(np.argmax(s))
                if s[i] >= sb: b, sb = cand[i], s[i]
                if it % 100 == 99: step = max(step*0.7, 0.01)
            s, Nc, Nh, t = score(b[None])
            ends[(int(t[0]), int(Nc[0]), int(Nc[0]-Nh[0]))] += 1
            print(json.dumps(dict(restart=r, ntri=int(t[0]), Nc=int(Nc[0]), diff=int(Nc[0]-Nh[0]), b=(b/np.abs(b).max()).tolist())), flush=True)
        print('endpoint tally (ntri, Nc, diff):', dict(ends)); print('objects checked:', evals)
