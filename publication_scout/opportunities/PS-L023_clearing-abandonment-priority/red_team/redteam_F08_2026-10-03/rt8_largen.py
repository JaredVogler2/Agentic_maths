"""Red-team F08: Theorem A (strict betweenness) and the first integral at large n, exact Fractions, extreme
parameters incl. late kappa sign change (a just below 1) and the a = b+1 degenerate case."""
import sys, time
from fractions import Fraction as Fr
from rt8_dp import XZ_seq
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
P = [(Fr(99,100),Fr(5)), (Fr(999,1000),Fr(1,2)), (Fr(1,1000),Fr(1000)), (Fr(1000),Fr(1,1000)), (Fr(1,2),Fr(1,10)),
     (Fr(3),Fr(2)), (Fr(1,3),Fr(4,3)), (Fr(7,8),Fr(7)), (Fr(50),Fr(1,100)), (Fr(1,100),Fr(50)), (Fr(2),Fr(2)),
     (Fr(9,10),Fr(9)), (Fr(1),Fr(3)), (Fr(1),Fr(1,3))]
out = open('rt8_largen_output.txt', 'w')
tot = 0; t0 = time.time()
for a, b in P:
    L, U, X = XZ_seq(a, b, N)
    c0, c1, F = b/a, (b+1)/(a+1), b*(a-b)/a
    cross = next((n for n in range(1, N+1) if (a-1)*n + a*b <= 0), None)
    bad = 0
    for n in range(1, N+1):
        D = (b+n)*L[n]/n - c0; Z = X[n] - c0; k = (a-1)*n + a*b
        bad += (b+1-a)*(b+n)*Z != (b+1)*(F - k*D)
        if a != b:
            bad += not ((a-b)*Z > 0)
            if n >= 2: bad += not ((a-b)*(X[n]-c1) < 0)
        else:
            bad += X[n] != 1
        tot += 1
    s = f'a={a} b={b}: n<= {N}, first kappa<=0 at n={cross}, X(N)-c0 ~ {float(X[N]-c0):.3e}, c1-c0 = {float(c1-c0):.3e}, failures {bad}  [{time.time()-t0:.0f}s]'
    print(s); out.write(s + '\n'); out.flush()
s = f'LARGEN: {len(P)} parameter pairs x n<= {N}: {tot} (set,n) exact checks (first integral + strict betweenness)'
print(s); out.write(s + '\n')
