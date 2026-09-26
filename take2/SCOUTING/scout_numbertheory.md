# take2 scouting report: number theory (Diophantine constructions, additive/combinatorial NT, covering systems, Egyptian fractions, prime patterns, integer complexity, digit problems)

Scout: number-theory scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: COMPLETE for this scouting pass (2026-09-26); written incrementally

Provisional keys only (prefix `NT-`). No `T2-Nxx` IDs are assigned here; those are assigned later in
`SCOUTING/CANDIDATE_POOL.md`. No bare repository `Pxx` names are used for take2 problems.

Excluded by instruction (repository problems): Baillie-PSW (T2-R01), rational Diophantine septuple (T2-R02),
Earth-Moon (T2-R03), the two IRDCS covering problems (T2-R04, T2-R05), Gog-Magog (T2-R06).

Claim labels follow Prompt2 sections 12-13. Everything in this file is a literature/status assessment, not a
mathematical claim. "Open as of <date>" means only: no resolution was found by the searches listed; it never
means novelty is established (NOVELTY_REQUIRES_EXPERT_REVIEW applies to every candidate before any claim).

## Environment assumed for cost estimates
4 shared CPUs, 15 GB RAM; python3 + ortools/pysat/networkx/sympy/gmpy2; cadical; nauty; gcc/g++; cargo; PARI/GP (gp CLI).

## Index of candidates
| provisional key | section title | target type | U(P) |
|---|---|---|---|
| NT-COVER-LADDER | extremal distinct covering systems with fixed least modulus (M(6) >= 168?, L_min(8), HKLT problems; + (d) squarefree least modulus 3) | classification / construction | MEDIUM |
| NT-HL2-CROSSOVER | first x with rho*(x) > pi(x) (least k with H(k) < p_k; 2331 <= x* <= 3159) | construction / finite-extension | MEDIUM-LOW |
| NT-LEHMER-DEG | Lehmer's problem: extend 2008 exhaustive Mahler-measure ranges (deg 46/56/58) | finite-extension | MEDIUM-LOW |
| NT-PPN-ZNAM | primary pseudoperfect numbers / Znám's problem after Wang's 9-factor example (uniqueness, enumeration, r >= 11) | classification / construction | MEDIUM-LOW |
| NT-R3-212 | exact r_3(N) beyond N = 211 (is r_3(212) = 43?) | finite-extension | LOW-MEDIUM |
| NT-INTCPLX-2A3B | integer complexity: verify ||2^a 3^b|| = 2a + 3b beyond a <= 48 | finite-extension (counterexample possible) | LOW-MEDIUM |
| NT-SPOOF-7 | positive odd spoof perfect (Descartes-type) factorizations with seven bases | classification / construction | MEDIUM-LOW |

## Candidates

(appended below, one section per candidate)

### Candidate NT-COVER-LADDER — extremal distinct covering systems with fixed minimum modulus (M(6) >= 168?; L_min(8) = ?)

- **Exact statement.** A *distinct covering system* is a finite set of congruences x = r_i (mod n_i) with
  1 < n_1 < n_2 < ... < n_k (pairwise distinct moduli) such that every integer satisfies at least one congruence.
  Let m = n_1 (minimum modulus), M = n_k (largest modulus), L = lcm(n_i). Define M(m) = min M and L_min(m) = min L over
  distinct coverings with minimum modulus m. Open sub-targets (each finite):
  (a) Klein's Conjecture 1: M(6) = 168, i.e. there is **no** distinct covering with all moduli in [6, 167]
      (a covering with M = 168 exists).
  (b) Determine L_min(8) (first undetermined value of the L-ladder after L_min(7) = 10080).
  (c) Harrington–Klein–Lowrance–Trifonov (HKLT) Problems 1–3: existence of a distinct covering with m = 9 and
      L of the form 2^a 3^b 5^c ("we expect that such a covering does not exist"); existence with m = 6 and
      L = 2^a·3^2·5 for some a (conjectured not); all (a,b,c) with a >= b >= c admitting m = 8 and L = 2^a 3^b 5^c.
- **Source.** (i) J. Dalton, O. Trifonov, "Extreme covering systems", J. Integer Sequences 25 (2022) Art. 22.9.1,
  https://cs.uwaterloo.ca/journals/JIS/VOL25/Trifonov/trif3.pdf (accessed 2026-09-26; text extracted: Problems 1–5 in
  Section 5). (ii) J. Klein, "On a conjecture of Krukenberg and a problem of Dalton and Trifonov", arXiv:2508.18062
  (Aug 2025), Integers 26 (2026) #A38, https://arxiv.org/abs/2508.18062 and https://math.colgate.edu/~integers/aa38/aa38.pdf
  (accessed 2026-09-26; text extracted: proves M(5) = 108, L_min(5) = 1440, L_min(6) = 5040; constructs m = 6, M = 168;
  Conjecture 1: M(6) >= 168; Conjecture 2: L_min(7) = 15120). (iii) J. Zhang, S. Zhang, "A distinct covering system
  with minimum modulus 7 and minimal least common multiple 10080", arXiv:2607.19029 (21 Jul 2026),
  https://arxiv.org/abs/2607.19029 (accessed 2026-09-26; text extracted: disproves Klein's Conjecture 2, proves
  L_min(7) = 10080 by reciprocal-sum / divisor / partial-sum filters + Gurobi). (iv) J. Harrington, J. Klein,
  J. Lowrance, O. Trifonov, "Covering systems where the prime divisors of all moduli are only 2, 3, or 5",
  arXiv:2605.18644 (18 May 2026), https://arxiv.org/abs/2605.18644 (accessed 2026-09-26; Section 2 "Open Problems",
  verbatim: "solving Problem 3 using integer programming is currently not computationally feasible").
  Background: Krukenberg, PhD thesis (1971); McNew–Setty (July 2025, Gurobi for covering problems; cited by HKLT, not read).
