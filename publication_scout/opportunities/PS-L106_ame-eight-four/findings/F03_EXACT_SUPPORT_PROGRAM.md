# F03 — support lower bound audit and exact search constraints

Let psi=sum_{x in [4]^8} alpha_x |x>. For any four-coordinate subset S, diagonal entries of rho_S are
(rho_S)_{u,u}=sum_{x: x_S=u}|alpha_x|^2=1/256.
Therefore every u in [4]^4 has at least one support preimage, proving |supp psi|>=256.

If equality holds, each of the 256 fibers for any fixed S contains exactly one global support word. Since this holds for every S, the support is an OA(256,8,4,4). This proof uses only the diagonal marginal equations and is exact.

For N>256, define integer incidence variables z_x in {0,1}. Necessary combinatorial constraints:
for every |S|=4 and u in [4]^4, sum_{x:x_S=u} z_x >=1.
Thus a support search at fixed N is a set-cover/0-1 feasibility problem with 35*256=8960 covering inequalities plus sum_x z_x=N, before amplitudes/phases.

Stronger amplitude-aware necessary condition: positive weights p_x=|alpha_x|^2 must satisfy for every S,u,
sum_{x:x_S=u} p_x=1/256.
Off-diagonal marginal constraints then require, for every S and u!=v,
sum_w alpha_{u,w} conjugate(alpha_{v,w})=0.

This yields a staged exact architecture: binary support cover -> positive rational/real marginal weights -> complex orthogonality. A certificate of infeasibility for N<=N0 at the first two stages would be a rigorous support lower bound for all AME(8,4), independent of stabilizer assumptions.
