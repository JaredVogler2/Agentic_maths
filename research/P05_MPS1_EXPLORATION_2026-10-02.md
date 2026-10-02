# MPS question (1) — exploration toward an explicit construction (2026-10-02)

Scheduled run, 2026-10-02 (about 17:00–18:30 UTC). P05 side work; the frozen P05 theorem package is unchanged.
Everything here is `EXPERIMENTAL` (computational observations and a proof strategy), not a result.

**Question** (Myerson–Poon–Simpson, open problem (1)): can the minimum modulus of an IRDCS be arbitrarily large?
`research/P05_MINMOD_LOWER_BOUND_2026-09-27.md` lists an explicit all-M construction as next step 1, since it would
prove Conjecture D together with Theorem LB.

## 0. Openness re-check (web, 2026-10-02)
No answer found. The newest related paper in a quick search, Dalton–Jones (arXiv 2506.11359), is about *infinite*
distinct covering systems (no covering system with all moduli in [n, 10n]). It does not concern IRDCS of a finite
interval. Status: `OPEN_AS_FAR_AS_CHECKED_2026-10-02` (a quick search, not a full audit).

## 1. Reformulation: bounded class size suffices
Write N = n + 1. A class with h points, first point p and modulus d satisfies N = p + r + (h − 1)d with
1 ≤ p, r ≤ d (r = N − last point). So (h + 1)d ≥ N, and an IRDCS whose classes all have at most H points has
minimum modulus ≥ N/(H + 1). **So MPS (1) has a positive answer if, for some fixed H, IRDCS of arbitrarily large
length exist with every class of size ≤ H.** All least-length covers in `results/P05/minmod_lower_bound/certs/`
use only h ∈ {2, 3}.

## 2. "Extremal" classes, and a negative result for covers made only of them
A class is *extremal* if p = d (the class is the multiples of d, Z_d = {d, 2d, …}) or r = d (its mirror image,
W_d = {N − d, N − 2d, …}, residue N mod d). In the solver covers, many classes are extremal: for example, the
M = 89 cover (n = 343) contains the doubling pairs (d, 2d) for every d ∈ [121, 128] and many d ∈ [153, 159], and
mirror pairs (N − 2d, N − d).

**Observation (computational).** For every 4 ≤ n ≤ 160 there is **no** IRDCS of [1, n] made only of extremal
classes, for any minimum modulus ≥ 2 (`zw.py`, CP-SAT; `zw_scan.log`). For prime n, the point n lies in no
extremal class; for the other n, CP-SAT proves infeasibility.
A useful identity for a future proof: because x ∈ Z_d ⟺ N − x ∈ W_d, every such cover with moduli set D has
f(x) + f(N − x) = 2 for all x, where f(x) is the number of divisors of x in D.

## 3. Extremal skeleton plus a residual matching
`ext.py` asks CP-SAT for an IRDCS that maximises the number of extremal classes:

| n | M | classes | max. extremal | status | non-extremal classes |
|---|---|---|---|---|---|
| 120 | 28 | 53 | 31 | optimal | 21 pairs, 1 triple |
| 160 | 40 | 72 | 36 (bound 40) | 180 s limit | 31 pairs, 4 triples, 1 quadruple |

So about half the classes can be extremal. The non-extremal classes are almost all **pairs joining a low point
to a high point with a large modulus** (for n = 120, lows in [2, 54], highs in [60, 119], moduli 61–97;
`ext_120_28.log`).

`blocks.py` checks the least-length covers for affine runs, that is, consecutive classes with a constant step
vector. The covers are not structured this way: for M = 70..89 only 0–8 runs of length ≥ 3 occur, covering ≤ 27 of
about 150 classes. Explicit structure therefore has to be imposed; it will not be read off the solver covers.

## 4. Proof strategy suggested by §1–§3 (not carried out)
1. **Skeleton.** Fix an explicit family of extremal pairs and triples, plus a triple block, with parameters linear
   in N. Use the doubling pairs (d, 2d) for d ∈ [N/3, N/2) and the Z_d triples (d, 2d, 3d) for d ∈ (N/4, N/3]. For
   the triple block, use the queens/orthomorphism block of the 2026-09-27 note (x ↦ 2x mod t). Resolve the
   collision between 3d (d even) and the doubling pairs explicitly.