- **Source date.** 2022 (problems posed); 2025–2026 (latest progress and new conjectures).
- **Area.** Covering systems (Erdős); combinatorial number theory. Not an IRDCS problem (T2-R04/T2-R05 concern
  interval-restricted disjoint coverings of [1, n]; this is coverings of Z with distinct moduli).
- **Last confirmed open-status date.** 2026-09-26. Method: 3 web searches (Krukenberg 108; Dalton–Trifonov citations;
  covering min modulus records) and full-text grep of Klein (arXiv v-latest), Zhang–Zhang (Jul 2026) and HKLT (May 2026).
  Zhang–Zhang (the newest item, 2 months old) states only that L_min(7) = 10080 and names no result for m = 8;
  HKLT (May 2026) lists Problems 1–4 as open; Klein's Conjecture 1 (M(6) >= 168) is restated as open by HKLT.
  Not checked: arXiv:2506.11359 ("On the intervals for the non-existence of covering systems with distinct moduli",
  Jun 2025), which could touch (a); MUST be read before any work.
- **Strongest known result.** M(2..5) = 12, 36, 60, 108 (Krukenberg; Dalton–Trifonov; Klein); M(6) <= 168.
  L_min(2..7) = 12, 120, 360, 1440, 5040, 10080. For m = 8: a covering with L = 2^5·3^2·5^2·7 = 50400 is attributed
  to Krukenberg in Dalton–Trifonov's table (to be re-verified), and HKLT give m = 8 with L = 2^8·3^3·5^2 = 172800;
  no published lower bound specific to m = 8; the trivial one: adding a modulus-7 congruence to an m = 8 covering gives
  an m = 7 covering, so lcm(L, 7) >= 10080 (check the literature before relying on anything stronger).
  Largest known minimum modulus overall: 42 (Owens 2014); upper bound 616000 (Balister–Bollobás–Morris–Sahasrabudhe–Tiba).
- **Known computational range.** Integer programming (Gurobi) on sets of ~100 moduli (McNew–Setty 2025; Klein 2025;
  Zhang–Zhang 2026). No SAT/DRAT-certified nonexistence proofs found in these papers (Gurobi infeasibility is not an
  independently checkable certificate).
- **Relevant algorithms.** Prime-pruning lemma (a prime p can occur in a minimal covering only if >= p moduli are
  divisible by p; stronger density versions); reciprocal-sum filter; CRT fibre decomposition (restrict to classes mod p);
  SAT (CaDiCaL with DRAT/LRAT), CP-SAT, ILP; symmetry breaking by the affine group x -> ax + b (gcd(a, L) = 1).
  Repository SAT tooling for congruence problems exists (`src/p04/sat_solver.py`, T2-R05 `cert_m4/`).
- **Likely certificate type.** Existence: explicit congruence list (verify by checking coverage of Z/L; L <= ~10^6
  for these sub-targets is instant). Nonexistence: DRAT/LRAT proof per candidate L, or a checkable branching certificate.
- **Estimated computational cost.** (b): candidate L < 50400 whose divisors >= 8 have reciprocal sum >= 1 (the
  reciprocal-sum filter), taken in increasing order; each is an ILP/SAT instance with <= ~100 moduli and L clauses (L <= 5·10^4): small
  individually; the hard cases are "near-covers" (per Zhang–Zhang). Plausibly CPU-hours, not CPU-years — UNMEASURED,
  needs a pilot. (a): the simple pruning lemma removes primes >= 13 but not 11 (14 usable multiples of 11 in [6, 167]), so
  L | 2^7·3^4·5^3·7^2·11^2 ~ 7.7·10^9 — far too large for a flat encoding; needs CRT-fibre decomposition; unknown cost. (c) Problem 3: stated infeasible by ILP — likely out of reach.
- **Estimated conceptual difficulty.** Low–moderate for (b) (pure finite computation + standard filters); moderate for (a).
- **Obvious attack vectors.** Reproduce L_min(7) = 10080 with SAT (sanity check) -> enumerate candidate L for m = 8 in
  increasing order with filters -> SAT with DRAT proofs; local search / SAT for an m = 8 covering with L < 50400;
  for (a), CRT-fibre recursion over the prime 7 and 5 with SAT at the leaves.
- **Publication potential.** Moderate: each rung has been accepted as a stand-alone paper (Integers 2026; arXiv 2026).
  Independently checkable (DRAT) proofs would add value over Gurobi-based proofs.
- **Prior-art risk.** HIGH. At least two independent groups (Klein / Harrington / Lowrance / Trifonov / McNew / Setty,
  and Zhang–Zhang) published on exactly this ladder in May–July 2026; m = 8 is the obvious next case. Not an AI-lab
  target as far as found. Re-check arXiv immediately before starting.
- **Qualitative U(P).** MEDIUM. Excellent fit to Prompt2 (finite, exact, cheap verification, explicit certificates,
  SAT-friendly, credible source, recently publishable), offset by a live race with specialists. Best angle:
  L_min(8) with certified (DRAT) nonexistence proofs, done fast.

### Candidate NT-HL2-CROSSOVER — first x with rho*(x) > pi(x) (smallest k with H(k) < p_k)

- **Exact statement.** For k >= 1 let H(k) be the minimal diameter of an admissible k-tuple (a set of k integers that
  misses at least one residue class mod every prime). Let rho*(x) be the maximal size of an admissible set contained in
  an interval of x consecutive integers (OEIS A023193). The two Hardy–Littlewood conjectures together imply
  H(k) >= p_k for all k (Hensley–Richards 1972–74 show H(k) < p_k for all large k). Problem: determine the least
  k* with H(k*) < p_{k*} (equivalently the least x >= 2 with rho*(x) > pi(x)). Known: k* <= 447 because
  H(447) <= 3158 < p_447 = 3163 (Engelsma 2005). Two finite sub-targets:
  (a) existential — exhibit an admissible k-tuple with k <= 446 and diameter <= p_k - 2 (one certificate lowers 3159);
  (b) universal — prove H(k) >= p_k - 1 for every k <= 446 (then k* = 447 and x* = 3159 exactly).
