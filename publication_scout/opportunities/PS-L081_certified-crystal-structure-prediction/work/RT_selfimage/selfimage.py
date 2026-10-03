# RED TEAM: independent recomputation of the F04 offset: same-species Buckingham self-image sum for O-O at L=3.9,
# hard cutoff 10 A, S = sum_{n!=0, |nL|<=10} A exp(-|nL|/rho) - C/|nL|^6 ; offset of weight-1 vs weight-1/2 for 3 O = 3*S/2
from mpmath import mp, mpf, exp, sqrt
mp.dps = 30
A, rho, C, L, rc = mpf('1388.77'), mpf('0.36262'), mpf('175'), mpf('3.9'), mpf('10')
S = mpf(0); cnt = 0
for i in range(-3, 4):
    for j in range(-3, 4):
        for k in range(-3, 4):
            if i == j == k == 0: continue
            r = L * sqrt(i*i + j*j + k*k)
            if r <= rc: S += A * exp(-r / rho) - C / r**6; cnt += 1
print('images within cutoff:', cnt, ' S_OO =', mp.nstr(S, 12), ' offset 3*S/2 =', mp.nstr(3 * S / 2, 12))
print('true -158.4196662083 + offset =', mp.nstr(mpf('-158.4196662083') + 3 * S / 2, 12))