2. **Residual.** What remains is a set P of low points and a set Q of high points with |P| = |Q|. If P ⊂ [1, A],
   Q ⊂ [N − A, n] and 3A ≤ N, **every** pairing of P with Q is a valid set of IRDCS pairs (p ≤ q − p and
   N − q ≤ q − p hold automatically). Only the moduli q − p must be distinct and avoid the skeleton's moduli. This
   is a *rainbow perfect matching* problem in K_{P,Q} coloured by difference. The colouring is proper, so the
   Erdős–Spencer Latin-transversal bound (lopsided LLL) or its later versions are the natural tool. Note that the
   reverse matching (smallest p with largest q) always has strictly decreasing, hence distinct, differences, but it
   gives no control over clashes with the skeleton.
3. **Slack.** For MPS (1) the constant does not matter. Work with N ≈ C·M for a large C, which leaves room to make
   the residual sparse enough for the local lemma.

Labels: §0 `OPEN_AS_FAR_AS_CHECKED_2026-10-02`; §2 and §3 `EXPERIMENTAL` (CP-SAT, no independent
re-check); §4 `PROPOSAL`.

Artifacts: `results/P05/mps1_exploration/` (`zw.py`, `ext.py`, `blocks.py` and logs).

## 5. Addendum (scheduled run, 2026-10-02 evening): covers with every class of size 2 or 3

Everything in this section is P05 side work; the frozen P05 package is unchanged. Artifacts:
`results/P05/mps1_pairs/` (see its `README.md`).

**Why these covers.** By §1, a class with h points and modulus d has (h + 1)d ≥ N = n + 1. So in an IRDCS whose
classes all have 2 or 3 points (a *{2,3}-cover*), every modulus is ≥ N/4. Theorem LB (Lean-verified) gives a
modulus ≤ (31N + 260)/120 ≈ 0.258N + 2.2 in every IRDCS. A {2,3}-cover is therefore within about 0.008N + 2.2 of
the largest possible minimum modulus. **If {2,3}-covers exist for infinitely many n, MPS question (1) has a positive
answer, with minimum modulus ≥ (n + 1)/4.** All least-length covers in `results/P05/minmod_lower_bound/certs/`
are {2,3}-covers, but they exist only at the lengths n = L(M). The question here is which n have one.

**Lemma P (elementary; `PROOF_DRAFT`, probably folklore).** No IRDCS of [1, n] with moduli ≥ 2 has all its
classes of size 2.
*Proof.* Suppose all classes are pairs {a, b} with d = b − a. Then n is even and there are n/2 pairs. The IRDCS
conditions a ≤ d and a + 2d ≥ N give 3d ≥ N, so every d ≥ c := ⌈N/3⌉. The d are distinct, so
Σd ≥ (n/2)c + (n/2)(n/2 − 1)/2. On the other hand Σd = Σb − Σa ≤ (sum of the top n/2 points) − (sum of the
bottom n/2 points) = (n/2)². Together these give n/4 + 1/2 ≥ c ≥ (n + 1)/3, so n ≤ 2. For n = 2 the only
partition is {1, 2}, of modulus 1. ∎ (Consistent with CP-SAT, `pairs.py`, for every n tested: 10–40, 60, 80, 100.) So every IRDCS has a class
with at least 3 points, and in a {2,3}-cover triples are unavoidable.

**Computation (`EXPERIMENTAL` for the non-existence side; covers verified).**