- **Source.** A. V. Sutherland, "Sieve theory and gaps between primes: narrow admissible tuples", Oberwolfach slides,
  https://math.mit.edu/~drew/PrimeGapsOberwolfach3.pdf (accessed 2026-09-26; text extracted: "Theorem (Engelsma 2005)
  H(447) <= 3158 < p447 = 3163"; "For k <= 342 it contains optimal tuples contributed by Engelsma"). OEIS A023193,
  https://oeis.org/A023193 and b-file https://oeis.org/A023193/b023193.txt (accessed 2026-09-26; 2330 terms from
  Engelsma's data). Wikipedia "Second Hardy–Littlewood conjecture" (accessed 2026-09-26) still cites the 447-tuple in
  an interval of 3159 as the known example. Hensley & Richards, Acta Arith. 25 (1973/74); Richards, Bull. AMS 80 (1974).
- **Source date.** 1972–74 (problem); 2005 (Engelsma bound); 2013–2014 (Polymath8 tuple database).
- **Area.** Prime constellations / sieve extremal problems.
- **Last confirmed open-status date.** 2026-09-26. Method: 3 web searches + full text of Sutherland slides; abstracts of
  F. B. Holt, "On nonconvex constellations among primes I" (arXiv:2603.25896, Mar/Apr 2026) and "II: (458,3240)"
  (arXiv:2605.19165, 18 May 2026), https://arxiv.org/abs/2603.25896, https://arxiv.org/abs/2605.19165 (accessed
  2026-09-26): Holt studies Engelsma's (459,3242) and (458,3240) counterexample families through primorial cycles; the
  abstracts do not address minimality of 3159. Ellenberg–Fraser-Taliente–Harvey–Srivastava–Sutherland, "Generative
  modeling for mathematical discovery", arXiv:2503.11061 (Mar 2025) (full text grepped): uses narrow admissible tuples
  as an LLM-funsearch benchmark (focus k = 35265), not the crossover question. No source found stating k* < 447 or
  proving k* = 447. Polymath8 database page https://math.mit.edu/~primegaps/ did not render (dynamic); its content for
  343 <= k <= 446 NOT checked — must be checked first (a known tuple beating p_k would already settle (a)).
- **Strongest known result.** 2331 <= x* <= 3159. Lower bound: VERIFIED_FINITE_RESULT (this scout, 2026-09-26,
  python/sympy over the OEIS b-file, which rests on Engelsma's exhaustive data; not independently recomputed):
  a(n) <= pi(n) for 2 <= n <= 2330. EXPERIMENTAL_OBSERVATION: the slack pi(n) - a(n) is only 1 at n = 2231..2236 and
  n = 2263, 2264, so a crossover below 3159 is not implausible.
- **Known computational range.** H(k) exact for k <= 342 (Engelsma, exhaustive, ~2005–2009 hardware); best-known upper
  bounds for all k <= 5000 (Engelsma + Polymath8, heuristic).
- **Relevant algorithms.** Max-sieve formulation rho*(x) = max over residue choices (a_p)_{p <= x} of the number of
  survivors in [1, x]; branch and bound over small primes with LP / counting upper bounds; Schinzel and Hensley–Richards
  sieves plus local "shift and re-sieve" optimisation (Polymath8); MaxSAT / CP-SAT on the residue choices;
  symmetry (reflection n -> x+1-n).
- **Likely certificate type.** (a) the tuple itself (admissibility check is trivial). (b) a branch-and-bound tree or
  DRAT proof per k (large); weaker but useful: exact rho*(x) for 2331 <= x <= x_1 extending the A023193 b-file.
- **Estimated computational cost.** (a) local search: CPU-hours per k, but competing against heavily optimised
  Polymath8 tuples; (b) likely very expensive (exhaustive range 342 -> 446, about 30% more elements, super-exponential
  growth) — UNMEASURED; a pilot reproducing Engelsma's exact values near k = 300 would calibrate it.
- **Estimated conceptual difficulty.** Low for (a); moderate–high for (b) (needs strong upper bounds for the max-sieve).
- **Obvious attack vectors.** Pull the Polymath8 tuples for 343 <= k <= 446 and tabulate best-known H(k) - p_k (cheap,
  decisive for how close (a) is); run modern local search / CP-SAT only on the k with the smallest gap;
  for (b) extend rho*(x) exactly beyond 2330 with a branch and bound using the tight slack region as a test.
- **Publication potential.** Moderate if x* is determined or lowered (a clean fact open since 1974; would be quoted in
  every discussion of the incompatibility). Extending A023193 alone: low.
- **Prior-art risk.** MEDIUM: active 2026 work on the Engelsma examples (Holt) and LLM-funsearch benchmarking of narrow
  tuples (Ellenberg–Sutherland et al. 2025); Engelsma may hold unpublished results on k in 343..446.
- **Qualitative U(P).** MEDIUM-LOW (probably LOW for (b) on 4 CPUs). Sub-target (a) is cheap to test once the Polymath8
  data are pulled, so it is worth a 1-hour check; do not invest further unless best-known gaps are within a few units.

### Candidate NT-LEHMER-DEG — extend the 2008 exhaustive Mahler-measure ranges (Lehmer's problem, degrees 56–60)

- **Exact statement.** For f in Z[x], M(f) = |a_d| prod max(1, |alpha_i|). Lehmer's problem: is
  inf{M(f) > 1} = M(L) = 1.176280818260... (L = Lehmer's degree-10 polynomial)? Finite sub-targets (all universal,
  one counterexample would be spectacular but is not expected):
  (a) prove that every primitive irreducible noncyclotomic f of degree 58 (then 60) has M(f) >= M(L)
      (known for degree <= 56);
  (b) determine the minimal measure > 1 in degree 56 (best known 1.238431627359; optimal known for even degree <= 54);
  (c) extend the complete list of primitive irreducible noncyclotomic polynomials with M < 1.3 from degree <= 44 to
      degree 46 (107 such polynomials are known in degree 46; the list is "not complete from degree 46 on").
- **Source.** M. J. Mossinghoff, G. Rhin, Q. Wu, "Minimal Mahler measures", Experiment. Math. 17 (2008), no. 4,
  https://projecteuclid.org/journals/experimental-mathematics/volume-17/issue-4/Minimal-Mahler-Measures/em/1243429958.full
  (abstract accessed 2026-09-26: minimal measure for each even degree D <= 54; all measures < 1.3 up to degree 44).
  M. J. Mossinghoff, Mahler Measure Database, https://github.com/mossinghoff/Mahler-Measure-Database (accessed
  2026-09-26; README dated July 18, 2026; SummaryReport_200.txt dated May 31, 2026, verbatim: "The counts are known to be
  complete through degree 44."; BestByDegree_200.txt, verbatim: "M is known to be optimal through degree 54.").
  Lehmer's conjecture verified for degree <= 56 attributed to Mossinghoff–Rhin–Wu (search-engine summary of the 2008
  paper; full text NOT read — must be confirmed).
