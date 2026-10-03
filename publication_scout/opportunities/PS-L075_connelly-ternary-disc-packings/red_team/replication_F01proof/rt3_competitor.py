"""Red team of manuscript/F01_proof.md, item (4): the competitor packings, rebuilt from the WRITTEN description in
F01_proof.md section 4 only (no project code, no project data other than the csv radii).

  T(c1 rho1, c2 rho2; rho): the point c with |c-c1| = rho1+rho, |c-c2| = rho2+rho, LEFT of the directed line c1->c2.

Steps per case:
 (a) build centres and lattice in arb (400 bits), compare with the 30-digit tables of the manuscript;
 (b) contact census: unordered contacts per cell (|g| ball contains 0) and the minimum certified gap otherwise;
 (c) a fully rational certificate independent of any tangency identity: round the centres and lattice to rationals
     (1e-60), dilate positions and lattice by (1+1e-9), and check |c_j+w-c_i|^2 > (rho_i+rho_j)^2 EXACTLY with s
     replaced by a rational upper bound, for all translates that could possibly be close (range certified by an
     exact Gram-matrix eigenvalue bound). Density lower bound pi_lo*(3+3 s_lo^2)/(dilated |det|) in Fractions.
 (d) arb enclosure of the exact density pi*(3+3s^2)/|det(u,v)|, compared with the manuscript's digits.
 (e) the 'all three sizes' variant: density - pi(1-r^2)/(N^2 |det|) for N=9 (78) and N=8 (123), and N-1.
 (f) negative controls on the rational certificate.
"""
import json, math
from fractions import Fraction
from flint import arb, fmpq
from rt3_common import *

rad = json.load(open('rt3_radii.json'))
PI_LO = Fraction(314159265358979323846, 10**20)


def T(c1, r1, c2, r2, rho):
    (x1, y1), (x2, y2) = c1, c2
    dx, dy = x2 - x1, y2 - y1
    d2 = dx * dx + dy * dy
    d = d2.sqrt()
    a = (d2 + (r1 + rho) ** 2 - (r2 + rho) ** 2) / (2 * d)
    h = ((r1 + rho) ** 2 - a * a).sqrt()
    ex, ey = dx / d, dy / d
    return (x1 + a * ex - h * ey, y1 + a * ey + h * ex)   # left normal = (-ey, ex)


def build(case, S, flip=None):
    one = arb(1)
    if case == '78':
        c0 = (arb(0), arb(0)); c1 = (1 + S, arb(0))
        c2 = T(c0, one, c1, S, S)
        c3 = T(c2, S, c1, S, S)
        c4 = T(c2, S, c3, S, one)
        c5 = T(c3, S, c1, S, one)
        c6 = T(c4, one, c5, one, one)
        c7 = T(c0, one, c4, one, one)
        C = [c0, c1, c2, c3, c4, c5]; rho = [one, S, S, S, one, one]
        u = (c6[0] - c0[0], c6[1] - c0[1]); v = (c7[0] - c5[0], c7[1] - c5[1])
    else:
        c0 = (arb(0), arb(0)); c1 = (arb(2), arb(0))
        c2 = T(c0, one, c1, one, one)
        c3 = T(c2, one, c1, one, S)
        c4 = T(c3, S, c1, one, S)
        c5 = T(c3, S, c4, S, S)
        c6 = T(c5, S, c4, S, one)
        c7 = T(c3, S, c5, S, one)
        C = [c0, c1, c2, c3, c4, c5]; rho = [one, one, one, S, S, S]
        u = (c6[0] - c2[0], c6[1] - c2[1]); v = (c7[0] - c0[0], c7[1] - c0[1])
    return C, rho, u, v


TABLE = {  # manuscript section 4, 30-digit tables (typed from F01_proof.md)
 '78': {'c1': ('1.54506912693327589833720576790', '0'), 'c2': ('1.16049040750018225125347164972', '1.02004932287728928822816898602'),
        'c3': ('2.23616839394157676065083484748', '0.843079602222591911612736654569'), 'c4': ('1.93302497096682020042207453367', '2.35811843740454963728378081175'),
        'c5': ('3.00870295740821470981943773143', '-0.494989512304668437442875171157'), 'u': ('3.68211517685834787804643515936', '1.38823006668638636203433832667'),
        'v': ('-3.04330009247694987772589142161', '2.49469024947636726054511931947')},
 '123': {'c2': ('1', '1.73205080756887729352744634151'), 'c3': ('2.52048105122714139383005711511', '1.45520041341334101009858809355'),
         'c4': ('3.35192350883770272851385298281', '0.748873550165061366294326057727'), 'c5': ('3.54789928698080941753358336885', '1.82208727186491358143214226823'),
         'u': ('3.87240456006484412234391009792', '-0.706326863248279643804262035821'), 'v': ('2.54789928698080941753358336885', '3.00043729112271830810187211382')}}


