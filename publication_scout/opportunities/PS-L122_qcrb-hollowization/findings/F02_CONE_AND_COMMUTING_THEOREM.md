# F02 — exact cone criterion and qutrit diagonal-triple classification

## 1. Exact finite criterion
Let A_1,...,A_m be traceless Hermitian d x d matrices. A rank-one POVM {w_j |x_j><x_j|} with every outcome hollow for every A_i exists iff

I_d is in cone{ |x><x| : x != 0 and x^* A_i x = 0 for all i }.

Proof: POVM completeness is exactly sum_j w_j |x_j><x_j|=I with w_j>0; hollowization is exactly x_j^* A_i x_j=0. Conversely any finite conic representation is such a POVM after normalizing rays and absorbing norms into weights. By finite-dimensional conic Caratheodory, at most d^2 rays are required.

This separates the problem into (a) algebraic common-zero variety and (b) convex-cone membership.

## 2. Complete qutrit commuting/diagonal triple theorem
For d=3, suppose all A_i commute. Simultaneously diagonalize them. Let a^(i) in R^3 be their diagonals, each orthogonal to 1=(1,1,1) because tr A_i=0.

For a unit vector x, put p=(|x_1|^2,|x_2|^2,|x_3|^2) in the probability simplex. The hollow equations are a^(i) dot p=0 for all i.

But every a^(i) lies in 1^perp. Hence p_*=(1/3,1/3,1/3) solves all equations, regardless of the number of commuting traceless Hermitians.

Choose the Fourier orthonormal basis
x_k=(1,omega^k,omega^(2k))/sqrt(3), k=0,1,2, omega=e^(2 pi i/3).
Every x_k has p=p_*, so x_k^* A_i x_k=0 for every i, and sum_k |x_k><x_k|=I.

THEOREM: every finite commuting family of traceless Hermitian 3x3 matrices is simultaneously hollowizable by a projective measurement (indeed the Fourier basis after common diagonalization).

The same proof works in arbitrary d: every commuting family of traceless Hermitian dxd matrices is simultaneously hollowizable using any complex Hadamard basis relative to a common eigenbasis.

## 3. Consequence
Any qutrit obstruction/counterexample must be genuinely noncommuting. Nonorthogonal POVMs cannot be dismissed: projective infeasibility does not imply cone infeasibility.

## Novelty status
The commuting-family theorem is elementary and likely folklore; do not claim publication novelty without a targeted search. Its value is a rigorous reduction of the PS-L122 search space.
