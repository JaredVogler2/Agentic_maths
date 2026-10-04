# PS-L112 — minimum-output entropy additivity with a nonunital qubit channel

QIQCOP's September 2026 audit records the problem as unsolved: for arbitrary qubit CPTP Phi and arbitrary finite-dimensional Omega, is S_min(Phi tensor Omega)=S_min(Phi)+S_min(Omega)? The unital case is known.

## Agent-sized route
Do not attack the unrestricted partner first. Start with nonunital qubit self-powers and canonical low-Kraus-rank families (amplitude-damping/generalized amplitude-damping and nearby affine Bloch maps).

1. derive exact one-use S_min from Bloch ellipsoid geometry where possible;
2. Schmidt-reduce pure two-qubit inputs for Phi tensor Phi;
3. search numerically for negative additivity slack;
4. if none, interval-certify the global minimum for a one-parameter family and convert the certificate into an analytic inequality;
5. if negative slack appears, freeze rational/algebraic parameters and independently certify strict inequality.

A proved new nonunital family is a publishable partial result; a certified counterexample solves the parent question negatively.