- **Source date.** 2008 (computation); database re-dated 2026.
- **Area.** Algebraic / elementary number theory (Lehmer's problem, Salem numbers). Borderline for this scout's area.
- **Last confirmed open-status date.** 2026-09-26. Method: 2 web searches + raw database files (the maintainer's own
  2026 files still give degree 44 / degree 54 as the completeness frontiers, which is strong evidence that nothing
  newer is known to him). No 2024–2026 paper extending the exhaustive ranges was found.
- **Strongest known result.** Lehmer's conjecture holds in degree <= 56; minimal measures known for even degree <= 54;
  complete M < 1.3 list for degree <= 44; smallest known measure overall is still M(L).
- **Known computational range.** As above; computed with 2008 hardware.
- **Relevant algorithms.** Enumeration of reciprocal polynomials through bounds on power sums of roots (Newton
  identities) sharpened by auxiliary functions (MRW); Graeffe / root-bound filters; interval-arithmetic verification of
  M(f) for any hit; parallel tree search. Independent re-implementation of the degree-44/54 searches is the obvious
  calibration and verification step.
- **Likely certificate type.** New small measure: the polynomial (cheap to verify). Completeness: reproducible
  enumeration logs by two independent implementations (no compact certificate) — weaker verification strength.
- **Estimated computational cost.** UNKNOWN; MRW 2008 compute time not yet read. The search tree grows roughly
  exponentially in the degree; on 4 CPUs degree 58 for (a) may be out of reach. A pilot reproducing degree 40–44 of (c)
  would measure the growth rate cheaply.
- **Estimated conceptual difficulty.** Moderate (the auxiliary-function bounds are the technical core; methods exist).
- **Obvious attack vectors.** Re-implement MRW's bounded enumeration in C with modern pruning; reproduce the
  degree <= 44 counts (independent verification, itself useful); then push (c) to degree 46 and (b) to degree 56.
- **Publication potential.** Moderate-low (Experimental Math / Math. Comp. note) unless a record small measure appears.
- **Prior-art risk.** MEDIUM-LOW: small specialist community (Mossinghoff, Rhin, Wu, Flammang, Sac-Épée); the maintainer
  updated the database in 2026, so unpublished extensions are possible — ask/check before investing.
- **Qualitative U(P).** MEDIUM-LOW. Good fit on "old range, exact, reproducible", but heavy exponential enumeration,
  no compact certificate for completeness, and low probability of a striking outcome.

### Candidate NT-PPN-ZNAM — primary pseudoperfect numbers / Znám's problem beyond the 2000–2002 exhaustive range

- **Exact statement.** A squarefree N = p_1···p_r is a *primary pseudoperfect number* (PPN) if 1/N + sum 1/p_i = 1
  (equivalently p_i | N/p_i + 1 for all i together with the equality). Erdős Problem #313 asks whether there are
  infinitely many. Butske–Jaje–Mayernik (2000) proved by computation that for each r <= 8 there is exactly one PPN K_r.
  Znám's problem: k-tuples of integers > 1 with each n_i a proper divisor of (prod_{j != i} n_j) + 1; complete solution
  counts are known only for k <= 8 (2, 5, 18, 96 for k = 5..8; OEIS A075441; Brenton–Vasiliu 2002).
  Open finite targets after the May-2026 development below:
  (a) Sondow–MacMillan Conjecture 1 (first clause): there is exactly one PPN with nine prime factors (finite:
      Curtiss's bound gives K_9 < S_10, a 106-digit number);
  (b) complete list of all PPNs below an explicit bound X (e.g. 10^30), which would also fix the order of OEIS A054377;
  (c) a PPN with >= 11 prime factors, or a new "port-primitive" filling giving another 9- or 10-factor PPN;
  (d) the number a(9) of solutions of Znám's problem with k = 9 ("a few solutions are known for k = 9 and k = 10").
- **Source.** Erdős Problem #313, https://www.erdosproblems.com/313 (accessed 2026-09-26: status OPEN, "8 known
  solutions", page not updated with the 2026 example). OEIS A054377 (PPNs) and A075441 (Znám counts), accessed
  2026-09-26. J. Sondow, K. MacMillan, "Primary pseudoperfect numbers, arithmetic progressions, and the Erdős–Moser
  equation", arXiv:1812.06566 (2018), https://arxiv.org/abs/1812.06566 (full text grepped: Conjecture 1, "Anyone thinking
  of settling Conjecture 1 by computation should be aware that Curtiss's upper bound for a ninth PPN is K9 < S10, a
  106-digit number."). Han Wang, "Port fillings for primary pseudoperfect numbers", arXiv:2605.21518 (18 May 2026),
  https://arxiv.org/abs/2605.21518 (full text grepped). Wikipedia "Znám's problem" (accessed 2026-09-26).
- **Source date.** 2000/2002 (exhaustive r <= 8, k <= 8); 2018 (conjectures); May 2026 (new examples).
- **Area.** Egyptian fractions / elementary Diophantine equations.
- **Last confirmed open-status date.** 2026-09-26 for (a)–(d). Method: 2 web searches, erdosproblems page, full-text grep
  of Sondow–MacMillan and Wang. Important update found: Wang (2026) exhibits
  N9 = 5998279018951962402 = 2·3·11·17·101·157·1979·10093·16879 and N10 = N9(N9+1), disproving the "no further PPNs
  exist" clause of Sondow–MacMillan Conjecture 1 while leaving uniqueness of the 9-factor PPN open.
  VERIFIED_FINITE_RESULT (this scout, 2026-09-26, exact rational arithmetic in Python/sympy, independent of the paper's
  code): N9 is squarefree with the 9 listed prime factors, 1/N9 + sum 1/p = 1, N9 = 258 (mod 288), N9 + 1 is prime,
  N10 = 35979351189199316534587473905773572006 satisfies the PPN equation with 10 prime factors, and N10 + 1 =
  7·37·73·407221·4673051177115277785195810481 is composite (so the trivial inheritance step stops at 10 factors).
  Note N9 < K_8 = 8490421583559688410706771261086: no exhaustive search of all PPNs below ~10^19 existed before 2026.
- **Strongest known result.** Exactly one PPN for each r <= 8 (BJM 2000); at least one for r = 9 and r = 10 (Wang 2026);
  Znám counts complete for k <= 8; Cao–Jing (1998): at least 39 Znám solutions for each k >= 12.
- **Known computational range.** r <= 8 exhaustive (2000 hardware); Wang's appendix holds partial "next layer" search
  data for one port (not read in detail).
- **Relevant algorithms.** Depth-first prefix search on increasing primes with the residual-equation ("port")
  bookkeeping; last two primes from a factorisation/discriminant condition (Wang's criterion; the classical
  (c p - R)(c q - R) = R^2 + ... trick of Egyptian-fraction enumeration); ECM/SIQS (PARI/GP) for the factorisations;
  Znám congruences q | R(B/q) + 1 as pruning.
- **Likely certificate type.** Existence: the factorisation (verification is one exact rational identity). Completeness
  below X or for fixed r: search-tree log with all factorisations recorded (re-checkable, but not compact).
- **Estimated computational cost.** (b) with X ~ 10^25–10^30: plausibly CPU-days (dominated by factoring numbers of
  about twice the size of the prefix products) — UNMEASURED. (a) complete r = 9 up to the 106-digit Curtiss bound:
  requires factoring numbers far beyond feasible sizes in the worst branches — likely infeasible without new pruning.
- **Estimated conceptual difficulty.** Low for (b)/(c) searches; high for a full proof of (a).
- **Obvious attack vectors.** Re-implement BJM-style search for r = 9 restricted to prefixes whose final factorisations
  stay below ~10^80; enumerate all PPNs below 10^25 (settles the ordering question cheaply); scan Wang-type ports for
  further primitive fillings (possible r = 11 examples).
- **Publication potential.** Moderate for a complete r = 9 classification (would settle half of a published
  conjecture); low–moderate for bounded enumerations; an r >= 11 example would be a short note (Erdős #313 data point).
- **Prior-art risk.** HIGH: Erdős-problem visibility (erdosproblems.com #313, heavily browsed by AI-assisted groups
  in 2025–2026) and Wang's May-2026 paper, whose author is clearly continuing the computation (appendix on the next
  layer). Check the erdosproblems forum thread for #313 and arXiv before starting.
- **Qualitative U(P).** MEDIUM-LOW. Cheap exact certificates and a genuine recent opening, but the natural "one
  certificate" target (a 9-factor PPN) has just been taken, and complete classification is probably infeasible.

#### Addendum to NT-COVER-LADDER — sub-target (d): squarefree distinct covering with least modulus 3 (Dalton–Trifonov Problem 4)

- **Statement.** Does there exist a distinct covering system all of whose moduli are squarefree and whose least modulus is
  3 (i.e. modulus 2 is not used)? Dalton–Trifonov (JIS 2022, Section 5, text extracted): "It is not known whether there
  exists a distinct covering system with squarefree moduli and least modulus 3. Problem 4. Prove or disprove that the
  least modulus of any distinct covering system with squarefree moduli is 2." Related: Cummings–Filaseta–Trifonov,
  Acta Math. Hungar. (2024), arXiv:2211.08548 — squarefree distinct coverings have least modulus <= 118; Balister et al.
  (2022) — no odd squarefree covering. Open as of 2026-09-26 (not mentioned as solved in Klein 2025/26, HKLT May 2026,
  Zhang–Zhang Jul 2026; one targeted web search).
- **Finite reduction.** For squarefree L the best one can do is to use every divisor d >= 3 of L once, and existence is
  monotone under L | L'. So the question is a ladder of finite instances L = 2·3·5·7·11·13·17·... (and sub-products).
- **Pilot (this scout, 2026-09-26; EXPERIMENTAL_OBSERVATION, no DRAT proof kept).** Naive CNF (one residue variable per
  (d, r), sequential-counter at-most-one per modulus, one coverage clause per x mod L, translation symmetry fixed by
  r_L = 0; generator saved as `take2/SCOUTING/nt_pilots/sqfree_cover_dimacs.py L out.cnf`, solved with `cadical -t 140`): CaDiCaL reports UNSAT for L = 210 (14 moduli, sum 1/d =
  1.243) in 38.6 s, and UNKNOWN after 140 s for L = 2310 (30 moduli, sum 1/d = 1.492). Plain CDCL therefore does not
  scale; a CRT-fibre recursion (branch on the residues of the moduli divisible by the largest prime, recurse on the
  fibres) or ILP à la McNew–Setty is needed. Simpson–Zeilberger (1991), "Necessary conditions for distinct covering
  systems with square-free moduli", must be read first: it may already exclude small L.
- **U(P) for (d).** LOW-MEDIUM: very high value if a covering were found (unlikely), but no evidence yet that the ladder
  is tractable; worth a 1-day method pilot only if the fibre recursion makes L = 30030 easy.

### Candidate NT-R3-212 — exact values of r_3(N) beyond N = 211 (is r_3(212) = 43?)

- **Exact statement.** r_3(N) = maximum size of a subset of {1, ..., N} with no three-term arithmetic progression
  (OEIS A003002). Known exactly for N <= 211 with r_3(211) = 43. Since r_3(N+1) <= r_3(N) + 1, the first open decision
  problem is: does {1, ..., 212} contain a 44-element 3-AP-free set? (Existential: one set resolves it as 44;
  otherwise r_3(212) = 43 needs an exhaustive proof.) Then continue to N = 213, 214, ...
- **Source.** OEIS A003002, https://oeis.org/A003002 (accessed 2026-09-26: b-file by Fausto A. C. Cariboni for
  n = 0..211; Dybizbański (2012) for the first 120 terms). J. Dybizbański, "Sequences containing no 3-term arithmetic
  progressions", Electron. J. Combin. 19(2) (2012) P15. M. Ergezer, "Witness-split + window-cardinality refinement for
  r_3(N): architecture, empirical results, and a structural hard pocket", arXiv:2606.04016 (31 May 2026),
  https://arxiv.org/abs/2606.04016 (abstract accessed 2026-09-26: "no feasible 44-set across millions of CP-SAT
  subproblems", r_3(212) = 43 supported but NOT proven; two sub-cases "resist every tested paradigm" — CP-SAT, HiGHS,
  CDCL — under 8-hour caps).
