# PS-L074 certificate specification (eps-certificates for V*_N >= T)

## 1. Objects
V(r) = r^-12 - 2 r^-6, W(s) = V(sqrt s) = s^-6 - 2 s^-3. E_N(x) = sum_{i<j} W(|x_i - x_j|^2). V*_N = inf E_N.
Inputs: N; integer D; rationals T, L1, L2 with L1 <= V*_{N-1}, L2 <= V*_{N-2} (certified elsewhere: V*_3 = -3 and
V*_4 = -6 are the trivial pair floors; V*_5 >= -9.113852 is F02; for N = 6 the input L1 must be a checked N = 5 value).

## 2. Why "every leaf closed" implies V*_N >= T
1. A global minimiser X* exists, and diam(X*) < D(N) with D(5) = 3, D(6) = 4, D(7) = 5, D(8) = 6. Source: S1 §2
   slice argument. The integer bounds were re-derived here in exact rationals with the conservative inter-slice kernel
   V(d-1) of S3, by brute force over all slice profiles (`work/A0_local_opt/diameter_bounds.txt`). They agree with S1's
   code output.
   - The argument: if a unit slice between two atoms were empty, translating one side towards the other would strictly
     decrease every cross-pair distance, all of which exceed 1, so it would strictly decrease E. This contradicts
     minimality, so every slice is occupied.
   - Hence D slices with E_LB(D) > E_CCD >= V*_N cannot occur.
2. Gauge. Relabel and move X* by an isometry so that:
   - (1,2) is a closest pair, and atom 3 is an atom closest to atom 1 among the rest;
   - atoms 4..N are sorted by x;
   - x_1 = 0, x_2 = (a, 0, 0) with a > 0, x_3 = (x3, y3, 0) with y3 >= 0, and z4 >= 0 (by reflection).

   This configuration lies in the root box: a, y3, z4 in [0, D], all other coordinates in [-D, D] (every atom is within
   diam < D of atom 1). It satisfies F1 r_ij >= r_12, F2 r_13 <= r_1k (k >= 4), F3 x_k <= x_{k+1} (k >= 4) and
   F4 r_ij <= D. So it lies in no leaf marked infeasible (254), because such a leaf violates F1-F4 at every point.
3. The leaves partition the root box (bisection tree replayed exactly). So the image of X* lies in a leaf of kind 255
   (or 252). Every point x of a 255-leaf satisfies E(x) >= T, because:
   - m_ij <= W(r_ij^2) for every feasible point. For pairs other than (1,2) the range is clipped below by a_lo^2, which
     is valid by F1.
   - The sum of the m_ij is at most E.
   - For each i, the sum over pairs not touching i is >= V*_{N-1} >= L1. The analogous statement holds for pairs
     {i, j} with L2.
   - In each case the remaining pairs are bounded by their m.

   Every point x of a 252-leaf satisfies E(x) >= E(c) - sum_v mag(G_v) rad_v >= T, by the mean value theorem along
   the segment c -> x, which stays inside the box. G_v encloses dE/dv over the box.

   Hence E(X*) >= T, i.e. V*_N >= T.
4. What this does NOT prove: that the putative configuration is the global minimiser. It proves only that V*_N lies
   in [T, E(x_put)], and E(x_put) is computed exactly in `work/A0_local_opt/putative.json`. The exact statement needs a
   neighbourhood argument: an interval-Hessian / Krawczyk test showing a unique critical point in each surviving
   neighbourhood. This is not implemented (deep_dive.md §3).

## 3. Certificate format
Preorder byte stream over the bisection tree of the root box. A byte k < 3N - 6 means: bisect variable k at its exact
midpoint; the lower child comes next, then the upper child. 255 marks a leaf closed by the pair/subset bound, 254 a
leaf closed by F1-F4, and 252 a leaf closed by the mean-value bound. Any other byte, unconsumed boxes or trailing bytes
make the certificate fail.
Variables: 0 = x2; 1, 2 = x3, y3; then (x, y, z) of atoms 4..N.

## 4. Checker
`check_cert.py` (python-flint). Boxes are exact fmpq values and squared-distance ranges are exact. W is evaluated in
160-bit arb balls, and every comparison must hold for the whole ball. The checker shares no code with `ljbb.c`. Leaf
kind 252 is not yet supported by the checker, so certificates containing 252 leaves are currently C-only (unchecked)
and are not claimed. Negative controls are in `negative_controls.sh`; the output is in `negative_controls_out.txt`
(9/9 rejected).

## 5. Gauge soundness test
`gauge_soundness_test.py` maps 3000 sampled N = 5 configurations through the gauge of §2 and locates each in the
committed eps = 1e-2 tree. The samples are perturbed minima at sigma 0.05 and 0.25, and random clouds, each with a
random labelling. Asserts: every gauge-fixed point lies in the root box and in no infeasible (254) leaf; any point in
a bound leaf has E >= T.

Result: 3000/3000 in bound leaves, 0 failures, PASS (`gauge_soundness_out.txt`). Negative control: the same test with
the gauge broken (farthest pair instead of closest pair as atoms 1, 2) puts 28/300 points in infeasible leaves -> FAIL,
as it must. Float64 test; it is a consistency check, not a proof.
