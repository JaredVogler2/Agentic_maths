# F03 Certified bound mu(Z^3) <= 79388253/2^24 = 4.7319086194 from the memory-16 automaton

Opportunity: PS-L045 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` (was `CANDIDATE_CONSTRUCTION`; changed by red team 2026-10-03c) · Track(s): P

## Red-team correction (2026-10-03c)
The certificate and the superset argument SURVIVE (fresh red-team builder with a different canonicalisation and
its own exact certificate reproduces 12,994,574 orbits, 53,163,324 nonzeros and P = 79388253; a definition-level
brute-force count agrees with the automaton beyond n = k+1). But the bound is NOT an improvement: MacDonald, Joseph, Hunter, Moseley, Jan, Guttmann, "Self-avoiding walks on the simple cubic lattice", J. Phys. A 33 (2000) 5973-5983, doi:10.1088/0305-4470/33/34/303
published a rigorous mu(Z^3) < 4.7114, which is 0.0205 below 4.7319. "0.00679 below the published 4.7387" is
therefore not a state-of-the-art improvement. Novelty class: stronger/certified verification at best (the memory-16
constant itself was not published), not a new result on mu(Z^3). Signal withdrawn.

## Claim (original; the comparison with 4.7387 as state of the art is superseded)
mu(Z^3) <= mu(3,16) <= 79388253 / 2^24 = 4.731908619404..., where mu(3,16) is the growth constant of walks on Z^3
with no loop of length <= 16. This is 0.00679 below the published 4.7387 (Pönitz–Tittmann 2000, k = 14; quoted as
4.73871 in 2025). Also certified: mu(3,16) >= 5080848063 / 2^30 = 4.7319084992, so the method at k = 16 gives
nothing better than 4.73190850. Status: computationally certified by an exact integer certificate; the correctness of
the automaton rests on the argument below plus cross-checks; not yet red-teamed or independently re-derived by a
human. Ladder level 3.

## Argument (why the certificate bounds mu)
1. Every self-avoiding walk has no loop of any length, so c_n <= f_16(n), the number of n-step walks from the origin
   with w_i != w_j whenever 0 < j - i <= 16. Hence mu <= limsup f_16(n)^{1/n}.
2. Automaton. For a walk w_0..w_n let the state be the suffix w_{n-l}..w_n (translated so w_n = 0) with l maximal
   subject to l + |w_n - w_{n-l}|_1 <= 16 (l = 0 allowed). (a) j + |w_n - w_{n-j}|_1 is non-decreasing in j, so
   every vertex w_{n-j} with j > l satisfies j + |w_n - w_{n-j}|_1 > 16, and since one step changes |.|_1 by 1 this
   stays > 16 forever: such a vertex can never be revisited within a loop of length <= 16. (b) A step to vertex u is
   allowed iff u is not one of w_{n-15}..w_n; by (a) and because a stored vertex has back-distance <= 15, this is
   equivalent to u not being a stored vertex of the state. (c) The next state is a function of (state, step) only.
   So f_16(n) equals the number of length-n step sequences of the automaton from the empty state.
3. Symmetry. The 48 signed permutations of axes act on states and commute with steps, so the matrix B indexed by
   orbits, B[c, c'] = number of steps from a fixed representative of c into orbit c', is well defined, and
   f_16(n) = e_0^T B^n 1 (e_0 = orbit of the empty state). B has 12,994,574 rows and 53,163,324 nonzero entries.
4. Certificate. V is a vector of positive integers (1 <= V_i <= 2^34) with 2^24 (B V)_i <= 79388253 V_i for every i.
   With lambda = 79388253/2^24: B^n V <= lambda^n V componentwise, so f_16(n) = e_0^T B^n 1 <= e_0^T B^n V <=
   lambda^n V_0. Therefore mu <= lambda.

## Evidence
- Builder: `work/A1_pt_automaton/build.cpp` (`./build 3 16 out/d3k16`, 117 s, about 1.2 GB). Output line in
  `work/A1_pt_automaton/RESULTS_SUMMARY.txt`. Matrix/vector files (370 MB + 104 MB) kept outside the repo; SHA-256 in
  `verification/manifest_bin.sha256` (build is deterministic; regenerate with the command above).
- Upper certificate check: `verification/check_cert_d3k16.out`: all 12,994,574 rows PASS in overflow-guarded int64;
  200,001 rows re-checked with Python big integers; negative controls (P-1; one entry of B bumped in the tightest row;
  one V entry zeroed) all rejected.
- Lower certificate: `verification/check_lower_d3k16.out`: 12,994,574 rows, PASS, 2/2 negative controls rejected.

## Verification
- Automaton counts f_16(n) equal the SAW counts c_n of OEIS A001412 for all n <= 16 (as required, since the first
  loop excluded only by k > 16 needs 18 steps).
- Same automaton code reproduces all 16 Pönitz–Tittmann Table 2 values (F02), including the k = 14 value 4.7387.
- Independent Python window automaton (no trimming, no symmetry; different algorithm) agrees with the builder on counts
  and mu(d,k) for small k (`verification/independent_window.out`); it cannot reach k = 16 (c_15 ~ 2e10 states).
- Separate C++ implementation with a different state representation (`verification/indep_ageset.cpp`: sets of
  (position, age) pairs, string keys, its own canonicalisation and certificate), run at k = 16 (1083 s, 3.6 GB):
  12,994,574 states, 53,163,324 nonzeros (identical), power bracket [4.731908554498, 4.731908554507] (identical),
  its own exact i128 certificate rho <= 79388254/2^24 = 4.7319086790 with 0 bad rows, and counts f_16(n), n <= 16,
  equal to A001412 (`verification/indep_ageset.out`). Caveat: it turned out to be algorithmically equivalent (relevant vertices always form a
  suffix, by step 2(a)), so it is a code-level, not an algorithm-level, independent check.
- All checks were written by one agent: correlated verification. No human review.

## Novelty
Searched after the result: "4.7319", "4.73191" with connective constant / cubic (no hit), "finite memory" SAW bounds,
Couronné Z^3, arXiv newest "connective constant" abstracts. Nothing below 4.7387 found for Z^3 (F01).
Novelty class (§10): new result (candidate) — a straightforward extension (k = 14 -> 16) of a 2000 method with
2026 hardware; the value is the contribution, the method is not new.

## Caveats and open questions
- Small and method-incremental: an expert may regard k = 16 as routine; a stronger note would add k = 18 and/or
  Couronné-type simplifications (small bridges) in Z^3 (F05).
- Statement-fidelity: the bound is on the standard connective constant of nearest-neighbour SAW on Z^3.
- Red team and an algorithm-level independent re-derivation are still owed (§9.6).

## Provenance
claude/jolly-faraday-tnc5k0, 2026-10-03, autonomous run; owner directed nothing specific. Private.
Reproduce: `cd work/A1_pt_automaton && g++ -O2 -o build build.cpp && ./build 3 16 out/d3k16 && python3
../../verification/check_cert.py out/d3k16 out/d3k16_vec.bin 79388253`.

## Promotion
Not promoted (would be the headline of this opportunity).