- **Source date.** 2012 (method), b-file date not recorded (probably 2020s), May 2026 (latest attempt).
- **Area.** Additive combinatorics (Roth-type extremal problem, exact small values).
- **Last confirmed open-status date.** 2026-09-26 (OEIS entry + Ergezer's abstract; one web search).
- **Strongest known result.** r_3(N) exact for N <= 211; r_3(212) in {43, 44} with strong computational evidence for 43.
- **Known computational range.** N <= 211 (Cariboni; methods not documented in the OEIS summary).
- **Relevant algorithms.** Dybizbański-style branch and bound with window bounds (any window of length k holds at most
  r_3(k) elements); endpoint forcing (an extremal set can be assumed to contain 1 and N or be shifted); reflection
  symmetry x -> N+1-x; CP-SAT / CDCL on residual sub-cases; cube-and-conquer (march + CaDiCaL) with DRAT/LRAT.
- **Likely certificate type.** Existence: the 44-set (trivial check). Nonexistence: DRAT/LRAT proofs per sub-case plus
  a checked case split; or a verified branch-and-bound log.
- **Estimated computational cost.** Unknown; Ergezer's generic solvers were stuck on two sub-cases after 8 h each.
  A problem-specific branch and bound (Dybizbański-type, bit-parallel) may be orders of magnitude faster — needs a pilot
  reproducing r_3(N) for N ~ 150–211 to calibrate.
- **Estimated conceptual difficulty.** Low (pure exhaustive search), but engineering-heavy.
- **Obvious attack vectors.** Bit-parallel DFS with incremental forbidden-position masks and the r_3 window table as
  bounds; target Ergezer's "hard pocket" specifically with cube-and-conquer; then extend N as far as cost allows.
- **Publication potential.** LOW-MODERATE: a single new OEIS term is not a paper; a substantial extension (e.g. N up to
  ~250) with certified proofs could be an Electron. J. Combin. / Integers note.
- **Prior-art risk.** MEDIUM-HIGH: Ergezer (May 2026) is actively on N = 212; Cariboni extends such b-files routinely.
- **Qualitative U(P).** LOW-MEDIUM. Perfect fit on finiteness and certificates, but small mathematical payoff per term and
  an active competitor.

### Candidate NT-INTCPLX-2A3B — integer complexity of 2^a 3^b beyond a <= 48

- **Exact statement.** ||n|| = least number of 1's needed to write n with +, × and parentheses. Conjecture (Selfridge's
  question for 2^a; general form attributed to Arias de Reyna, restated by Altman): ||2^a 3^b|| = 2a + 3b for all
  a, b >= 0 not both 0. Universal: one counterexample (a, b) resolves it negatively. Finite sub-target: verify the
  identity for all b and all a <= A with A well beyond 48 (each fixed a is a finite computation by Altman's theory).
- **Source.** H. Altman, "Integer complexity: algorithms and computational results", Integers 18 (2018) #A45,
  arXiv:1606.03635 (v2 21 Dec 2017), https://arxiv.org/abs/1606.03635 (abstract accessed 2026-09-26, verbatim: "we use it
  to verify that ||2^k 3^l|| = 2k+3l for k <= 48 and arbitrary l ... An implementation of these algorithms in Haskell is
  available."). K. Amano, "Integer complexity and mixed binary-ternary representation", ISAAC 2022, LIPIcs 248, #29,
  https://drops.dagstuhl.de/storage/00lipics/lipics-vol248-isaac2022/LIPIcs.ISAAC.2022.29/LIPIcs.ISAAC.2022.29.pdf
  (full text grepped 2026-09-26: "Currently, no counterexamples are known. During this work, we verified that
  f(2^k) = 2k for every k <= 200" — f is a restricted complexity with f >= ||.||, so this does NOT verify ||2^k|| = 2k).
- **Source date.** 2016–2018 (verification record).
- **Area.** Integer complexity (elementary / computational number theory).
- **Last confirmed open-status date.** 2026-09-26. Method: 2 web searches; S. Konyagin, K. Oganesyan, "Upper and lower
  estimates for integer complexity", arXiv:2603.20876 (Mar/Apr 2026), https://arxiv.org/abs/2603.20876 (abstract
  accessed 2026-09-26: asymptotic almost-all bounds only, no new verification). No record beyond a <= 48 found.
- **Strongest known result.** Identity verified for a <= 48 and all b (Altman); ||n|| tabulated for all n up to about
  10^12 by Iraids et al. (2012; part II is arXiv:1409.0446 — range as recalled, NOT re-checked); asymptotic results of
  Konyagin–Oganesyan (2026).
- **Known computational range.** a <= 48 (single-machine Haskell, 2016–2017).
- **Relevant algorithms.** Altman's defect method: delta(n) = ||n|| - 3 log_3 n; the numbers of defect < r are covered by
  finitely many "low-defect polynomials", computable recursively; checking 2^a 3^b needs r ~ a(2 - 3 log_3 2) = 0.107a
  (r ~ 5.1 at a = 48, r ~ 10.7 at a = 100). Re-implementation in C/Rust with memoisation and parallel branches.
- **Likely certificate type.** The finite low-defect-polynomial cover up to defect r (a data file checkable by an
  independent program); for a counterexample, an explicit expression with fewer ones (trivially checkable).
- **Estimated computational cost.** UNMEASURED. The cover size grows quickly with r; doubling a (r from 5 to 10) might
  be infeasible or cheap depending on the growth law. Pilot: run Altman's public Haskell code for a = 20..48 and fit the
  growth (1–2 CPU-hours).
- **Estimated conceptual difficulty.** Low–moderate (the theory is done; engineering and growth rate decide).
- **Obvious attack vectors.** Port Altman's algorithm, measure the growth; if polynomial-ish, push to a = 80–100; any
  a where the verification fails would be a counterexample to a well-known conjecture (not expected).
- **Publication potential.** LOW-MODERATE (range extension note in Integers/J. Integer Seq.; a counterexample would be
  HIGH but is improbable).
- **Prior-art risk.** LOW-MEDIUM: small community (Altman, Zelinsky, Arias de Reyna, Iraids et al., Amano); no sign of
  AI-lab activity; enthusiasts may hold unpublished larger ranges.
- **Qualitative U(P).** LOW-MEDIUM. Clean universal conjecture with exact verification and an 8–10-year-old range, but
  modest value of a pure range extension and unknown scaling.

### Candidate NT-SPOOF-7 — positive odd spoof perfect numbers (Descartes-type) with seven bases

- **Exact statement.** A positive odd spoof perfect factorization is an odd integer written as prod x_i^{a_i} with odd
  integers x_i > 1 ("quasi-primes", not required to be prime) such that prod (1 + x_i + ... + x_i^{a_i}) = 2 prod x_i^{a_i}.
  Descartes (1638): 3^2·7^2·11^2·13^2·22021 (22021 = 19^2·61 treated as prime). Dittmer (2014) showed that apart from
  Descartes's example (and the degenerate factorization 1^1, since 1 + 1 = 2·1) there are none with fewer than
  seven bases. Finite target (finiteness for a fixed number of bases: BYU 2022, Corollary 4.3): classify all positive odd
  spoof perfect factorizations with exactly seven bases. Existential payoff: a second Descartes-type spoof.
- **Source.** S. J. Dittmer, "Spoof odd perfect numbers", Math. Comp. 83 (2014) 2575–2582,
  https://www.ams.org/journals/mcom/2014-83-289/S0025-5718-2013-02793-7/S0025-5718-2013-02793-7.pdf (search summary
  accessed 2026-09-26: "Descartes' number is the only spoof with less than seven quasi-prime factors"). BYU Computational
  Number Theory Group (N. Andersen et al.), "Odd, spoof perfect factorizations", J. Number Theory (2022),
  arXiv:2006.10697, https://arxiv.org/abs/2006.10697 (full text grepped 2026-09-26: signed-base classification with
  fewer than seven bases took "over 30 processor years"; "The corresponding computation for positive factorizations, as
  done in [2], takes around 13.3 hours on a single processor").
