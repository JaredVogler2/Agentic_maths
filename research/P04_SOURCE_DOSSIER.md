# P04 Source Dossier — Incongruent Restricted Disjoint Covering Systems

**Prepared:** 2026-09-23  
**Purpose:** local research packet for coding environments that cannot directly reach MathOverflow/arXiv/etc.

> **Update, 2026-09-25** (`research/PRIOR_ART_AUDIT_2026-09-25.md`, a web-enabled audit of the primary sources):
> * **Q1 and Q2 are still open.** The MathOverflow answer was last edited 2026-08-17.
> * **Q1's origin.** Q1 goes back to Myerson–Poon–Simpson (2009 Open Problem (4); IWOCA 2007 Open Problem (6)).
> * **Prior art for P04.** Emanuel's 2011 PhD thesis (Macquarie University, Ch. 4) reports that an exhaustive search
>   finds no IRDCS with minhits ≥ 3 for n ≤ 105.
> * **Prior art for P05's divisible-by-3 statement.** MPS 2009 (Open Problem (3)) gives an IRDCS of length 129 with
>   every modulus divisible by 3, and Emanuel's thesis gives one of length 99.
>
> The rest of this dossier is kept as prepared on 2026-09-23.

## Exact current MathOverflow statement

Gerry Myerson defines a cover of length n as a finite collection of congruences

x ≡ a_i (mod m_i), 1 <= i <= r,

with strictly increasing distinct moduli m_1 < ... < m_r, such that every integer 1,...,n satisfies **exactly one** congruence, and every congruence is satisfied by **at least two** integers in [1,n].

The relevant questions are:

**Q1 / P04:** Does there exist some n for which such a cover exists and **every congruence is satisfied by at least three integers** of [1,n]?

**Q2 / P05:** Is it true that for **every n >= 17** there is such a cover with minimum modulus m_1 >= 3?

A third question asked whether some cover can have every modulus divisible by 4. That question is now solved and MUST NOT be treated as open.

A fourth later question concerns heft h=sum_i 1/m_i and is not the present P04 target.

## Current-status evidence as of 2026-09-23

The MathOverflow answer was edited 2026-08-17. It still states Q1 and Q2 without a solution/update. Its explicit 2026 updates concern Q3 and the later heft question, not Q1 or Q2. This is strong current evidence that P04 remains open, but agents should label the state conservatively:

OPEN_CONFIRMED_FROM_CURRENT_MATHOVERFLOW_AS_OF_2026-09-23

A final publication-quality novelty check is still mandatory before claiming resolution.

## Solved neighboring problem — Q3

On 2026-08-09 MathOverflow was updated with a positive answer to the "every modulus divisible by 4" question.

Parameters:
- n = 344
- 50 distinct moduli
- every modulus divisible by 4
- every class contains at least two interval elements

Compact modulus certificate:

4, 8, 12, 340, 16, 24, 20, 176, 84, 288,
208, 48, 200, 36, 228, 32, 120, 72, 156, 40,
240, 80, 160, 168, 132, 248, 252, 76, 164, 92,
100, 96, 108, 88, 136, 104, 112, 140, 128, 124,
116, 144, 204, 196, 148, 192, 188, 152, 180, 184

Decoding convention: read left-to-right. For each modulus m, take the least integer in [1,344] not already covered and choose its residue modulo m. The resulting classes partition [1,344] exactly.

The public construction repository explains a useful lifting method. Write

N = 4p + r + 1, 0 <= p < 86, 0 <= r < 4.

A lane congruence p ≡ a (mod d) lifts to

N ≡ 4a + r + 1 (mod 4d).

Four exact partitions of [0,85] with pairwise disjoint reduced moduli therefore lift to a cover with every modulus divisible by 4.

This solved construction is relevant methodological prior art for P04, but it does NOT solve the >=3-hits requirement.

## Formal P04 acceptance condition

Find n >= 1 and pairs (a_i,m_i), i=1..r, such that:

1. 1 <= m_1 < m_2 < ... < m_r (distinct moduli).
2. Residues may be normalized to 0 <= a_i < m_i.
3. For every x in {1,...,n}, exactly one i satisfies x ≡ a_i mod m_i.
4. For every i, |{x in [1,n] : x ≡ a_i mod m_i}| >= 3.

Because a residue class must hit [1,n] at least three times, its modulus obeys a finite bound for fixed n. If the first hit is t in [1,m], then t, t+m, t+2m <= n, hence m <= (n-t)/2 < n/2. This is a useful finite-domain reduction, not a global bound on n.

## Exact-cover formulation

For fixed n create a candidate block for each normalized pair (a,m) whose intersection

S(a,m) = {x in [1,n] : x ≡ a mod m}

has cardinality >= 3.

Binary decision y_(a,m) indicates selection.

Constraints:
- for each x in [1,n]: sum_{(a,m): x in S(a,m)} y_(a,m) = 1
- for each modulus m: sum_a y_(a,m) <= 1

This is a 0/1 exact-cover / set-partitioning problem with a partition-matroid-style all-different-modulus constraint.

## Immediate mathematical deductions useful to solvers

If selected class i contains k_i interval points, then:
- k_i >= 3;
- sum_i k_i = n;
- therefore r <= floor(n/3).

For normalized class (a,m), count hits exactly before constructing the model. Classes producing identical subsets of [n] are equivalent for coverage but NOT necessarily equivalent for the distinct-modulus constraint; canonicalization must preserve modulus identity.

The density/heft quantity h=sum_i 1/m_i is not exactly 1 for a finite interval, because endpoint effects matter. It may nevertheless supply pruning inequalities when combined with exact hit counts. Do not impose h=1.

## Recommended attack order

1. Write a definition-only verifier independent of OR-Tools.
2. Exhaustively reproduce small known ordinary covers from the 2009 theory or trusted examples.
3. Build CP-SAT set-partitioning model for fixed n.
4. Build a second solver using Algorithm X/DLX plus explicit modulus-group branching.
5. Sweep n with checkpointing and record UNSAT/SAT/UNKNOWN separately.
6. Extract unsat cores / structural patterns where possible.
7. Develop recursive/lane constructions inspired by the Q3 solution, but enforce >=3 hits.
8. If a candidate is found, verify using two independent implementations and run a fresh novelty search before any claim.

## Primary references

1. Gerry Myerson contribution, "Open problems which might benefit from computational experiments," MathOverflow. Current page observed 2026-09-23; answer edited 2026-08-17.
   https://mathoverflow.net/questions/462981/open-problems-which-might-benefit-from-computational-experiments

2. G. Myerson, J. Poon, J. Simpson, "Incongruent restricted disjoint covering systems," Discrete Mathematics 309 (2009), 4428–4434. DOI: 10.1016/j.disc.2009.02.002.

3. Public Q3 construction/certificate:
   https://github.com/Aperturesurvivor/irdcs-divisible-by-4

## Provenance warning

This file is a research aid compiled from current public sources. It intentionally paraphrases rather than reproducing copyrighted papers. Consult primary publications before writing a paper. The exact MathOverflow definitions/questions above are short factual mathematical statements needed to disambiguate the task.
