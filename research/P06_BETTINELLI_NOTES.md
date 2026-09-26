# P06: Bettinelli's (n,2) Gog–Magog bijection — reproduction, exhaustive check, structure, and the third diagonal

2026-09-26, branch `claude/optimistic-babbage-asvdof`. This is the Bettinelli-reproduction worker of the P06 foundation
stage (resumed at 12:25 UTC after a usage-limit kill). Files owned: `src/p06/bettinelli.py`,
`tests/p06/test_bettinelli.py`, `results/P06/bettinelli/`, this note. Result labels are those of
`prompts/00_VERIFICATION_PROTOCOL.md`.

**Nothing here is a new bijection, and nothing is claimed as novel.** The map is Bettinelli's. The reformulations of
§4, the statistics formula of §5 and the k = 3 tests of §7 are elementary rewritings of, or experiments on, his map.
We have not seen them written down, but we did not search for them specifically and make no novelty claim.

⟪VERIFICATION-SUMMARY⟫

## 0. Summary

| # | statement | label |
|---|---|---|
| 1 | Φ_n (Magog → Gog) and Ψ_n (Gog → Magog) implemented literally from arXiv:1512.03305v2 (= SLC 75, B75e), with the erratum reading of Ψ_n's third case | reproduction |
| 2 | Φ_n and Ψ_n are mutually inverse bijections Magog(n,2) ↔ Gog(n,2) for every 3 ≤ n ≤ ⟪NMAX⟫ (§3) | VERIFIED_FINITE_RESULT |
| 3 | `p06-gogmagog-bijection-v1` certificates for n = 3..10 are accepted by the Python checker (hooks in both orders, set enumeration) and by `verifiers/p06` (plain, and `--reference bettinelli`); the two map digests agree | VERIFIED_FINITE_RESULT |
| 4 | Synthesis agent R2's independent frame-F1 implementation gives the same map, object by object, for n = 3..9, on both sides | VERIFIED_FINITE_RESULT |
| 5 | Bettinelli's §6 extension to (ℓ,n,2) has a gap for ℓ ≥ 1 (Ψ's k can be the maximum of an empty set); the repair k := 1 makes it a bijection | PROOF_DRAFT; VERIFIED_FINITE_RESULT for ℓ ≤ 3, n ≤ 7 |
| 6 | **One box move.** With one virtual cell on each side, the three cases collapse into a single rule Φ = C_κ, Ψ = D_κ′ (§4.1) | PROOF_DRAFT; checked exhaustively (§4.6) |
| 7 | **Local moves.** Φ = (crossed identity) followed by n − κ elementary moves ρ_{n−1}, …, ρ_κ, each acting on three cells of the two diagonals; Ψ likewise with moves σ_j (§4.2) | PROOF_DRAFT; checked exhaustively |
| 8 | **Slide until valid.** Φ(M) is the candidate C_j(M) with the largest j that is a Gog trapezoid; Ψ likewise (§4.3) | PROOF_DRAFT; checked exhaustively |
| 9 | Φ preserves no statistic of a 33-statistic library except κ. It moves Krattenthaler's statistics exactly as the k = 1 identity does, up to one-sided corrections: (s,t)(Φ(M)) = (t′ − δ, s′ + ε) with explicit δ ∈ {0,1}, ε ≥ 0, δε = 0 (§5) | PROOF_DRAFT; VERIFIED_FINITE_RESULT n ≤ 9 |
| 10 | Interaction with (n,1): Φ is "crossed" (Magog row 1 → Gog column 2); the two extreme Krattenthaler fibres are exchanged (§6) | PROOF_DRAFT / VERIFIED_FINITE_RESULT n ≤ 9 |
| 11 | **Third diagonal.** Two natural generalisations are impossible: (A) any composition of k = 2 box moves along a reversal route, with any pivots and any selection rule (fails already at n = 4); (B) "crossed identity except near the right end", unless the end window has at least 4 columns ⟪WINDOW⟫ (§7) | VERIFIED_FINITE_RESULT (finite statements); the reading is EXPERIMENTAL_SIGNAL |

## 1. Source, coordinates, erratum, and a gap in Section 6

**Source.** J. Bettinelli, *A simple explicit bijection between (n,2)-Gog and Magog trapezoids*, Sém. Lothar. Combin.
75 (2016), Art. B75e = arXiv:1512.03305v2. PDF SHA-256 `804e08b2e7054a70bbcb392985add0db02ba81779c44a17351cd91d64c4f93c4`
(read in full; the same file as the phase-1 copy). The SLC TeX source `s75bettin.tex` was also read: its §4 and §6 have
the same wording as the arXiv PDF, including the two points below. Sections used: Definitions 1–2, Φ_n (§3), Ψ_n
(§4), Theorem 1 (§5), the (ℓ,n,2) extension (§6), Figures 1–3 (all tested).

**Coordinates.** All indices are 1-based.

| | Bettinelli (Defs 1–2) | canonical, `src/p06/gogmagog.py` | frame F1 (`research/P06_TECHNIQUES.md` §1) |
|---|---|---|---|
| Magog | m₁ = (m_{1,1},…,m_{1,n−1}), m₂ = (m_{2,1},…,m_{2,n}); rows weakly increasing; m_{1,j} ≤ m_{2,j} ≤ j (j < n), m_{2,n} ≤ n | row c₁ = m₂, row c₂ = m₁ | a = m₂ (length n), b = m₁ (length n−1) |
| Gog | g₁ = (g_{1,1},…,g_{1,n}), g₂ = (g_{2,1},…,g_{2,n−1}); rows weakly increasing; g_{1,j} < g_{2,j} < j+2; g_{1,j+1} ≤ g_{2,j} | column 1 of d = g₁, column 2 of d = g₂ | x = g₁ (length n), y = g₂ − 1 (length n−1) |

In F1 all four lines are "ballot" sequences, weakly increasing with 1 ≤ z_s ≤ s. A Magog is a pair with b under a
(b_s ≤ a_s). A Gog is a pair with x under y and no jump (x_s ≤ y_s and x_{s+1} ≤ y_s + 1). Bettinelli's Magog rows are
the canonical rows in the opposite order, and his Gog rows are the canonical columns; the tests check the dictionary
against both validators on a brute-force grid (n = 3, 4) and as set equalities (n ≤ 7).