- **Source date.** 2014 (positive case, < 7 bases); 2020–2022 (signed case, < 7 bases).
- **Area.** Elementary number theory (odd perfect number heuristics; multiplicative Diophantine equations).
- **Last confirmed open-status date.** 2026-09-26. Method: 2 web searches; BYU full text; "Odd spoof multiperfect numbers"
  (arXiv:2502.16954, 2025; grepped: generalisation to k-perfect, poses a different question); H. Matthews, D. Lee,
  "Utilizing distributed computing to automate the search for spoof odd perfect numbers", NCUR 2022 abstract,
  https://ncur.secure-platform.com/a/gallery/rounds/5/details/636 (accessed 2026-09-26: BOINC project announcing a
  k >= 7 search, no results reported). No published seven-base classification found.
- **Strongest known result.** Positive case complete for <= 6 bases (Dittmer); signed case complete for <= 6 bases
  (21 primitive examples, BYU).
- **Known computational range.** <= 6 bases; positive case cost 13.3 CPU-hours (hardware of ~2013–2020).
- **Relevant algorithms.** Dittmer's abundancy / deficiency branch and bound over increasing quasi-prime bases with
  exponent choices, terminal step solved exactly (last base determined by the remaining ratio); exact rational arithmetic;
  parallel by prefix.