| n | {2,3}-cover? | evidence |
|---|---|---|
| 3–10, 12–17, 20, 21, 24, 25, 28, 29, 32, 33 | no | CP-SAT, and the independent exhaustive C search `dfs23.c` (no LP, no CP-SAT) |
| 36, 40, 44, 48, 52, 56, 60, 64 | no | CP-SAT (`dfs23.c` was stopped after n = 35). n = 64 also follows from the exact proof that no IRDCS of length 64 has minimum modulus ≥ 17 (`bb_exact.py 64 17`), because ⌈65/4⌉ = 17 |
| 11, 18, 19, 22, 23, 26, 27, 30, 31, 34, 35, 37–39, 41–43, 45–47, 49–51, 53–55, 57–59, 61–63 | yes | covers in `certs/` |
| **every n with 65 ≤ n ≤ 202** | **yes** | covers in `certs/` (CP-SAT, 120–180 s per n; UNKNOWN cases 76, 80, 96, 100, 112, 132, 172, 176, 180, 188, 200 settled by 600 s reruns, `rerun_*.jsonl`) |

Every cover in `certs/` is accepted by `export_verify.py` (literal definition, 2 or 3 points per class, minimum
modulus ≥ (n + 1)/4) and by the Python and C P05 verifiers (`verifiers/p05_verify.py --min-modulus 2`,
`verifiers/p05_verify.c`). For n ≤ 63 the failures are exactly n ≡ 0 (mod 4) from 36 on, and all n ≡ 0, 1
(mod 4) up to 33. For n = 4M − 4 a {2,3}-cover has minimum modulus ≥ M, so it needs L(M) ≤ 4M − 4. This explains
n = 64 (L(17) = 65) and is consistent with the table, where 4M − L(M) ≥ 4 for every M ≥ 18.

**Conjecture C23.** For every n ≥ 65 there is an IRDCS of [1, n] all of whose classes have 2 or 3 points. In
particular, for every n ≥ 65 there is an IRDCS of [1, n] with minimum modulus ≥ (n + 1)/4, which would answer MPS
question (1) with the optimal linear rate up to the constant gap 1/4 vs 31/120.

**Attempts at an explicit family (negative, exploratory).**
* `linsearch.py`: moduli forced to an interval [⌈N/4⌉, U], and the first-point sequence a(d) made as close to
  piecewise linear as possible. At n = 101 the best found has 30 breakpoints among 45 classes (bound 5, 300 s).
* `runsearch.py`: classes in linear runs (d ± k, a ± s), k ∈ {1, 2}, |s| ≤ 3, of equal size. At n = 101 the best
  found leaves 25 of 46 classes outside every run (600 s).
* Solver covers look unstructured, as `blocks.py` already found for the least-length covers. An explicit family
  will have to be designed (for example Skolem-style nests {a, C − a}, whose moduli C − 2a are distinct, plus
  structured triple families), not read off solver output.

Labels: Lemma P `PROOF_DRAFT`; the table's "yes" entries `VERIFIED_FINITE_RESULT` (explicit covers, two verifiers
plus the export check); its "no" entries `EXPERIMENTAL` (CP-SAT, plus an exhaustive C search for n ≤ 35);
Conjecture C23 `CONJECTURE`.

## 6. Addendum (scheduled run, 2026-10-02 late): a blow-up (block) construction, reduced to a finite coarse plan

P05 side work; the frozen P05 package is unchanged. Artifacts: `results/P05/mps1_construction/`. Nothing here is
a result about MPS (1) yet; the gadget lemmas are verified computationally for many (t, K) and have short proofs.

**Idea.** Take a block size t (odd, gcd(t, 6) = 1), K blocks, N = Kt + 1; block b is [bt + 1, bt + t]. Replace each
class of a *coarse* cover on the K blocks by t fine classes, so that a coarse class with modulus c becomes t fine
classes whose moduli fill I(c) = [ct − h, ct + h], h = (t − 1)/2. Distinct coarse moduli give distinct fine moduli,
and the minimum modulus grows like t. One coarse plan that works for one K would give IRDCS of length Kt with
minimum modulus ≥ (c_min − 1/2)t for **every** admissible t, which answers MPS (1).

**Gadgets (`gadgets.py`; checked by `test_gadgets.py` for t ≤ 49, K ≤ 33, every admissible placement).**
* Pair block, Z-type: low block X, high block Y, pairs (Xt+1+j, Yt+1+((2j+1) mod t)); valid when Y ≥ 2X+1 and
  2Y − X ≥ K+1. W-type (its mirror): 2Y − X ≥ K and Y ≥ 2X+2. Moduli exactly I(Y − X).
