# Statistical comparison of S1 Table 1 with sampling distributions from rt.rs (red team).  Floating point is used
# only for statistics (no exactness claim).  Convention A: table n = number of coefficients incl. a_0 (Ntot = n).
# Convention B: table n = number of jobs after J_0 (Ntot = n + 1).
import sys, math
import numpy as np
T1 = {6:(37.50,36.67),7:(20.00,18.75),8:(31.25,30.21),9:(17.19,16.56),10:(26.25,26.56),11:(14.77,15.34),
      12:(18.44,12.51),13:(13.75,13.95),14:(20.96,18.30),15:(13.64,13.10),16:(18.84,13.63)}
def load(fn):
    H = {}
    for line in open(fn):
        f = line.split(); N = int(f[1].split('=')[1]); VI = int(f[5].split('=')[1])
        h = {int(k): int(v) for k, v in (x.split(':') for x in f[7:])}
        H[N] = (VI, h)
    return H
def tailprob(VI, h, k, target):
    # P(mean of k iid draws <= target) and >= target, empirical pmf, by FFT convolution
    tot = sum(h.values()); size = VI + 1
    p = np.zeros(size); 
    for v, c in h.items(): p[v] = c / tot
    L = k * VI + 1; nfft = 1 << (L - 1).bit_length()
    q = np.fft.irfft(np.fft.rfft(p, nfft) ** k, nfft)[:L]; q = np.clip(q, 0, None)
    thr = target / 100 * k * VI
    lo = q[: int(math.floor(thr + 1e-9)) + 1].sum(); hi = q[int(math.ceil(thr - 1e-9)):].sum()
    return lo, hi
for fn in sys.argv[1:]:
    H = load(fn)
    print('==', fn)
    for conv in 'AB':
        print(' convention', conv)
        for n, (r5, r15) in T1.items():
            Nt = n if conv == 'A' else n + 1
            if Nt not in H: continue
            VI, h = H[Nt]; tot = sum(h.values())
            vals = np.array([v for v, c in h.items() for _ in range(c)], dtype=float) * 100 / VI
            mu, sd = vals.mean(), vals.std()
            lo5, hi5 = tailprob(VI, h, 5, r5); lo15, hi15 = tailprob(VI, h, 15, r15)
            z5 = (r5 - mu) / (sd / math.sqrt(5)); z15 = (r15 - mu) / (sd / math.sqrt(15))
            print(f'  n={n:2d} Ntot={Nt:2d} inst={tot} mean={mu:6.2f} sd={sd:5.2f} min={vals.min():6.2f} | r(5)={r5:6.2f} z={z5:6.2f} P(<=)={lo5:.2e} P(>=)={hi5:.2e} | r(15)={r15:6.2f} z={z15:6.2f} P(<=)={lo15:.2e} P(>=)={hi15:.2e}')