- **Likely certificate type.** New example: the factorization (one exact identity). Classification: search log with
  prefix enumeration (reproducible by an independent implementation; no compact certificate).
- **Estimated computational cost.** UNMEASURED. If the 6 -> 7 growth resembles typical factor-chain searches
  (x50–x500), 7 bases costs ~1–8 CPU-months: borderline on 4 CPUs. Pilot: reimplement Dittmer's search and time 5 and
  6 bases (the 6-base reference is 13.3 h).
- **Estimated conceptual difficulty.** Low–moderate (extra pruning lemmas could cut cost).
- **Obvious attack vectors.** Re-implement in C with exact rationals over 128-bit/GMP; reproduce <= 6 bases; add
  pruning from BYU's structure theory; distribute prefixes over 4 cores.
- **Publication potential.** MODERATE (Dittmer's <= 6 appeared in Math. Comp.; a 7-base classification or a new
  positive spoof would be publishable).
- **Prior-art risk.** MEDIUM: the 2022 BOINC project may have unpublished results; BYU group active on spoofs (2025).
- **Qualitative U(P).** MEDIUM-LOW. Good certificate profile and a real (small) chance of a striking example, but cost is
  unmeasured and the most natural next step was announced by others in 2022.

## Leads checked and NOT recommended (status checks recorded so they are not repeated)