* **Strict pair blocks** (Y ≥ 2X+2 and 2Y − X ≥ K+1): *every* pairing of the two blocks is a valid set of IRDCS
  pairs. So any bijection with distinct differences (for example the reverse-sorted one) can be used there.
* Queens triple block TQ(S, D): moduli I(D), middles = block S (via j ↦ 2j mod t), firsts = block S − D exactly;
  valid when 2D ≥ S+1, S+2D ≥ K+1, S ≥ D (and S + D ≤ K − 2 unless truncated, below).
  Reversed TR(S, D): thirds exact, firsts smeared. Queens quadruple block QQ(S, D) (moduli below K/4, which gives the
  coarse problem slack).
* **Truncation.** A gadget whose last points fall beyond Kt simply loses them: the shortened classes stay valid
  (if c > N − 1 then (a, s) satisfies s + d ≥ N). Mirror images work at the bottom.

**Obstruction found (`PROOF_DRAFT`, elementary).** No block of t triples can have firsts, middles and thirds all
equal to whole blocks: with offsets α, σ, γ (permutations of [0, t)) and α + γ = 2σ, summing squares gives
Σαγ = Σα², so α = γ by Cauchy–Schwarz and all moduli coincide. So every triple or quadruple block has one
*smeared* point set: in TQ the thirds spread over blocks S+D−1, S+D, S+D+1 as three explicit pieces lo, mid, hi
(arithmetic progressions of step 3; `chain_pieces`). The smears must be absorbed by pairs.

**Coarse planning (`coarse*.py`, CP-SAT).**
* Ignoring the smear (each triple/quad treated as exact blocks), the coarse problem is feasible for many K: with
  pairs and triples only, K = 22, 30, 34, 37, 38, 42, 45, 46, 49, 50, 53, 54, 57, 58 (≤ 60); with quadruples
  as well, every 24 ≤ K ≤ 40 except 23-type parity cases (`coarse_relax*.py`). With quadruples there is large
  moduli slack (K = 40 uses only 15 of 31 available coarse differences; `slack.py`).
* With the smear modelled exactly (piece systems for blocks and for moduli intervals; split absorbers that send a
  full block onto pieces of two blocks; reverse-sorted absorbers on strict blocks; truncation), CP-SAT proves
  infeasibility for every K ≤ 25 and for K ≤ 44 in the most restricted model, and returns UNKNOWN for larger K
  within 40–600 s. No coarse plan has been found yet.
* Diagnosis: block coverage is easy; the binding constraint is the moduli used by the absorbers. A balancing count
  shows why truncation alone cannot remove absorbers: in the high region every TQ chain end leaves free pieces of
  composition (lo, mid, hi) = (0, 1, 2) at its bottom and (2, 1, 0) at its top, and every absorber fills one of each.
  TQ chains with middles right of the centre can run off the top of [1, Kt], so each such chain needs one absorber.

**Next step.** Impose the chain structure by hand (one TQ/QQ chain right of the centre truncated at the top, its
mirror on the left, all other coarse classes strict pair blocks) and solve only the remaining pair matching, at
K ≈ 60–120 where the moduli slack exceeds the absorbers' waste. Combined with Conjecture C23 (§5), whose covers
are exactly the smear-free coarse plans, this is the most concrete route to an all-M construction found so far.

Labels: gadget lemmas `PROOF_DRAFT` (short algebraic proofs, plus exhaustive checks over the tested ranges);
coarse feasibility/infeasibility `EXPERIMENTAL` (CP-SAT only).

**Update (same run, later):** the absorber obstruction above was resolved. Runs of triple blocks are absorbed by two low blocks with two full moduli intervals (an explicit four-reversal bijection), and CP-SAT then found coarse plans for K = 45, 46, 49, 50, 53, 54, 57, 58. The resulting explicit family is Theorem M in `research/P05_MPS1_CONSTRUCTION_2026-10-02.md`.
