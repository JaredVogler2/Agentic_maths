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
