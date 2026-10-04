# Generalized amplitude-damping self-power pilot

For generalized amplitude damping with damping gamma and equilibrium parameter p, let a=2p-1. The affine Bloch map is
(x,y,z) -> (sqrt(1-gamma)x, sqrt(1-gamma)y, (1-gamma)z + gamma a).

For a pure input x^2+y^2+z^2=1, maximizing the output Bloch radius is a one-variable concave quadratic. Its stationary point is z=a and gives
r_max^2 = 1-gamma + gamma a^2.
Hence
S_min(Phi_GAD)=h2((1+r_max)/2).
This exact baseline is useful for certifying two-use additivity.

Numerical falsification pilot (random pure two-qubit states, independent implementation):
(gamma,p)=(0.3,0.3): one-use ~0.35677, no two-use sample below 2*S_min.
(0.5,0.5): one-use ~0.60088, no two-use sample below 2*S_min.
(0.8,0.2): one-use ~0.61163, no two-use sample below 2*S_min.
Random search is not evidence of additivity; product minimizers are measure-zero and the observed positive slack is expected. Next step is Schmidt/local-phase reduction plus interval global optimization of the exact 4x4 output eigenvalues.