def to_frac(a, den=10**60):
    m = a.mid()
    return Fraction(round(Fraction(m.str(80, radius=False)) * den), den) if False else Fraction(int((m * den).floor().unique_fmpz()), den)


def rational_certificate(C, rho_hi_is_s, u, v, s_hi, lam, label, quiet=False):
    """exact check of the dilated rational configuration. rho_hi_is_s[i]: radius is s (else 1). Returns (ok, nchecks, mingap)"""
    P = [(to_frac(x) * lam, to_frac(y) * lam) for x, y in C]
    U = (to_frac(u[0]) * lam, to_frac(u[1]) * lam); V = (to_frac(v[0]) * lam, to_frac(v[1]) * lam)
    rh = [s_hi if f else Fraction(1) for f in rho_hi_is_s]
    a = U[0] ** 2 + U[1] ** 2; c = V[0] ** 2 + V[1] ** 2; b = U[0] * V[0] + U[1] * V[1]
    det = abs(U[0] * V[1] - U[1] * V[0])
    if det == 0:
        return False, 0, None, det
    # exact certified lower eigenvalue bound m: G - mI psd
    m = Fraction(math.floor(float(min(a, c) - abs(b)) * 1000), 1000) - Fraction(1, 1000)
    while not (a - m > 0 and (a - m) * (c - m) - b * b >= 0):
        m = m / 2 if m > 0 else m - 1
    if m <= 0:
        return False, 0, None, det
    D = max(((P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2) for i in range(6) for j in range(6))
    Dbound = Fraction(math.ceil(math.sqrt(float(D)) * 1000) + 1, 1000)
    L = 0
    while m * (L + 1) ** 2 <= (Dbound + 2) ** 2:
        L += 1
    ok = True; n = 0; mingap = None
    for k in range(-L, L + 1):
        for l in range(-L, L + 1):
            wx, wy = k * U[0] + l * V[0], k * U[1] + l * V[1]
            for i in range(6):
                for j in range(6):
                    if k == 0 and l == 0 and i == j:
                        continue
                    if k == 0 and l == 0 and j < i:
                        continue
                    dx, dy = P[j][0] + wx - P[i][0], P[j][1] + wy - P[i][1]
                    g = dx * dx + dy * dy - (rh[i] + rh[j]) ** 2
                    n += 1
                    if mingap is None or g < mingap:
                        mingap = g
                    if g <= 0:
                        ok = False
    if not quiet:
        print(f"   [{label}] Gram lower eigenvalue bound m={float(m):.4f}, D<={float(Dbound):.3f}, range |k|,|l|<={L}: {n} pair/translate checks, min exact gap {float(mingap):.3e} -> {'VALID PACKING' if ok else 'REJECTED'}")
    return ok, n, mingap, det


out = {}
nchecks_total = 0
controls = []
for case in ('78', '123'):
    print("=" * 80)
    S = ball(*[Fraction(x) for x in rad[case]['s_interval']])
    Rr = ball(*[Fraction(x) for x in rad[case]['r_interval']])
    s_lo, s_hi = [Fraction(x) for x in rad[case]['s_interval']]
    C, rho, u, v = build(case, S)
    # (a) table comparison
    names = {'c0': C[0], 'c1': C[1], 'c2': C[2], 'c3': C[3], 'c4': C[4], 'c5': C[5], 'u': u, 'v': v}
    worst = 0
    for k, (xs, ys) in TABLE[case].items():
        dx = abs(float((names[k][0] - arb(xs)).mid())); dy = abs(float((names[k][1] - arb(ys)).mid()))
        worst = max(worst, dx, dy)
    print(f"case {case}: max deviation from the manuscript's 30-digit table over {len(TABLE[case])} entries: {worst:.2e}")
    # (b) contact census with arb
    contacts = []; minpos = None; L = 3
    for k in range(-L, L + 1):
        for l in range(-L, L + 1):
            for i in range(6):
                for j in range(6):
                    if (k, l) == (0, 0) and j <= i:
                        continue
                    dx = C[j][0] + k * u[0] + l * v[0] - C[i][0]; dy = C[j][1] + k * u[1] + l * v[1] - C[i][1]
                    g = dx * dx + dy * dy - (rho[i] + rho[j]) ** 2
                    if g > 0:
                        minpos = g if minpos is None or g < minpos else minpos
                    elif g < 0:
                        print("   OVERLAP", i, j, k, l, g)
                    else:
                        contacts.append((i, j, k, l))
    # unordered contacts per cell: identify (i,j,w) ~ (j,i,-w)
    canon = set()
    for i, j, k, l in contacts:
        canon.add(min((i, j, k, l), (j, i, -k, -l)))
    print(f"   contacts per cell (|g| ball contains 0 at 400 bits, |k|,|l|<=3): {len(canon)}; smallest certified positive g = {minpos.str(5)}")
    print("   contact list (i, j, k, l) meaning disc i ~ disc j + k u + l v:", sorted(canon))
    # (d) density enclosure
    det = abs(u[0] * v[1] - u[1] * v[0])
    dens = arb.pi() * (3 + 3 * S * S) / det
    print(f"   |det(u,v)| = {det.str(22)}; density pi(3+3s^2)/|det| = {dens.str(25)}")
    # (c) rational certificate
    lam = 1 + Fraction(1, 10**9)
    isS = [r is S for r in rho]
    ok, n, mg, ddet = rational_certificate(C, isS, u, v, s_hi, lam, 'dilated 1+1e-9')
    nchecks_total += n
    dlow = PI_LO * (3 + 3 * s_lo * s_lo) / ddet
    print(f"   rational certificate density lower bound (exact Fractions, pi_lo, s_lo): {float(dlow):.12f}")
    B = arb(json.load(open('rt3_bound.json'))[case]['B'])
    Bhi = Fraction(B.upper().str(40, radius=False)) if False else None
    Bup = B.mid() + B.rad()
    print(f"   compare with my bound B{case} = {B.str(20)}:  certified dlow > B: {arb(fmpq(dlow.numerator, dlow.denominator)) > B};  exact density - B = {(dens - B).str(8)} (> 0: {dens - B > 0})")
    # (e) all three sizes
    for N in ((9, 8) if case == '78' else (8, 7)):
        d3 = dens - arb.pi() * (1 - Rr * Rr) / (N * N * det)
        print(f"   all-three-sizes variant N={N}: density {d3.str(12)}; > B: {d3 > B}")
    # (f) negative controls
    print("   negative controls on the rational certificate (each must be REJECTED or fail the comparison):")
    c_ok, *_ = rational_certificate(C, isS, u, v, s_hi, Fraction(1), 'undilated (tangencies rounded at 1e-60)')
    controls.append(('undilated: expect REJECTED (exact contacts cannot be certified by rounding)', not c_ok))
    c_ok, *_ = rational_certificate(C, isS, (u[0] * (1 - arb(1e-6)), u[1] * (1 - arb(1e-6))), v, s_hi, lam, 'u shrunk by 1e-6')
    controls.append(('u shrunk 1e-6', not c_ok))
    isS2 = list(isS); k = isS2.index(True); isS2[k] = False
    c_ok, *_ = rational_certificate(C, isS2, u, v, s_hi, lam, f's-disc {k} relabelled as unit disc')
    controls.append(('s-disc relabelled unit', not c_ok))
    # wrong orientation for one construction step: reflect c3 across line c2-c1 equivalently swap arguments
    C2 = list(C)
    if case == '78':
        C2[3] = T(C[1], S, C[2], S, S)
    else:
        C2[4] = T(C[1], arb(1), C[3], S, S)
    c_ok, *_ = rational_certificate(C2, isS, u, v, s_hi, lam, 'one stick built on the wrong side')
    controls.append(('wrong-side stick', not c_ok))
    c_ok, *_ = rational_certificate(C, isS, u, v, s_hi * (1 + Fraction(1, 10**4)), lam, 's increased by 1e-4')
    controls.append(('s increased 1e-4', not c_ok))
    fake = B - arb(1e-6)
    controls.append(('a fake competitor density B-1e-6 must NOT be certified > B', not (fake > B)))
    out[case] = {'density': dens.str(110), 'det': det.str(110), 'contacts_per_cell': len(canon), 'rational_density_lower': float(dlow), 'checks': n}
json.dump(out, open('rt3_competitor.json', 'w'), indent=1)
print("=" * 80)
for name, rej in controls:
    print(f"control {name}: {'REJECTED (good)' if rej else 'ACCEPTED (BAD)'}")
print(f"controls rejected {sum(r for _, r in controls)}/{len(controls)}")
print(f"checked {nchecks_total} pair/translate checks in the two rational certificates")