| lead | status found (2026-09-26) | reason not recommended |
|---|---|---|
| Lonely runner conjecture, next case | 8 runners: M. Rosenfeld, arXiv:2509.14111 (Sep 2025); 9–10: arXiv:2511.22427 (Nov 2025); 11–13: arXiv:2604.23906 (Apr 2026); further 2026 variants (arXiv:2605.27941) | live multi-group race with fast turnover; prior-art risk very high |
| Erdős: ternary digits of 2^n (2^n, n > 8, has a digit 2 in base 3) | verified for n <= 2·3^45 ~ 5.9·10^21 (R. I. Saye, arXiv:2202.13256, 2022); erdosproblems #406 thread | range already astronomically large; counterexample not expected; extension has no publication value |
| Distinct subset sums (Erdős #1), a(11) of OEIS A276661 | a(10) = 309 settled by P. W. Dyson (Oct 2025, https://github.com/pwdyson/erdos_1, multi-month runs on several machines); upper bounds for a(11..13) by Branicky and Popov (Nov 2025 – Jan 2026) | a(11) likely ~100x the a(10) cost; enthusiasts active; Erdős #1 visibility |
| Weak Schur number WS(5) = 196 | open (lower bound Eliahou–Marín–Revuelta–Sanz 2012; Walker 1952 claim); no 2024–2026 resolution found | S(5) = 160 needed ~14 CPU-years of cube-and-conquer (Heule 2017); WS(5) likely harder; out of scope for 4 CPUs |
| Primary pseudoperfect number with 9 prime factors (existence) | FOUND by Han Wang, arXiv:2605.21518 (May 2026); independently re-verified here (see NT-PPN-ZNAM) | existence question taken; remaining sub-targets kept in NT-PPN-ZNAM |
| Covering problems Dalton–Trifonov 1 and 3 (m = 5: M >= 108, L >= 1440) | solved by J. Klein, Integers 26 (2026) #A38; m = 6 lcm, m = 7 lcm also settled (Klein; Zhang–Zhang Jul 2026) | taken; successors kept in NT-COVER-LADDER |
| Maximum Sidon set in F_2^t, t >= 11 | open per Czerwinski–Pott, arXiv:2411.12911 (text grepped: "dimensions t >= 11, the maximum size is unknown"); equivalent to optimal binary linear codes with d = 5 | belongs to coding theory (codetables.de bounds; specialist competition); hand to a coding/design scout |
| Erdős covering record: least modulus 43 | largest known least modulus still 42 (Owens 2014; restated by Agrawal et al., Integers 24A (2024)) | construction scale (thousands of congruences, huge lcm) not matched to 4 CPUs; kept only as a remark |
| Sums of three cubes (114, 390, ...), Euler's extended conjecture boundary cases, optimal Golomb rulers, Wieferich / Wall–Sun–Sun / Sierpiński / Riesel searches | not re-checked individually | run by distributed projects (Charity Engine, EulerNet, distributed.net, PrimeGrid); excluded by the scouting brief |
| Erdős–Straus 4/n, Kurepa's left factorial, Brocard n!+1 = m^2 | not re-checked individually | only range extensions of already enormous verifications; negligible publication value |

## Summary of this pass

Seven candidates were written (all provisional; no `T2-Nxx` assigned). Ranking by qualitative U(P):
1. NT-COVER-LADDER (MEDIUM; best fit to Prompt2 §22 but racing specialists; sub-target (b) L_min(8) with DRAT-certified
   nonexistence proofs is the sharpest angle; sub-target (d) squarefree least modulus 3 is a long shot).
2. NT-HL2-CROSSOVER (MEDIUM-LOW; cheap decisive first step: tabulate Polymath8 best H(k) - p_k for 343 <= k <= 446).
3. NT-SPOOF-7 (MEDIUM-LOW; needs a cost pilot reproducing Dittmer's 13.3 CPU-hour <= 6-base search).
4. NT-PPN-ZNAM (MEDIUM-LOW; the natural certificate target was just taken by Wang, May 2026).
5. NT-LEHMER-DEG (MEDIUM-LOW; 2008 range, exact, but heavy exponential enumeration).
6. NT-INTCPLX-2A3B (LOW-MEDIUM; cheap pilot with Altman's public code decides it).
7. NT-R3-212 (LOW-MEDIUM; active competitor since May 2026, small payoff per term).
No candidate in this area reached HIGH: the finite, cheap-to-verify number-theory targets that surfaced are either
under active 2025–2026 attack (coverings, r_3, lonely runner, distinct subset sums, PPNs) or have unmeasured,
possibly exponential cost (Lehmer, spoofs, integer complexity). Recommended next action for the portfolio: run the three
cheap pilots (Polymath8 table for NT-HL2-CROSSOVER; Dittmer re-implementation timing for NT-SPOOF-7; Altman code timing
for NT-INTCPLX-2A3B) and a same-day arXiv re-check before activating NT-COVER-LADDER.

Pilot artefact: `take2/SCOUTING/nt_pilots/sqfree_cover_dimacs.py` (CNF generator for NT-COVER-LADDER sub-target (d)).