**Erratum (known; also in `research/P06_FROZEN_STATEMENT.md` §5 and `verifiers/P06_VERIFIERS.md`).** The third case of
Ψ_n is printed "k = n−1 and m_{1,n} = m_{2,n−1}". It must read **g_{1,n} = g_{2,n−1}**, the complement of the second
case g_{1,n} < g_{2,n−1} (Def. 2 (iii) at j = n−1 gives g_{1,n} ≤ g_{2,n−1}). The printed condition names an entry
m_{1,n} that does not exist.

**Gap in §6 (ℓ ≥ 1).** §6 says that Φ_n and Ψ_n "can be extended without any differences in the construction" to
Krattenthaler's (ℓ,n,2) trapezoids (bounds j + ℓ and j + 2 + ℓ), and that "the proofs can be copied almost verbatim".
The proof that Ψ's k is well defined uses g_{2,1} = 2 ≤ g_{1,3} + 1, which holds only for ℓ = 0. For ℓ ≥ 1 a Magog
can have a bug at j = 1 (m_{1,2} > m_{2,1} + 1). Φ then uses k = 1, and the set {j ∈ [2, n−1] : g_{2,j−1} ≤ g_{1,j+1} + 1}
of Ψ is empty for the image. Smallest example (ℓ = 1, n = 3): M = (m₁, m₂) = ((1,3), (1,3,3)) has its only bug at 1;
Φ(M) = ((1,1,1), (3,3)), and the set is empty. **Repair:** take k := 1 when the set is empty, i.e. let j = 1 always
belong to the set (with a vacuous condition). Proof that the repaired maps are mutually inverse (PROOF_DRAFT; it adds
the case k = 1 to Bettinelli's §5):
* if 1 is the first bug of M, then C₁(M) (formula of case 1 with k = 1) is a Gog by Bettinelli's §3 argument, and no
  j ≥ 2 is in the set for C₁(M): the condition reads m_{2,j} ≤ m_{1,j} − 1, false since m_{1,j} ≤ m_{2,j} (for j = n the
  virtual form of §4.1 reads m_{2,n} ≤ m_{1,n−1} − 2, also false);
* if the set is empty for G, then D₁(G) = ((g_{1,1}, g_{1,3}+2, …, g_{1,n}+2), (g_{1,2}, g_{2,1}, …, g_{2,n−1})) is a Magog:
  the emptiness at j gives g_{1,j+1} + 2 ≤ g_{2,j−1}, i.e. m_{1,j} ≤ m_{2,j}; emptiness at j = 2 gives
  g_{1,2} ≤ g_{1,3} < g_{2,1} − 1 ≤ ℓ + 1, the bound for m_{2,1}; and 1 is a bug of D₁(G) because
  m_{1,2} = g_{1,3} + 2 > g_{1,2} + 1 = m_{2,1} + 1. So Φ(D₁(G)) = C₁(D₁(G)) = G.

For ℓ = 0 the repair is invisible (1 is never a bug). For ℓ = 1 the repaired map is literally the ℓ = 0 map at n + 1,
conjugated by the identification (1,n,2) = (0,n+1,2) (prepend a column of 1s to the Magog and the column (1,2) to the
Gog); this is tested for n ≤ 6. `ell` in `bettinelli.py` checks the repaired maps exhaustively for ℓ ≤ 3, n ≤ 7
(§3.5), and counts how often the literal Ψ is undefined: exactly the images of Magogs whose first bug is 1.

## 2. The maps (as in the paper)

A **bug** of a Magog M is j ∈ [1, n−2] with m_{1,j+1} > m_{2,j} + 1 (in F1: b_{j+1} > a_j + 1, a failure of the Gog
no-jump condition for the crossed pair). Φ_n(M) = G:

| case | condition | g₂ | g₁ |
|---|---|---|---|
| 1 | M has a bug; k = the smallest bug | m_{2,1}+1, …, m_{2,k−1}+1, m_{2,k+1}, …, m_{2,n} | m_{1,1}, …, m_{1,k}, **m_{2,k}**, m_{1,k+1}−2, …, m_{1,n−1}−2 |
| 2 | no bug, m_{2,n−1} < m_{2,n} | m_{2,1}+1, …, m_{2,n−2}+1, m_{2,n} | m_{1,1}, …, m_{1,n−1}, **m_{2,n−1}** |
| 3 | no bug, m_{2,n−1} = m_{2,n} | m_{2,1}+1, …, m_{2,n−1}+1 | m_{1,1}, …, m_{1,n−1}, **m_{2,n}+1** |

Ψ_n(G) = M, with k := max{j ∈ [2, n−1] : g_{2,j−1} ≤ g_{1,j+1} + 1} (defined for ℓ = 0 because j = 2 qualifies):

| case | condition | m₂ | m₁ |
|---|---|---|---|
| 1 | k ≤ n−2 | g_{2,1}−1, …, g_{2,k−1}−1, **g_{1,k+1}**, g_{2,k}, …, g_{2,n−1} | g_{1,1}, …, g_{1,k}, g_{1,k+2}+2, …, g_{1,n}+2 |
| 2 | k = n−1, g_{1,n} < g_{2,n−1} | g_{2,1}−1, …, g_{2,n−2}−1, **g_{1,n}**, g_{2,n−1} | g_{1,1}, …, g_{1,n−1} |
| 3 | k = n−1, g_{1,n} = g_{2,n−1} (erratum) | g_{2,1}−1, …, g_{2,n−1}−1, **g_{1,n}−1** | g_{1,1}, …, g_{1,n−1} |

In canonical coordinates read m₂ = c₁, m₁ = c₂, g₁ = (d_{1,1}, …, d_{n,1}), g₂ = (d_{1,2}, …, d_{n−1,2}).
`phi_bet`/`psi_bet` implement the tables line by line; `phi`/`psi` wrap them in canonical coordinates, and the
certificate hooks are `cert_forward = Ψ_n` (direction gog→magog) and `cert_inverse = Φ_n`.

**Case sizes** (Magog side = Gog side, from the streaming runs of §3.3):

| n | #(n,2) | case 1 | case 2 | case 3 |
|---|---|---|---|---|
⟪CASE-TABLE⟫

Case 2 is about half of all objects for every n; case 1 grows slowly (0 % at n = 3, 27 % at n = 12). The first-bug
position κ = 2 occurs exactly #(n−2,2) times: a bug at 2 forces m₁ = (1,1,3,…) and m₂ = (1,1,3,…), and deleting the
first two columns and subtracting 2 is a bijection onto Magog(n−2,2).

⟪SECTION-3⟫

## 4. Structure: one box move, local moves on the two diagonals, and "slide until valid"

### 4.1 One box move with virtual cells (R1)

Add one **virtual cell** on each side:

    Magog:  m_{1,n} := m_{2,n} + 1        Gog:  g_{1,n+1} := g_{1,n} − 1.

For a pivot j ∈ [1, n] define two maps on integer arrays of the Magog and Gog shapes:

    C_j(M):  g₂ = (m_{2,1}+1, …, m_{2,j−1}+1, m_{2,j+1}, …, m_{2,n})
             g₁ = (m_{1,1}, …, m_{1,j}, m_{2,j}, m_{1,j+1}−2, …, m_{1,n−1}−2)
    D_j(G):  m₂ = (g_{2,1}−1, …, g_{2,j−1}−1, g_{1,j+1}, g_{2,j}, …, g_{2,n−1})
             m₁ = (g_{1,1}, …, g_{1,j}, g_{1,j+2}+2, …, g_{1,n}+2),

read with the virtual cells and truncated to the real shape (for j = n, C_n gives g₁ = (m₁, m_{1,n}) = (m₁, m_{2,n}+1)
and D_n gives m₂ = (g₂ − 1, g_{1,n} − 1)). Define

    κ(M)  := min({ j ∈ [1, n−1] : m_{1,j+1} > m_{2,j} + 1 } ∪ {n})      (virtual cell used at j = n−1)
    κ′(G) := max{ j ∈ [2, n] : g_{2,j−1} ≤ g_{1,j+1} + 1 }                (virtual cell used at j = n).

At j = n−1 the bug condition with the virtual cell reads m_{2,n} > m_{2,n−1}: a **virtual bug**. At j = n the Ψ
condition with the virtual cell reads g_{2,n−1} ≤ g_{1,n}, i.e. g_{1,n} = g_{2,n−1}. Therefore

    Φ_n = C_κ,   Ψ_n = D_κ′,   case 1 ⇔ κ ≤ n−2,  case 2 ⇔ κ = n−1,  case 3 ⇔ κ = n,

on both sides (the Gog cases are read from κ′ in the same way). Each C_j is a **coordinate permutation followed by a
translation** of Z^{2n−1}, and D_j ∘ C_j = id, C_j ∘ D_j = id for every j, as maps of integer arrays (direct
substitution). So Φ_n is a piecewise-translation bijection with the n pieces {κ = j}, and Bettinelli's theorem is the
statement that the pivots correspond: κ′(C_κ(M)) = κ(M), κ(D_κ′(G)) = κ′(G), plus validity of the images.
Immediate consequence: the total size changes by a constant on each piece,

    |Φ_n(M)| = |M| + 3κ − 2n + 1  (κ ≤ n−1),     |Φ_n(M)| = |M| + n  (κ = n),

where |·| is the sum of all entries (`size_shift_check`, n ≤ 9).

### 4.2 Local moves on the two diagonals (R2)

The **crossed identity** X(M) is C_n(M) with the virtual cell kept as an extra, (n+1)-st, entry of g₁:

    X(M):  g₁ = (m_{1,1}, …, m_{1,n−1}, m_{2,n}+1, m_{2,n}),   g₂ = (m_{2,1}+1, …, m_{2,n−1}+1).

It puts Magog row 1 (shifted by +1) into Gog column 2 and Magog row 2 into Gog column 1. The **elementary move** ρ_j
(1 ≤ j ≤ n−1) changes three cells:

    ρ_j:  (g_{1,j+1}, g_{1,j+2}, g_{2,j})  ←  (g_{2,j} − 1,  g_{1,j+1} − 2,  g_{1,j+2}).

In canonical coordinates it acts on d_{j,2}, d_{j+1,1}, d_{j+2,1}: a cell of column 2 and the two cells of column 1 below
it, which form a path of length 2 along the interlacing edges of the monotone triangle:
(d_{j+1,1}, d_{j+2,1}, d_{j,2}) ← (d_{j,2} − 1, d_{j+1,1} − 2, d_{j+2,1}). On the extended arrays, C_j = ρ_j(C_{j+1})
for 1 ≤ j ≤ n−1 (direct substitution), hence

    Φ_n(M) = trunc( ρ_κ ∘ ρ_{κ+1} ∘ ⋯ ∘ ρ_{n−1} ∘ X(M) ):   exactly n − κ moves,

zero in case 3, one in case 2, at least two in case 1. **Reading.** In C_{j+1} the "pivot slot" g_{1,j+2} holds the
pivot m_{2,j+1}. The heads (g₁ at positions ≤ j+1, g₂ at positions ≤ j) are in crossed-identity form (m_{1,i} and
m_{2,i} + 1), and the tails (g₁ at positions ≥ j+3, g₂ at positions ≥ j+1) are the Magog tails slid past each other:
g_{1,i} = m_{1,i−1} − 2 (one step right) and g_{2,i} = m_{2,i+1} (one step left). The move ρ_j sends the pivot up to
the first position of the g₂ tail, brings the last g₂-head entry m_{2,j} + 1 down into the slot with −1 (the new
pivot m_{2,j}, now at position j+1), and pushes the last g₁-head entry m_{1,j+1} into the g₁ tail with −2. So the
slot walks left one column per move. It starts at position n+1 (in X, the pivot is m_{2,n} and the g₁ head ends with
the virtual cell m_{1,n} = m_{2,n} + 1) and stops at κ + 1. The entry left at position n+1 is dropped by `trunc`; it
is m_{2,n} − 1 (κ ≤ n−1) or m_{2,n} (κ = n), which the remaining cells determine (g_{2,n−1} = m_{2,n}, resp.
g_{1,n} = m_{2,n} + 1).

The inverse has the same shape. Y(G) := D_n(G) with the extra entry kept: m₁ = (g_{1,1}, …, g_{1,n}) (length n),
m₂ = (g_{2,1}−1, …, g_{2,n−1}−1, g_{1,n}−1). With

    σ_j:  (m_{2,j}, m_{2,j+1}, m_{1,j+1})  ←  (m_{1,j+1},  m_{2,j} + 1,  m_{2,j+1} + 2),

D_j = σ_j(D_{j+1}) and Ψ_n = trunc(σ_κ′ ∘ ⋯ ∘ σ_{n−1} ∘ Y). Both directions apply their moves from right to left;
Ψ∘Φ = id is not "undo the moves in reverse order" but the correspondence of the stopping points κ, κ′. In canonical
coordinates σ_j acts on (c_{1,j}, c_{1,j+1}, c_{2,j+1}).

**Traces** (Bettinelli coordinates; g₁ shown with its extra (n+1)-st entry, the final one is dropped):

* n = 4, M = (m₁; m₂) = (1 1 3; 1 1 3 3), bugs {2}, κ = 2 (row 13 of §8):
  X: g₁ = 1 1 3 4 3, g₂ = 2 2 4 → ρ₃: g₁ = 1 1 3 3 2, g₂ = 2 2 3 (not a Gog) → ρ₂: g₁ = 1 1 1 1 2, g₂ = 2 3 3 (a Gog).
  Φ₄(M) = (1 1 1 1; 2 3 3), canonical 1 2 / 1 3 / 1 3 / 1.
* n = 4, M = (1 1 1; 1 1 1 2), κ = 3 (virtual bug, case 2): X: g₁ = 1 1 1 3 2, g₂ = 2 2 2 → ρ₃: g₁ = 1 1 1 1 1, g₂ = 2 2 2.
* n = 4, M = (1 1 1; 1 1 1 1), κ = 4 (case 3): Φ₄(M) = X(M) truncated = (1 1 1 2; 2 2 2).
* Bettinelli's Figure 2, first line (n = 8, κ = 3): M = (1 1 2 4 4 6 7; 1 2 2 4 4 6 7 7).
  X: g₁ = 1 1 2 4 4 6 7 8 7, g₂ = 2 3 3 5 5 7 8;
  ρ₇: g₁ = 1 1 2 4 4 6 7 7 6, g₂ = 2 3 3 5 5 7 7;
  ρ₆: g₁ = 1 1 2 4 4 6 6 5 6, g₂ = 2 3 3 5 5 7 7;
  ρ₅: g₁ = 1 1 2 4 4 4 4 5 6, g₂ = 2 3 3 5 6 7 7;
  ρ₄: g₁ = 1 1 2 4 4 2 4 5 6, g₂ = 2 3 3 4 6 7 7;
  ρ₃: g₁ = 1 1 2 2 2 2 4 5 6, g₂ = 2 3 4 4 6 7 7 — the paper's G = (1 1 2 2 2 2 4 5; 2 3 4 4 6 7 7).
  Only the last configuration is a Gog.

### 4.3 Slide until valid (R3)

    Φ_n(M) = C_{j*}(M),  j* = max{ j ∈ [1, n] : C_j(M) ∈ Gog(n,2) },
    Ψ_n(G) = D_{j*}(G),  j* = max{ j ∈ [1, n] : D_j(G) ∈ Magog(n,2) }.

So Φ_n is: start from the crossed identity and apply ρ_{n−1}, ρ_{n−2}, … until the configuration first becomes a Gog
trapezoid; Ψ_n likewise with σ. The rule is "largest" and not "smallest" valid pivot. For κ ≤ n−1, C_κ(M) is the only
valid candidate. For κ = n, C_{n−1}(M) is valid as well exactly when c_{1,n−2} < c_{1,n−1} and c_{2,n−1} < c_{1,n−1};
this happens for 1, 6, 38, 271, 2143, 18416 Magogs (n = 3..8). The same numbers of Gogs have two valid D_j (j = n−1, n),
and C_{n−1} maps the first set onto the second (checked n ≤ 8).

### 4.4 Proofs (PROOF_DRAFT)

* **R1** is substitution: the virtual cells turn the case-2 formulas into the case-1 formulas with k = n−1, and the
  case-3 formulas into the case-1 formulas with k = n (whose tails are empty); likewise for Ψ. D_j∘C_j = id is checked
  entry by entry; e.g. the new m_{2,j} is g_{1,j+1} = m_{2,j}, and the new m_{1,i} (i > j) is g_{1,i+1} + 2 = m_{1,i}.
* **R2** is substitution in the extended arrays: in C_{j+1} the three cells hold (g_{1,j+1}, g_{1,j+2}, g_{2,j}) =
  (m_{1,j+1}, m_{2,j+1}, m_{2,j}+1); after ρ_j they hold (m_{2,j}, m_{1,j+1}−2, m_{2,j+1}), which are the entries of C_j
  at these positions, and all other cells agree. The same computation for σ_j and D_j.
* **R3.** (a) C_j(M) is not a Gog for j > κ: if κ ≤ n−2, the head of C_j contains d_{κ+1,1} = m_{1,κ+1} and
  d_{κ,2} = m_{2,κ}+1, which violate g_{1,κ+1} ≤ g_{2,κ} because κ is a bug; if κ = n−1 and j = n, then
  g_{1,n} = m_{2,n} + 1 > m_{2,n−1} + 1 = g_{2,n−1}. (b) C_j(M) is not a Gog for j < κ, j ≤ n−2: the column-1 entries
  g_{1,j+1} = m_{2,j} and g_{1,j+2} = m_{1,j+1} − 2 are in order only if j is a bug. (c) C_κ(M) is a Gog (Bettinelli
  §3). So the valid pivots are {κ}, plus n−1 when κ = n. For Ψ: D_j(G) valid forces g_{2,j−1} − 1 ≤ g_{1,j+1} (row m₂
  in order at position j, j ≥ 2), i.e. j is in the set of κ′; and for j ≤ n−2 the conditions m_{1,i} ≤ m_{2,i}
  (i > j) force that no i ∈ (j, n] is in that set, i.e. j = κ′ (for i = n: g_{1,n} = g_{2,n−1} would give
  m_{1,n−1} = g_{1,n} + 2 > g_{2,n−2} = m_{2,n−1}). D_n valid forces g_{1,n} ≥ g_{2,n−1}, i.e. κ′ = n. Hence
  max{j : D_j valid} ≤ κ′, with equality by Bettinelli §4.
* **Size shift.** C_j adds 1 to j−1 entries (the g₂ head) and subtracts 2 from n−1−j entries (the g₁ tail) and moves
  everything else unchanged; C_n adds 1 to n−1 entries and replaces nothing but uses m_{1,n} = m_{2,n} + 1.

### 4.5 What the local-move form says about the obstruction

Every move ρ_j involves two adjacent positions of **both** diagonals, and the stopping rule (§4.3) only looks at the
two diagonals. For k = 3 the Gog cell d_{j,2} that ρ_j rewrites is also bounded by the column-3 cell above it,
d_{j,2} ≤ d_{j−1,3} (Z96 condition (iii); in F1, y_j ≤ z_{j−1} + 1), and on the Magog side the rows below the pair are
bounded by it. So a ρ-move on columns 1–2 can break the relation with column 3; this is Bettinelli's remark "whenever a
third row is present, we cannot slide the boxes of two consecutive rows without breaking the rules" in local form.
§7 makes it quantitative.

### 4.6 Machine checks of R1–R3

⟪STRUCTURE-CHECKS⟫

## 5. Statistics

Notation (research/P06_FROZEN_STATEMENT.md §4.2–4.3, m = 0), in F1 (a, b = Magog rows 1, 2; x, y = Gog column 1 and
column 2 − 1):
* Gog: **s** = #{i : d_{i,2} = i+1} = #{j : y_j = j} (maxima of the last column), **t** = #{i : d_{i,1} = 1} = #{j : x_j = 1};
* Magog: **s′** = #{j : c_{2,j} = 1} = #{j : b_j = 1} (minima of the last row), **t′** = #{j : c_{1,j} = j} = #{j : a_j = j};
* BC: **β_G** = n + 1 − d_{n,1} = n + 1 − x_n, **β** = 1 + (a_n − a_{n−1}) + (b_{n−1} − b_{n−2}).

### 5.1 Library search (`stats`)

For every pair (f on Magog, g on Gog) from a library of 16 + 17 statistics (per F1 line: last entry, sum, area
Σ(j − z_j), number of 1s, number of maxima z_j = j, distinct values, ascents, ascents by ≥ 2, first and last ascent,
final run length, gap j − z_j at the end; plus touch points #{b_j = a_j} (Magog) or #{x_j = y_j} (Gog), osculations
#{x_{j+1} = y_j + 1} (Gog), kisses #{b_{j+1} = a_j + 1} (Magog), number of bugs, κ, total size, (s′,t′), (s,t), β, β_G)
we tested g(Φ(M)) = f(M) and g(Φ(M)) − f(M) = const over all M, for n = 4..8 (`analysis/stats_n4-8.json`).

* **Preserved:** only κ ↦ κ, which is the construction itself (§4.1). No constant shift holds for all n.
* **Equidistributed but not preserved** (for every n = 5..8): s′ ~ s; t′ ~ t ~ β ~ β_G (one common marginal, as the
  frozen statement §7.3 found for k = 3); #touch points (Magog) ~ s; the end gap n − a_n (Magog) ~ #osculations
  (Gog). The joint (s′,t′) on Magog equals the joint (s,t) on Gog for every n = 4..8 (Krattenthaler / MRR 7′,
  consistent with the frozen statement), but not (t,s): the joint law is not symmetric (s ≤ n−1 < n = max t).
  EXPERIMENTAL_SIGNAL; no proofs attempted.

### 5.2 Krattenthaler's statistics: Φ moves them like the k = 1 identity

For k = 1 the canonical bijection is the identity Magog(n,1) = Gog(n,1), and it gives (s,t) = (t′,s′)
(frozen statement §5). **Claim (PROOF_DRAFT; `kr_transfer_formula`, exhaustive for n ≤ 9, no violation):**

    (s, t)(Φ_n(M)) = (t′ − δ, s′ + ε),   δ ∈ {0,1},  ε ≥ 0,  δ·ε = 0,

    κ ≤ n−2 (case 1):  δ = 0,                  ε = [a_κ = 1] + #{κ < i ≤ n−1 : b_i = 3}
    κ = n−1 (case 2):  δ = [a_{n−1} = n−1],     ε = [a_{n−1} = 1]
    κ = n   (case 3):  δ = 0,                  ε = 0.

*Proof.* By §4.1 in F1, for κ ≤ n−1: y = (a_1, …, a_{κ−1}, a_{κ+1} − 1, …, a_n − 1) and
x = (b_1, …, b_κ, a_κ, b_{κ+1} − 2, …, b_{n−1} − 2); for κ = n: y = (a_1, …, a_{n−1}), x = (b, a_n + 1).
*s:* y_j = j iff a_j = j (j < κ) or a_{j+1} = j + 1 (j ≥ κ), so s = t′ − [a_κ = κ]. At a real bug κ ≤ n−2,
a_κ ≤ b_{κ+1} − 2 ≤ κ − 1, so the bracket is 0; at κ = n−1 it is [a_{n−1} = n−1]; at κ = n, a_n = a_{n−1} ≤ n − 1 and
s = t′. *t:* at a real bug b_{κ+1} ≥ a_κ + 2 ≥ 3, so every 1 of b lies in b_1, …, b_κ, and the other 1s of x are
x_{κ+1} = a_κ and the tail entries b_i − 2 = 1; at κ = n−1 there is no tail; at κ = n the new entry a_n + 1 ≥ 2.
*δε = 0:* δ = 1 needs a_{n−1} = n−1 ≥ 2, while ε = 1 at κ = n−1 needs a_{n−1} = 1. ∎

Moreover **#{δ = 1} = #Gog(n−1,2)** (proof: Φ maps {δ = 1} onto {G : d_{n,1} = n−1, d_{n−1,2} = n}, the Gogs with
κ′ = n−1 whose last two cells are at their maxima, and deleting those two cells is a bijection onto Gog(n−1,2)).

| n | #(n,2) | exact swap (δ = ε = 0) | δ = 1 (= #(n−1,2)) | ε > 0 | (s,t) = (s′,t′) | β_G = β |
|---|---|---|---|---|---|---|
| 3 | 7 | 3 | 2 | 2 | 1 | 3 |
| 4 | 35 | 23 | 7 | 5 | 6 | 15 |
| 5 | 219 | 166 | 35 | 18 | 35 | 78 |
| 6 | 1594 | 1284 | 219 | 91 | 238 | 494 |
| 7 | 12935 | 10760 | 1594 | 581 | 1832 | 3611 |
| 8 | 113945 | 96692 | 12935 | 4318 | 15440 | 29330 |
| 9 | 1070324 | 920710 | 113945 | 35669 | 139890 | 258429 |

So Φ swaps the Krattenthaler pair on 86 % of all objects (all of case 3), with s never larger than t′ and t never
smaller than s′. This makes precise why Φ does not preserve (s,t) (Kra, Bet16, frozen §4.2): it is a perturbation of
the crossed identity, and the crossed identity *exchanges* "maxima of the first Magog row" with "maxima of the last Gog
column" and "minima of the last Magog row" with "minima of the first Gog column", just as the k = 1 identity does. It
agrees with (s′,t′) on only 13–17 % of objects (n = 3..9). For the Tier-B target T2★ (an (s,t)-preserving (n,2)
bijection) this says that Bettinelli's map is not a small perturbation of a solution: a T2★ map must undo the
exchange, which for k = 1 is Krattenthaler's involution.

### 5.3 The Biane–Cheballah statistic

From §4.1: β_G(Φ(M)) = n + 3 − b_{n−1} (κ ≤ n−2), n + 1 − a_{n−1} (κ = n−1), n − a_n (κ = n); compare
β(M) = 1 + (a_n − a_{n−1}) + (b_{n−1} − b_{n−2}) (both closed forms checked for n ≤ 9). They agree on 43 % of objects at
n = 3, 4 and on 24 % at n = 9: no relation, as the paper states.

## 6. Interaction with the (n,1) level

**(a) Crossed, not fibred** (VERIFIED_FINITE_RESULT, n ≤ 9; see also `research/P06_FIBRES.md` §5). For k = 1 the
canonical bijection is the identity, which matches Magog row 1 with Gog column 1. Φ is not an extension of it. On the
bug-free objects (cases 2 and 3) Φ is the crossed identity on all but the last cells: Gog column 1 = Magog row 2
(positions 1..n−1) and Gog column 2 − 1 = Magog row 1 (positions 1..n−2); these are 195/219, 1354/1594, 10578/12935,
90353/113945 objects for n = 5..8. Gog column 1 is not a function of Magog row 1, but the pair (Magog row 1, Gog
column 1) determines the object (n ≤ 9): Φ is transversal to the (n,1) level.

**(b) The standard embeddings.** ι^M(a) = (a, 1…1) (Magog row 2 minimal, s′ = n − 1 maximal) and ι^G(x) = (x, column
2 maximal) (s = n − 1 maximal) are the embeddings of the frozen statement §2.1. The Magog objects ι^M(a) have no bug,
so Φ uses case 2 or 3 and gives Gog column 1 = (1, …, 1, a_{n−1}) or (1, …, 1, a_n + 1). Hence

    Φ(ι^M(Magog(n,1))) = { G : d_{i,1} = 1 for all i < n, and κ′(G) ≥ n−1 }        (C_n objects, t ≥ n − 1),

a subset of the 5, 16, 56, 204, 759, 2860 Gogs (n = 3..8) whose first column is 1 above its last cell. Only 3 of the
C_n objects land in ι^G(Gog(n,1)), for every n = 3..9: a = (1, 2, …, n−2, n−2, n), (1, 2, …, n−2, n−1, n) and
(1, 2, …, n−1, n−1). So Φ exchanges the maximal-s′ fibre with (almost) the maximal-t fibre, as §5.2 predicts,
instead of respecting the filtration (n,1) ⊂ (n,2) (target A+(d) of the frozen statement is not met by Φ, as known).

**(c) The other extreme fibre is an exact embedding.** If Magog row 1 is maximal, a = (1, 2, …, n) (t′ = n), then M is
determined by b ∈ Magog(n−1,1), there is never a bug (b_{j+1} ≤ j + 1 = a_j + 1), and a_{n−1} < a_n gives case 2:

    Φ((1, 2, …, n), b) = ι^G((b_1, …, b_{n−1}, n−1)),

i.e. Gog column 2 maximal (s = n − 1) and Gog column 1 = (b, n − 1). So on this fibre Φ is the k = 1 identity
Magog(n−1,1) → Gog(n−1,1), followed by appending n − 1 and embedding by ι^G (PROOF_DRAFT, one line; checked n ≤ 9).
Φ is thus compatible with the embeddings (b ↦ ((1,…,n), b)) and (x ↦ ι^G((x, n−1))) of the (n−1,1) level, but not
with the standard pair (ι^M, ι^G).

**(d) Summary.** The (n,1) data of a Magog (its row 1) ends up in Gog column 2, and the (n,1) data of a Gog (its
column 1) comes from Magog row 2. This "crossing" is the mechanism of Φ, and it is the reason why the naive
generalisations to k = 3 (§7) start from the crossed identity x = c, y = b, z = a.

## 7. The third diagonal: what the natural next step would be, and why the obvious ones fail

⟪SECTION-7⟫

## 8. Worked examples

All objects, Magog → Gog under Φ_n, in lexicographic order of the canonical Magog. Columns: the canonical Magog
c (row 1 / row 2); Bettinelli's (m₁ ; m₂); the bugs; κ (§4.1); the case; the local moves used (§4.2); the canonical
Gog d (rows d_i = (d_{i,1}, d_{i,2}), last row (d_{n,1})); Bettinelli's (g₁ ; g₂); Krattenthaler's (s′,t′) of c and (s,t) of d
(§5.2); the BC statistics β(c) and β_G(d) (§5.3). Generated by `python3 src/p06/bettinelli.py examples --n 3|4`
(`results/P06/bettinelli/analysis/examples_n{3,4}.json`). The n = 3 table equals the frozen statement's §5 table.

### 8.1 n = 3 (7 objects)

| # | Magog c | m₁ ; m₂ | bugs | κ | case | moves | Gog d | g₁ ; g₂ | (s′,t′) → (s,t) | β → β_G |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 1 1 / 1 1 | 1 1 ; 1 1 1 | — | 3 | 3 | — | 1 2 / 1 2 / 2 | 1 1 2 ; 2 2 | (2,1) → (1,2) | 1 → 2 |
| 2 | 1 1 2 / 1 1 | 1 1 ; 1 1 2 | — | 2 | 2 | ρ2 | 1 2 / 1 2 / 1 | 1 1 1 ; 2 2 | (2,1) → (1,3) | 2 → 3 |
| 3 | 1 1 3 / 1 1 | 1 1 ; 1 1 3 | — | 2 | 2 | ρ2 | 1 2 / 1 3 / 1 | 1 1 1 ; 2 3 | (2,2) → (2,3) | 3 → 3 |
| 4 | 1 2 2 / 1 1 | 1 1 ; 1 2 2 | — | 3 | 3 | — | 1 2 / 1 3 / 3 | 1 1 3 ; 2 3 | (2,2) → (2,2) | 1 → 1 |
| 5 | 1 2 2 / 1 2 | 1 2 ; 1 2 2 | — | 3 | 3 | — | 1 2 / 2 3 / 3 | 1 2 3 ; 2 3 | (1,2) → (2,1) | 2 → 1 |
| 6 | 1 2 3 / 1 1 | 1 1 ; 1 2 3 | — | 2 | 2 | ρ2 | 1 2 / 1 3 / 2 | 1 1 2 ; 2 3 | (2,3) → (2,2) | 2 → 2 |
| 7 | 1 2 3 / 1 2 | 1 2 ; 1 2 3 | — | 2 | 2 | ρ2 | 1 2 / 2 3 / 2 | 1 2 2 ; 2 3 | (1,3) → (2,1) | 3 → 2 |

### 8.2 n = 4 (35 objects)

| # | Magog c | m₁ ; m₂ | bugs | κ | case | moves | Gog d | g₁ ; g₂ | (s′,t′) → (s,t) | β → β_G |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 1 1 1 / 1 1 1 | 1 1 1 ; 1 1 1 1 | — | 4 | 3 | — | 1 2 / 1 2 / 1 2 / 2 | 1 1 1 2 ; 2 2 2 | (3,1) → (1,3) | 1 → 3 |
| 2 | 1 1 1 2 / 1 1 1 | 1 1 1 ; 1 1 1 2 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 1 2 / 1 | 1 1 1 1 ; 2 2 2 | (3,1) → (1,4) | 2 → 4 |
| 3 | 1 1 1 3 / 1 1 1 | 1 1 1 ; 1 1 1 3 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 1 3 / 1 | 1 1 1 1 ; 2 2 3 | (3,1) → (1,4) | 3 → 4 |
| 4 | 1 1 1 4 / 1 1 1 | 1 1 1 ; 1 1 1 4 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 1 4 / 1 | 1 1 1 1 ; 2 2 4 | (3,2) → (2,4) | 4 → 4 |
| 5 | 1 1 2 2 / 1 1 1 | 1 1 1 ; 1 1 2 2 | — | 4 | 3 | — | 1 2 / 1 2 / 1 3 / 3 | 1 1 1 3 ; 2 2 3 | (3,1) → (1,3) | 1 → 2 |
| 6 | 1 1 2 2 / 1 1 2 | 1 1 2 ; 1 1 2 2 | — | 4 | 3 | — | 1 2 / 1 2 / 2 3 / 3 | 1 1 2 3 ; 2 2 3 | (2,1) → (1,2) | 2 → 2 |
| 7 | 1 1 2 3 / 1 1 1 | 1 1 1 ; 1 1 2 3 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 1 3 / 2 | 1 1 1 2 ; 2 2 3 | (3,1) → (1,3) | 2 → 3 |
| 8 | 1 1 2 3 / 1 1 2 | 1 1 2 ; 1 1 2 3 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 2 3 / 2 | 1 1 2 2 ; 2 2 3 | (2,1) → (1,2) | 3 → 3 |
| 9 | 1 1 2 4 / 1 1 1 | 1 1 1 ; 1 1 2 4 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 1 4 / 2 | 1 1 1 2 ; 2 2 4 | (3,2) → (2,3) | 3 → 3 |
| 10 | 1 1 2 4 / 1 1 2 | 1 1 2 ; 1 1 2 4 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 2 4 / 2 | 1 1 2 2 ; 2 2 4 | (2,2) → (2,2) | 4 → 3 |
| 11 | 1 1 3 3 / 1 1 1 | 1 1 1 ; 1 1 3 3 | — | 4 | 3 | — | 1 2 / 1 2 / 1 4 / 4 | 1 1 1 4 ; 2 2 4 | (3,2) → (2,3) | 1 → 1 |
| 12 | 1 1 3 3 / 1 1 2 | 1 1 2 ; 1 1 3 3 | — | 4 | 3 | — | 1 2 / 1 2 / 2 4 / 4 | 1 1 2 4 ; 2 2 4 | (2,2) → (2,2) | 2 → 1 |
| 13 | 1 1 3 3 / 1 1 3 | 1 1 3 ; 1 1 3 3 | 2 | 2 | 1 | ρ3 ρ2 | 1 2 / 1 3 / 1 3 / 1 | 1 1 1 1 ; 2 3 3 | (2,2) → (2,4) | 3 → 4 |
| 14 | 1 1 3 4 / 1 1 1 | 1 1 1 ; 1 1 3 4 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 1 4 / 3 | 1 1 1 3 ; 2 2 4 | (3,3) → (2,3) | 2 → 2 |
| 15 | 1 1 3 4 / 1 1 2 | 1 1 2 ; 1 1 3 4 | — | 3 | 2 | ρ3 | 1 2 / 1 2 / 2 4 / 3 | 1 1 2 3 ; 2 2 4 | (2,3) → (2,2) | 3 → 2 |
| 16 | 1 1 3 4 / 1 1 3 | 1 1 3 ; 1 1 3 4 | 2 | 2 | 1 | ρ3 ρ2 | 1 2 / 1 3 / 1 4 / 1 | 1 1 1 1 ; 2 3 4 | (2,3) → (3,4) | 4 → 4 |
| 17 | 1 2 2 2 / 1 1 1 | 1 1 1 ; 1 2 2 2 | — | 4 | 3 | — | 1 2 / 1 3 / 1 3 / 3 | 1 1 1 3 ; 2 3 3 | (3,2) → (2,3) | 1 → 2 |
| 18 | 1 2 2 2 / 1 1 2 | 1 1 2 ; 1 2 2 2 | — | 4 | 3 | — | 1 2 / 1 3 / 2 3 / 3 | 1 1 2 3 ; 2 3 3 | (2,2) → (2,2) | 2 → 2 |
| 19 | 1 2 2 2 / 1 2 2 | 1 2 2 ; 1 2 2 2 | — | 4 | 3 | — | 1 2 / 2 3 / 2 3 / 3 | 1 2 2 3 ; 2 3 3 | (1,2) → (2,1) | 1 → 2 |
| 20 | 1 2 2 3 / 1 1 1 | 1 1 1 ; 1 2 2 3 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 1 3 / 2 | 1 1 1 2 ; 2 3 3 | (3,2) → (2,3) | 2 → 3 |
| 21 | 1 2 2 3 / 1 1 2 | 1 1 2 ; 1 2 2 3 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 2 3 / 2 | 1 1 2 2 ; 2 3 3 | (2,2) → (2,2) | 3 → 3 |
| 22 | 1 2 2 3 / 1 2 2 | 1 2 2 ; 1 2 2 3 | — | 3 | 2 | ρ3 | 1 2 / 2 3 / 2 3 / 2 | 1 2 2 2 ; 2 3 3 | (1,2) → (2,1) | 2 → 3 |
| 23 | 1 2 2 4 / 1 1 1 | 1 1 1 ; 1 2 2 4 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 1 4 / 2 | 1 1 1 2 ; 2 3 4 | (3,3) → (3,3) | 3 → 3 |
| 24 | 1 2 2 4 / 1 1 2 | 1 1 2 ; 1 2 2 4 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 2 4 / 2 | 1 1 2 2 ; 2 3 4 | (2,3) → (3,2) | 4 → 3 |
| 25 | 1 2 2 4 / 1 2 2 | 1 2 2 ; 1 2 2 4 | — | 3 | 2 | ρ3 | 1 2 / 2 3 / 2 4 / 2 | 1 2 2 2 ; 2 3 4 | (1,3) → (3,1) | 3 → 3 |
| 26 | 1 2 3 3 / 1 1 1 | 1 1 1 ; 1 2 3 3 | — | 4 | 3 | — | 1 2 / 1 3 / 1 4 / 4 | 1 1 1 4 ; 2 3 4 | (3,3) → (3,3) | 1 → 1 |
| 27 | 1 2 3 3 / 1 1 2 | 1 1 2 ; 1 2 3 3 | — | 4 | 3 | — | 1 2 / 1 3 / 2 4 / 4 | 1 1 2 4 ; 2 3 4 | (2,3) → (3,2) | 2 → 1 |
| 28 | 1 2 3 3 / 1 1 3 | 1 1 3 ; 1 2 3 3 | — | 4 | 3 | — | 1 2 / 1 3 / 3 4 / 4 | 1 1 3 4 ; 2 3 4 | (2,3) → (3,2) | 3 → 1 |
| 29 | 1 2 3 3 / 1 2 2 | 1 2 2 ; 1 2 3 3 | — | 4 | 3 | — | 1 2 / 2 3 / 2 4 / 4 | 1 2 2 4 ; 2 3 4 | (1,3) → (3,1) | 1 → 1 |
| 30 | 1 2 3 3 / 1 2 3 | 1 2 3 ; 1 2 3 3 | — | 4 | 3 | — | 1 2 / 2 3 / 3 4 / 4 | 1 2 3 4 ; 2 3 4 | (1,3) → (3,1) | 2 → 1 |
| 31 | 1 2 3 4 / 1 1 1 | 1 1 1 ; 1 2 3 4 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 1 4 / 3 | 1 1 1 3 ; 2 3 4 | (3,4) → (3,3) | 2 → 2 |
| 32 | 1 2 3 4 / 1 1 2 | 1 1 2 ; 1 2 3 4 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 2 4 / 3 | 1 1 2 3 ; 2 3 4 | (2,4) → (3,2) | 3 → 2 |
| 33 | 1 2 3 4 / 1 1 3 | 1 1 3 ; 1 2 3 4 | — | 3 | 2 | ρ3 | 1 2 / 1 3 / 3 4 / 3 | 1 1 3 3 ; 2 3 4 | (2,4) → (3,2) | 4 → 2 |
| 34 | 1 2 3 4 / 1 2 2 | 1 2 2 ; 1 2 3 4 | — | 3 | 2 | ρ3 | 1 2 / 2 3 / 2 4 / 3 | 1 2 2 3 ; 2 3 4 | (1,4) → (3,1) | 2 → 2 |
| 35 | 1 2 3 4 / 1 2 3 | 1 2 3 ; 1 2 3 4 | — | 3 | 2 | ρ3 | 1 2 / 2 3 / 3 4 / 3 | 1 2 3 3 ; 2 3 4 | (1,4) → (3,1) | 3 → 2 |

Reading the n = 4 table:
* The only bugs at n = 4 are at j = 2 (rows 13 and 16, case 1). Both need two moves, ρ₃ then ρ₂ (traces in §4.2).
* Case 2 (20 objects) uses the single move ρ₃ = the virtual bug at n−1 = 3; case 3 (13 objects) is the crossed
  identity itself: Gog column 1 = (Magog row 2, c_{1,4}+1), Gog column 2 = Magog row 1 + 1.
* (s,t) = (t′,s′), the k = 1 behaviour of §5.2, holds in 23 rows. δ = 1 (s one smaller) in rows 14, 15, 31–35:
  these are the 7 = #(3,2) case-2 objects with c_{1,3} = 3. ε > 0 (t larger) in rows 2, 3, 4 (ε = 1: case 2 with
  c_{1,3} = 1) and rows 13, 16 (ε = 2: the bug at 2 has c_{1,2} = 1 and c_{2,3} = 3).
* At n = 3 the same split is rows 1, 4, 5 (swap), 6, 7 (δ = 1; 2 = #(2,2)) and 2, 3 (ε = 1).

## 9. Reproduction, files and hashes

⟪SECTION-9⟫
