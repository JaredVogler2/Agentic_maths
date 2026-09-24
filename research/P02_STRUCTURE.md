# P02: the regular substructure of every known sextuple and almost-septuple

Written 2026-09-24 (about 19:20 UTC) on branch `claude/optimistic-babbage-asvdof`. Code: `src/p02/structure.py`.
Tests: `tests/p02/test_structure.py` (31 tests, about 15 s; every table below is re-derived there by an
independent implementation). Conventions and notation follow `research/P02_FROZEN_STATEMENT.md`. The
roots r, s, t ≥ 0 are the square roots of ab+1, ac+1, bc+1, so the signs ± of d± and e± below are those of
`regular.triple_ext` and `regular.quad_ext`. Labels: `PROOF_DRAFT` (derivation plus symbolic or exact check,
not refereed), `VERIFIED_FINITE_RESULT` (exact finite computation), `EXPERIMENTAL_SIGNAL` (heuristic or
incomplete search). Nothing here is `SOLVED`. No septuple was found.

```
python3 -m src.p02.structure                     # census, types, mechanisms, dimensions   (~1 s)
python3 -m src.p02.structure --pari --cache C.json   # + triple-curve ranks and heights (~30 s, cached)
python3 -m src.p02.structure --patterns 6        # + all relation patterns on (Q; x, y) up to 6 relations (~90 s)
python3 -m src.p02.structure --symbolic          # + the 13 sympy identities of section 1 (~2 s)
python3 -m src.p02.structure --certs OUT.jsonl   # every object as a verifier certificate
python3 tests/p02/test_structure.py -v
```

## 0. Summary

1. **Mechanisms** (`VERIFIED_FINITE_RESULT`). In all five almost-septuples (Q; x, y), both x and y are
   regular extensions of sub-triples or sub-quadruples of Q (neither extension is irregular). At least one of
   them is a regular quintuple extension e(Q∖{q}) of a sub-quadruple. Every one of the five also contains a
   **twin-d quintuple** T′ ∪ {d₊(T′), d₋(T′)}: a triple together with both of its regular extensions. There are two shapes:
   * **type A** (seed 2, DKP a, DKP b; "twin regular quintuples on one hub"). There is a triple T ⊂ Q, and
     Q = T ∪ {u, v}, such that x = e(T ∪ {v}) and y = e(T ∪ {u}). In the words of the task: Q has two
     sub-quadruples Q∖{u} and Q∖{v} that share the triple T. Their regular quintuple extensions are x and y,
     and each must be compatible with the element its quadruple leaves out: x·u+1 = □, y·v+1 = □, and u·v+1 = □.
     DKP explains all three squares by further regular quadruples. Seed 2 explains two of them and leaves
     y·a5+1 = □ accidental;
   * **type B** (seed 1, seed 3). On a hub T ⊂ Q, one extension is the regular quadruple extension
     d(T) and the other is a regular quintuple extension e(T ∪ {u}).
     In seed 1, y = d(a1,a2,a4) = d(a2,a3,a5): two triples that meet in one element and together cover Q.
     Also x = e(Q∖{a5}) equals d(T) for three triples T through a5. No square is accidental. Seed 3 has one
     accidental square, x·a4+1 = □.

   On the hub curve E_T these mechanisms are group-law statements (section 1.2): d±(T) = x(S ± R) and
   e±(T ∪ {w}) = x(P_w ± R), where R = (1/abc, rst/abc) ∈ 2E(Q).
2. **Degrees of freedom.**
   * Rigorous: at every object the regularity relations are independent (Jacobian rank = number of
     relations). So the relation variety V is smooth there, of dimension dimV = 1, 2, 3, 2, 2 for seed 1,
     seed 2, seed 3, DKP a, DKP b.
   * Rigorous: the relations force multiplicative identities among the classes of the 20 numbers uv+1.
     Only **k = 0, 1, 4, 0, 0** of these classes stay free. So seed 1, DKP a and DKP b are
     **self-squaring**: at every rational point of V with nonzero values, all 20 required squares hold
     automatically. Their almost-septuples *are* the rational points of a curve (seed 1) or a surface (DKP a,
     DKP b).
   * Heuristic: the "parameters minus square conditions" count, calibrated so that generic m-tuples get
     4, 4, 3, 1 for m = 4..7, gives δ_Q = 0, 0, 1, 1, 1 and δ_opt = 1, 1, 2, 2, 2. A generic almost-septuple
     gets δ_Q = δ_opt = 2. Taking only the essential relations of each object (its best "core", section 5)
     gives δ_Q = 2, 1, 1, 2, 2. I prove that δ_Q ≤ 2 for **every** relation pattern (section 5), so no
     mechanism beats the generic count.
   * The septuple condition x·y+1 = □ lies in no relation. It costs exactly one more square condition:
     δ − 1 heuristically, and a double cover of V rigorously.
3. **Unseen but plausible** (`VERIFIED_FINITE_RESULT` for the enumeration, `EXPERIMENTAL_SIGNAL` for its
   meaning). I enumerated all 10,136 relation patterns on (Q; x, y) with at most 6 regular quadruples or
   quintuples, up to symmetry. Among them:
   * 15 classes are fully explained and δ-optimal (δ_Q = 2, δ_opt = 3). 4 are cores of known objects
     (seed 1 ×2, DKP ×2) and **11 are unseen**;
   * 54 classes are self-squaring with the largest possible dimV = 2 (5 relations; no pattern with 4 or fewer
     relations is self-squaring). 2 are DKP a and DKP b and **52 are unseen**.

   There are also group-law mechanisms that no known object shows: the R-path, a DKMS sextuple plus one more
   extension, and an order-4 R-cycle.
4. **Recommended families** (section 7): (1) the self-squaring DKP surfaces, with an explicit twin-d chain
   parametrisation; a rational point on the double cover x·y+1 = □ over them is a septuple. (2) The seed-1
   curve: its genus decides whether a one-parameter family exists. (3) A type-A hub search. (4) The seed-2
   surface. Lower priority: (5) DKMS-based extensions, (6) the R-path, (7) the order-4 cycle.
5. Side results (`PROOF_DRAFT`):
   * ψ₃(x(R)) = disc_d G / (abc)². So "R has order 3" (the DKMS/order-3 mechanism) is one condition on
     any triple, regular or not.
   * R has order 4, with 2R = (−1/a, 0), iff a²bc − ab²c − abc² − 2bc − 1 = 0.
   * A grid search over 6,405 (a, r) pairs found order-3 triples only in the regular family T(t) of the
     frozen statement §4, and found no order-4 triple (`EXPERIMENTAL_SIGNAL`).

## 1. Tools

### 1.1 Regularity is one symmetric polynomial (`PROOF_DRAFT`; sympy: `structure.symbolic_checks`)

Let s₁..s_k be the elementary symmetric polynomials of k = 3, 4 or 5 values, with s_j = 0 for j > k, and put
**F_k = (s₁ − s₅)² − 4(s₂ + s₄ + 1)**. Then:
* F₃ = (c−a−b)² − 4(ab+1). The **regular triples** (c = a+b±2√(ab+1)) are its zeros, and F₃ = 0 forces
  all three products plus one to be squares;
* F₄ = (a+b−c−d)² − 4(ab+1)(cd+1) = (d−a−b−c−2abc)² − 4(ab+1)(ac+1)(bc+1). This is the regularity relation
  of `is_regular_quadruple`. It is S₄-symmetric as a polynomial, so the three pairings always agree;
* F₅ is exactly Dujella's (abcde + 2abc + a+b+c − d − e)² − 4(ab+1)(ac+1)(bc+1)(de+1), and also equals
  (abcd−1)²e² − 2[(a+b+c+d)(abcd+1) + 2(abc+abd+acd+bcd)]e + F₄. So the quintuple relation is
  **S₅-symmetric as a polynomial**, and every member of a regular quintuple is e± of the other four (this is
  also checked on every object);
* F₅(e=0) = F₄ and F₄(d=0) = F₃.

**Square classes.** Write [uv] for the class of uv+1 in Q*/Q*². At a rational zero with all uv+1 ≠ 0:
* F₄ = 0 gives [ab][cd] = 1 for the 3 matchings and [ab][ac][bc] = 1 for the 4 triangles. Over F₂ these
  have rank 4, so 2 classes are free: a regular quadruple is Diophantine as soon as two pairs sharing an
  element are squares;
* F₅ = 0 gives [ab][ac][bc][de] = 1 for the 10 splits. These have rank 5, so 5 classes are free;
* F₃ = 0 gives [ab] = [ac] = [bc] = 1.

For an object with relation set ℛ, the **free square classes** k are the required pairs minus the F₂-rank
of all these identities. On the relation variety V the object needs exactly k independent square conditions,
and every other square follows (`structure.free_square_classes`). **k = 0 ("self-squaring")** means that
every rational point of V with nonzero values satisfies every required square.

### 1.2 Group law on the triple curve (`PROOF_DRAFT`; sympy and exact checks)

For E_abc: y² = (ax+1)(bx+1)(cx+1), put S = (0, 1) and **R = (1/abc, rst/abc)**. R is a rational point on
every triple curve, and R ∈ 2E(Q): in the monic model X − e₁ = D²(bc+1), etc., all squares. Then:
* **d±(a,b,c) = x(S ± R)**: the regular quadruples {a,b,c,d} are the R-edges from S;
* **e±(a,b,c,d) = x(P_d ± R)**: the regular quintuples {a,b,c,d,e} are the R-edges between P_d and P_e;
* for regular triples R = ±2S. ψ₃(1/abc) = disc_d G / (abc)², where G is `sextuple_discriminant` as a
  quadratic in d. So R has order 3 iff (C+3A)² = (A²+1)(C²−4B−3), for any triple. The R-edges then close
  into the 3-cycles {d, e₊, e₋} of the frozen statement §4, and this is the order-3 obstruction;
* x(2R) + 1/a = w²/(4abc(ab+1)(ac+1)(bc+1)) with w = a²bc − ab²c − abc² − 2bc − 1. So 4R = O with
  2R = (−1/a, 0) iff w = 0.

Checked symbolically (13 identities), and exactly on all 110 relations of the census (68 distinct; 1,288
group-law checks, `census_consistency`) and on 25 random triples.

### 1.3 Types

The type of an object is its isomorphism class under all permutations of its elements. The structure is the
set of non-square pairs plus the relation hyperedges (R3, R4, R5, labelled by size). It is computed as a
canonical form and printed as `n7 miss1 R3:0 R4:5 R5:1 #04323e36` (8 hex digits of a SHA-256). The tests
check that it is invariant under random relabelling.

### 1.4 Dimension counts

* **dimV** = n − rank J, where J is the Jacobian of the F_k at the object, computed exactly over Q. Where
  rank J = |ℛ|, as for every object below, V is smooth of dimension n − |ℛ| at the object. This is rigorous
  and local.
* **Heuristic δ** ("parameters minus square conditions"). Add the elements one at a time.
  * An element is *determined* if a relation contains it and otherwise only earlier elements. Its required
    pairs to earlier elements then cost nothing if they lie in such a relation (section 1.1), and 1 each
    otherwise.
  * A *free* element absorbs ≤ 2 of its required pairs (a conic through x = 0) or 3 pairs to an earlier
    triangle (the curve E_T, assumed of positive rank). Every further pair costs 1.

  δ = dimV − cost. cost_opt is the minimum over all build orders, and cost_Q the minimum over orders that
  build Q first. Both are exact dynamic programmes, cross-checked by brute force in the tests.
  Calibration: generic m-tuples get δ = 4, 4, 3, 1 for m = 4, 5, 6, 7, and a generic almost-septuple gets 2.
  These are heuristics (`EXPERIMENTAL_SIGNAL`). The frozen statement §4 (genus-3 obstruction) shows how
  such counts can be optimistic.

## 2. Census of the almost-septuples (`VERIFIED_FINITE_RESULT`)

Each Q is listed in its source order (a1..a5 as in `known.py`; for DKP, the quadruple b1..b4 followed by the
fifth element, named e_k as in the DKP extension list). Every triple, quadruple and quintuple relation below
is re-derived in the tests from the definitions.

### Seed 1: type `n7 miss1 R3:0 R4:5 R5:1 #04323e36`
Q = {a1 = 243/560, a2 = 1147/5040, a3 = 1100/63, a4 = 7820/567, a5 = 95/112}, x = 196/45, y = 38269/6480,
x·y+1 = 1948081/72900.

| extension | relations inside Q ∪ {z} | covers | unexplained |
|---|---|---|---|
| x | x = e₊(a1,a2,a3,a4) = d₊(a1,a2,a5) = d₋(a1,a3,a5) = d₋(a2,a4,a5) | all of Q | none |
| y | y = d₋(a1,a2,a4) = d₋(a2,a3,a5) (the triples meet only in a2) | all of Q | none |

* Q has no internal relation.
* Twin-d: d±(a1,a5,x) = {a3, a2} and d±(a2,a5,x) = {a4, a1}.
* Hub {a1,a2,a4} (rank 4): y ~ S (y = d(T)), a3 ~ x (x = e(T∪{a3})).
* 6 independent relations, **dimV = 1**, **k = 0 (self-squaring)**, cost_opt 0 (δ_opt 1), cost_Q 1 (δ_Q 0).
* Cores: 4 relations each, 3 variants, δ_opt 3, δ_Q 2. For example the "double E4E4" core
  {x = d(a1,a3,a5) = d(a2,a4,a5), y = d(a1,a2,a4) = d(a2,a3,a5)}. **2 extra coincidences.**

### Seed 2: type `n7 miss1 R3:0 R4:3 R5:2 #4f205ca2`
Q = {a1 = 7657/420, a2 = 480/91, a3 = 441/260, a4 = 425/1092, a5 = 191840/273}, x = 13/105,
y = 43953/39605, x·y+1 = 225234/198025.

| extension | relations inside Q ∪ {z} | covers | unexplained |
|---|---|---|---|
| x | x = e₊(a1,a3,a4,a5) = d₋(a1,a2,a3) = d₋(a2,a3,a4) | all of Q | none |
| y | y = e₊(a1,a2,a3,a4) | a1..a4 | **y·a5+1** |

* Q-internal: R4{a1,a2,a3,a5} (a5 = d₊(a1,a2,a3)). So **{a5, x} = d±(a1,a2,a3)** (twin-d), and also
  d±(a2,a3,x) = {a1, a4}.
* Type-A hub {a1,a3,a4} (rank 4): a5 ~ x, a2 ~ y. Of the three type-A squares, a2·a5 is explained by the
  internal R4, a2·x by R4{a1,a2,a3,x}, and a5·y is accidental.
* dimV = 2, k = 1, cost_opt 1 (δ_opt 1), cost_Q 2 (δ_Q 0).
* Cores: 4 relations, δ_opt 2, δ_Q 1. **1 extra coincidence** (x is d of both {a1,a2,a3} and {a2,a3,a4}).

### Seed 3: type `n7 miss1 R3:0 R4:3 R5:1 #97b42e5b`
Q = {a1 = 518/45, a2 = 7344/185, a3 = 4004/1665, a4 = 25900/690561, a5 = 216/185}, x = 100/333,
y = 166600/37, x·y+1 = 16672321/12321.

| extension | relations | covers | unexplained |
|---|---|---|---|
| x | x = d₋(a1,a2,a5) = d₋(a1,a3,a5) (the triples share a1, a5) | a1, a2, a3, a5 | **x·a4+1** |
| y | y = e₊(a1,a3,a4,a5) = d₊(a1,a2,a3) | all of Q | none |

* Twin-d: d±(a1,a5,x) = {a2, a3}.
* Hub {a1,a3,a5} (rank 5): x ~ S, a4 ~ y (type B).
* dimV = 3, k = 4, cost_opt 1 (δ_opt 2), cost_Q 2 (δ_Q 1).
* Core = all 4 relations (no extra coincidence).

### DKP a: type `n7 miss1 R3:0 R4:3 R5:2 #62b25c5a`
Q = {b1 = 11825/2016, b2 = 51200/693, b3 = 9163/92160, b4 = 497/990, e3 = 551/3080}, x = e4 = 17577/1760,
y = e2 = 10989/280, x·y+1 = 2514889/6400.

| extension | relations | covers | unexplained |
|---|---|---|---|
| x | x = e₊(b1,b2,b3,b4) = d₋(b1,b2,e3) = d₊(b1,b3,e3) | all | none |
| y | y = e₊(b1,b2,b3,e3) = d₋(b2,b4,e3) | all | none |

* Twin-d: d±(b1,e3,x) = {b2, b3}.
* Type-A hub {b1,b2,b3} (rank 4): b4 ~ x, e3 ~ y. All three type-A squares are explained by the R4s.
* dimV = 2, **k = 0 (self-squaring)**, cost_opt 0 (δ_opt 2), cost_Q 1 (δ_Q 1).
* Cores: 4 relations, δ_opt 3, δ_Q 2. 1 extra coincidence.

### DKP b: type `n7 miss1 R3:0 R4:3 R5:2 #d001a8c4` (not isomorphic to DKP a)
Q = {b1, b2, b3, b4, e2 = 10989/280}, x = e3 = 551/3080, y = e1 = 19035/9856, x·y+1 = 8168953/6071296.

| extension | relations | covers | unexplained |
|---|---|---|---|
| x | x = e₊(b1,b2,b3,e2) = d₋(b2,b4,e2) | all | none |
| y | y = e₊(b2,b3,b4,e2) = d₋(b1,b3,b4) = d₋(b1,b4,e2) | all | none |

* Twin-d: d±(b1,b4,y) = {e2, b3}.
* Type-A hub {b2,b3,e2} (rank 4): b1 ~ x, b4 ~ y.
* dimV = 2, **k = 0**, cost_opt 0 (δ_opt 2), cost_Q 1 (δ_Q 1).
* Cores: 4 relations, δ_opt 3. 1 extra coincidence.

### 2.1 Heights and triple-curve ranks (`VERIFIED_FINITE_RESULT` for ranks; heights are PARI numerics)

The table covers the 10 triples T ⊂ Q. Ranks come from PARI 2.15.4 `ellrank`; every lower bound equals its
upper bound, and the torsion is Z/2×Z/2 throughout. ĥ is the canonical height of P_x or P_y on E_T in PARI's
normalisation (`mw.TripleMW.height`), and h is the naive height log max(|num|, den).

| object | h(x), h(y) | min rank | triples of rank 4 | range of ĥ(P_x) | range of ĥ(P_y) | ĥ(x)/ĥ(y) on the hub |
|---|---|---|---|---|---|---|
| seed 1 | 5.28, 10.55 | 4 | {a1a2a4}, {a1a3a5}, {a2a4a5} | 7.01 – 12.72 | 12.44 – 16.56 | {a1a2a4}: 9.94 / 15.63 |
| seed 2 | 4.65, 10.69 | 4 | {a1a2a3}, {a1a2a5}, {a1a3a4}, {a2a3a4}, {a2a4a5} | 5.86 – 11.62 | 12.75 – 17.30 | {a1a3a4}: 10.19 / 16.24 |
| seed 3 | 5.81, 12.02 | 4 | {a1a2a3}, {a1a3a4} | 5.00 – 14.19 | 17.33 – 20.94 | {a1a3a5} (rank 5): 7.40 / 17.40 |
| DKP a | 9.77, 9.30 | 4 | {b1b2b3}, {b1b2e3}, {b1b3b4}, {b1b3e3}, {b2b4e3} | 7.58 – 12.30 | 7.51 – 11.41 | {b1b2b3}: 7.58 / 9.93 |
| DKP b | 8.03, 9.85 | 4 | {b1b2b3}, {b1b2e2}, {b1b3b4}, {b2b3e2}, {b2b4e2} | 7.69 – 11.60 | 7.95 – 11.90 | {b2b3e2}: 7.69 / 8.32 |

All the other triples have rank 5 or 6. Every type-A hub has the minimal rank 4. The full 10-row tables are
printed by `--pari`.

## 3. The sextuples and the multi-extension quadruples (`VERIFIED_FINITE_RESULT`)

The 21 sextuples fall into 8 types.

| type | objects | relations (in the object's labels) | description |
|---|---|---|---|
| `R3:1 R4:0 R5:3 #22bf6550` | the 10 family sextuples T(t) ∪ {d, e₊, e₋} | R3{t1,t2,t3}, R5{T,d,e₊}, R5{T,d,e₋}, R5{T,e₊,e₋} | DKMS 3-cycle: R has order 3 on E_T; dimV 2, k 2 (the 2-descent conditions on d) |
| `R3:0 R4:1 R5:1 #aa1b4fcd` | seed 2 + y, seed 3 + y, DKP + {e2,e3} | one R5 and one R4 sharing 3 elements | dimV 4, k 6 |
| `R3:0 R4:2 R5:1 #cf26cfa9` | DKP + {e3,e4}, DKP + {e1,e2} | R5 P, and w = d(h,u,v₁) = d(h,u,v₂) with w ∉ P and h, u, v_i ∈ P | the "V" pattern; twin-d; dimV 3, k 3 |
| `R3:0 R4:3 R5:1 #cbba2b27` | seed 1 + x, seed 2 + x | R5 P, and w = d(h,·,·) for 3 pairs forming a path on P∖{h} | the "P4" pattern; dimV 2, k 1 |
| `R3:0 R4:2 R5:1 #039c82ba` | Gibbs 1999 | R5{a1,a2,a3,a4,a6}; a5 = d(a1,a2,a4) = d(a3,a4,a6) | the "matching" pattern (DKP 2019 type); dimV 3, k 3 |
| `R3:0 R4:2 R5:0 #5fe9b880` | seed 1 + y | y = d(a1,a2,a4) = d(a2,a3,a5) (the R4s share {a2, y}) | dimV 4, k 7 |
| `R3:0 R4:2 R5:0 #e12273dd` | seed 3 + x | x = d(a1,a2,a5) = d(a1,a3,a5) (they share {a1,a5,x}) | twin-d; dimV 4, k 8 |
| `R3:1 R4:0 R5:2 #b88bd866` | Gibbs-6 + {e1,e2} | R3{b2,e1,e2}; {b2, b4} = e±(b1,b3,e1,e2) | a DKMS-type double extension without the 3-cycle; dimV 3, k 3 |

The three rows marked "pattern" are one family: a regular quintuple P, an element w ∉ P and a hub h ∈ P,
with {w, h, u, v} regular for 2 or 3 pairs {u, v} ⊂ P∖{h}. The pair graphs are a matching (Gibbs 1999), a V
(DKP ends) and a path (seed x). In every sextuple the Jacobian rank equals the number of relations.

**Gibbs's quadruple with six quintuple extensions**, Q_G = {b1 = 81/1400, b2 = 5696/4725, b3 = 2875/168, b4 = 4928/3}
(type `n10 miss14 R3:1 R4:1 R5:4 #ae798ee0`):
* e3 = 96849/350 = d₋(b1,b3,b4);
* e4 = 1549429/1376646 and e5 = 3714303488/6103383075 are e₊ and e₋ of Q_G;
* e1 = 98/27, e2 = 104/525 and e6 = 7694337252154322/1857424629984075 are **irregular** with respect to Q_G.

The compatibility graph has the single edge e1–e2. Inside that sextuple, e2 = e₋(b1,b2,b3,e1) = e₋(b1,b3,b4,e1)
and e2 = b2 + e1 ± 2√(b2e1+1) (a regular triple).

**DKP's quadruple with five extensions**, Q_D = {b1 = 11825/2016, b2 = 51200/693, b3 = 9163/92160, b4 = 497/990}
(type `n9 miss7 R3:0 R4:5 R5:4 #229193c4`):
* e1 = 19035/9856 = d₋(b1,b3,b4);
* e4 = 17577/1760 and e5 = 40014926235/38308421536 are e₊ and e₋ of Q_D;
* e2 = 10989/280 and e3 = 551/3080 are irregular with respect to Q_D.

The compatibility graph is the path e1 – e2 – e3 – e4, and it is a **regular ladder**:
* e2 = d₊(b1,b4,e1) = e₊(b2,b3,b4,e1);
* e3 = d₋(b2,b4,e2) = e₊(b1,b2,b3,e2);
* e4 = d₋(b1,b2,e3) = d₊(b1,b3,e3) = e₊(b1,b2,b3,b4).

Each rung is a regular quadruple extension of a triple containing the previous rung and a regular quintuple
extension of a quadruple containing it. The two paths of length 2 are DKP a and DKP b. The whole 9-element
configuration has 9 independent relations: **dimV = 0 (rigid) and k = 0**. The five compatible pairs and the
two almost-septuples are all that the ladder gives.

## 4. Answer to (1): the exact mechanisms

The shorthand below uses the notation of section 1.2: R-edges on a hub curve E_T, for a triple T ⊂ Q.

| object | algebraic conditions (all hold exactly) | hub description |
|---|---|---|
| seed 1 | (i) y = d(a1,a2,a4) = d(a2,a3,a5): one equation, and the two triples cover Q because they meet in one element. (ii) x = e(a1,a2,a3,a4), and x·a5+1 = □ comes from x = d(T) for a triple T through a5; seed 1 has three such T. The regular quintuple and the twin-d quintuples d±(a1,a5,x) = {a2,a3} and d±(a2,a5,x) = {a1,a4} follow | type B on {a1,a2,a4}: y ~ S, x ~ a3 |
| seed 2 | Q has a regular sub-quadruple {a1,a2,a3,a5}. The sub-quadruples Q∖{a2} and Q∖{a5} share {a1,a3,a4}. Their regular extensions x = e(Q∖{a2}) and y = e(Q∖{a5}) must be compatible with a2 and a5. x·a2+1 = □ comes from x = d(a1,a2,a3), so {a5, x} = d±(a1,a2,a3) is a twin-d quintuple. **y·a5+1 = □ is accidental** | type A on {a1,a3,a4} |
| seed 3 | x = d(a1,a2,a5) = d(a1,a3,a5) (twin-d: d±(a1,a5,x) = {a2,a3}); **x·a4+1 = □ accidental**. y = e(a1,a3,a4,a5) = d(a1,a2,a3), and these two cover Q | type B on {a1,a3,a5}: x ~ S, y ~ a4 |
| DKP a | x = e(Q_D) = e(Q∖{e3}), and y = e(Q∖{b4}); the two sub-quadruples share {b1,b2,b3}. x·e3+1 = □ comes from x = d(b1,b2,e3) = d(b1,b3,e3) (twin-d {b2,b3} = d±(b1,e3,x)). y·b4+1 and e3·b4+1 come from y = d(b2,b4,e3). Nothing is accidental | type A on {b1,b2,b3} |
| DKP b | x = e(Q∖{b4}) and y = e(Q∖{b1}); they share {b2,b3,e2}. x·b4+1 = □ comes from x = d(b2,b4,e2), and y·b1+1 from y = d(b1,b3,b4) = d(b1,b4,e2) (twin-d {e2,b3} = d±(b1,b4,y)). Nothing is accidental | type A on {b2,b3,e2} |

The answer to "how does one quintuple get two sextuple extensions" is therefore:
* **seed 2, DKP a, DKP b.** Two sub-quadruples of Q share a triple T. Their regular quintuple extensions are
  compatible with the element that their quadruple omits. On E_T this reads P_x = P_v ± R, P_y = P_u ± R,
  and three compatibility squares (u·v, u·x, v·y) remain; the DKP ladder explains all three by regular
  quadruples.
* **seed 1, seed 3.** One extension is a regular quintuple extension, made compatible with the fifth element
  through a regular quadruple containing that element. The other is a common regular quadruple extension
  d(T₁) = d(T₂) of two sub-triples.

No known almost-septuple has an irregular extension, x and y are never e± of the same quadruple, and the
DKMS 3-cycle occurs in none of them.

## 5. Answer to (2): degrees of freedom

Section 1.4 defines the counts. "Core" means a minimal subset of the relations that explains the same squares
(`structure.explanatory_cores`); the relations outside it are extra coincidences.

| object | relations | dimV (rigorous) | free classes k (rigorous) | cost_opt → δ_opt | cost_Q → δ_Q | core: size, δ_opt, δ_Q | extra coincidences | septuple: δ_opt, δ_Q |
|---|---|---|---|---|---|---|---|---|
| generic almost-septuple | 0 | 7 | 20 | 5 → 2 | 5 → 2 | – | – | 1, 1 |
| seed 1 | 6 | **1** | **0** | 0 → 1 | 1 → 0 | 4, 3, 2 | 2 | 0, −1 |
| seed 2 | 5 | 2 | 1 | 1 → 1 | 2 → 0 | 4, 2, 1 | 1 | 0, −1 |
| seed 3 | 4 | 3 | 4 | 1 → 2 | 2 → 1 | 4, 2, 1 | 0 | 1, 0 |
| DKP a | 5 | **2** | **0** | 0 → 2 | 1 → 1 | 4, 3, 2 | 1 | 1, 0 |
| DKP b | 5 | **2** | **0** | 0 → 2 | 1 → 1 | 4, 3, 1–2 | 1 | 1, 0 |

For comparison, the sextuple patterns (δ_opt; the generic sextuple has 3) are: Gibbs 1999 3, DKMS family 2
(because T(t) is a regular triple; irregular order-3 triples would give 3), seed x-extensions 2, seed
y-extensions 3, DKP ends 2, DKP middle 3.

What the numbers say:
1. **Heuristic bound** (`PROOF_DRAFT`, elementary). Attribute every relation to its last element in a Q-first
   build order.
   * The first three elements contribute at most 1 each.
   * The 4th contributes at most 1 and the 5th at most 0, since it has 4 required pairs and a relation
     covers at most 4.
   * x and y each contribute at most −1. Each has 5 required pairs to Q; a relation covers at most 4 of them,
     and two relations cost 2.

   So **δ_Q ≤ 2 for every relation pattern**. It also shows δ_Q ≤ 1 for septuple patterns whose relations
   never contain both x and y. The enumeration confirms it: the largest δ_Q over all 10,136 classes is 2.
   Regular mechanisms never beat the generic count. What they change is **where** the conditions sit: as
   explicit coincidence equations instead of accidental squares.
2. **Rigorous version.** An almost-septuple of a given type is a rational point of the relation variety V
   (dimension dimV) at which k independent square classes are trivial. For seed 1 and DKP a/b, k = 0: every
   rational point of the curve or surface V with nonzero values is again an almost-septuple (or a septuple),
   provided the seven values stay distinct and nonzero. The seeds carry 0–2 extra coincidences beyond their
   cores, so each lies on a lower-dimensional locus than its core mechanism requires. That is plausibly how
   they were found (by searches through regular constructions).
3. **The septuple condition** x·y+1 = □ lies in no relation of an almost-septuple pattern, because no relation
   contains both x and y. So it adds exactly one square condition:
   * heuristically, δ drops by 1: to −1 or 0 for the observed patterns, and to 1 at best for their cores;
   * rigorously, it is a double cover of V branched along x·y+1 = 0. For DKP a/b this is a double cover of
     a surface, whose rational points are exactly the septuples of that type. For seed 1 it is a double cover
     of a curve, so there are finitely many unless the cover has genus ≤ 1.

## 6. Answer to (3): mechanisms not seen among the known objects

**6.1 Complete enumeration of relation patterns** (`VERIFIED_FINITE_RESULT`; `--patterns 6`).

Vertices are q1..q5, x, y. Hyperedges are R4 and R5 relations that do not contain both x and y. Classes are
taken up to S₅ × S₂, and three necessary conditions are imposed: at most 2 R4 through a triple, at most 2 R5
through a 4-set, and at most 1 R5 through a regular 4-set. The number of classes with 0, 1, …, 6 relations is
1, 4, 20, 92, 454, 1986, 7579. Since δ ≤ 7 − |ℛ| and k = 0 is impossible below 5 relations, the enumeration
is complete for the two optima below. Minimum k by number of relations: 20, 15, 10, 6, 2, 0, 0.

* **δ-optimal, fully explained classes** (x and y each covered on all of Q; δ_Q = 2, δ_opt = 3): **15
  classes**, all with 4 relations. Seen as cores: seed 1 (2 classes) and DKP a/b (2 classes). **Unseen (11):**
  1. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q4,y} R5{q1,q2,q3,q5,x} R5{q1,q2,q4,q5,y}
  2. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q4,y} R5{q1,q2,q3,q5,x} R4{q1,q4,q5,y}
  3. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q4,y} R4{q1,q2,q5,x} R4{q3,q4,q5,y}
  4. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q5,x} R4{q1,q2,q3,y} R5{q1,q2,q4,q5,y}
  5. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q5,x} R4{q1,q2,q3,y} R4{q1,q4,q5,y}
  6. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q5,x} R5{q1,q2,q4,q5,y} R4{q1,q3,q4,y}
  7. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q5,x} R4{q1,q2,q4,y} R4{q3,q4,q5,y}
  8. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q5,y} R4{q1,q2,q4,y} R4{q1,q2,q5,x}
  9. R5{q1,q2,q3,q4,x} R5{q1,q2,q3,q5,y} R4{q1,q4,q5,x} R4{q2,q4,q5,y}
  10. R5{q1,q2,q3,q4,x} R4{q1,q2,q3,y} R4{q1,q2,q5,x} R4{q3,q4,q5,y}
  11. R5{q1,q2,q3,q4,x} R4{q1,q2,q5,x} R4{q1,q3,q5,y} R4{q2,q4,q5,y}

  Classes 1–3 make x and y the two regular extensions e±(q1,q2,q3,q4). Their septuple condition is then
  G(q1,q2,q3,q4) = □: a DKMS condition on a sub-quadruple of Q, so the septuple would contain a DKMS-type
  sextuple.

  Classes 4–7 make x a common regular extension of two quadruples through one triple, i.e. x ~ q4 and
  x ~ q5 on E_{q1q2q3}. Then {q4, q5} = e±(q1,q2,q3,x), and Q ∪ {x} contains a DKMS-type sextuple
  (compare the Gibbs-6 sextuple).

  Classes 8, 9 are type A with a different placement of the two R4s from DKP.

  Classes 10, 11 are type-B relatives of seed 1.
* **Self-squaring classes of largest dimension** (k = 0, 5 relations, dimV = 2): **54 classes**. DKP a and DKP b
  are two of them; **52 are unseen**. By composition: 3 R4 + 2 R5 in 25 classes (19 without and 6 with a
  Q-internal relation; DKP a and DKP b are among the 19), 2 R4 + 3 R5 in 16 (3 with a Q-internal relation),
  1 R4 + 4 R5 in 6, and 4 R4 + 1 R5 in 7. The full list is printed by `--patterns 6`. Each is a
  2-dimensional family of Diophantine configurations *if* its relation variety has non-degenerate rational
  points. Realisability is not tested here.

**6.2 Group-law mechanisms on one hub curve.** Vertices are T = {t1,t2,t3} and u, v, x, y. δ is heuristic;
k and dimV assume the relations are independent.

| mechanism | definition | rel. | dimV | k | δ_Q, δ_opt | status |
|---|---|---|---|---|---|---|
| type A minimal | x ~ v, y ~ u (two R5 through T) | 2 | 5 | 10 | 2, 3 | its core is seed 2 and DKP |
| type B minimal | x ~ u, y ~ S | 2 | 5 | 11 | 1, 2 | its core is seeds 1 and 3 |
| R-path | Q = T ∪ {u, v} with v ~ u (a regular quintuple); x = the other e of T∪{u}; y = the other e of T∪{v}. Q∪{x} and Q∪{y} are sextuples iff G(T∪{u}) = □ and G(T∪{v}) = □ | 3 | 4 | 7 | 2, 2 | unseen |
| DKMS + extension | {T, d, e₊} a DKMS quintuple, x = e₋, y another extension of {T, d, e₊} | 3 (4 with T regular) | 4 (3) | 8 (7) | 2, 2 (1, 1) | unseen; x·y+1 = □ would give a septuple containing a DKMS sextuple |
| order-4 R-cycle | 4R = O: P, P+R, P+2R, P+3R. The 7-set T ∪ {4 points} needs only the two "diagonal" squares G(T∪{x(P)}) and G(T∪{x(P+R)}) | 4 | 3 | – | – | needs a non-degenerate triple with 4R = O; none found (grid, section 0) |

The R-path and the order-4 cycle need conditions G(·) = □ on points of a fixed curve E_T. For fixed T, each
such condition defines a genus-3 cover of E_T (the frozen statement §4), so these mechanisms expect finitely
many points per hub. Only the order-3 case escapes this, because G is then a square identically, and there
the path closes up.

## 7. Recommended families to parametrise (ranked)

1. **The self-squaring DKP surfaces (DKP a, DKP b, and the 52 unseen self-squaring 5-relation classes).**
   The DKP-a surface has an explicit **twin-d chain**:
   * choose a Diophantine triple T′ = {b1, e3, x}. This is a rational 3-fold; the parameters (a, r, m) of
     `structure.order_r_search` will do;
   * impose the twin-d square w² = F₃(T′) + 1 = d₊(T′)d₋(T′) + 1, a double cover. Put {b2, b3} = d±(T′);
   * then b4 = e(b1,b2,b3,x) and y = e(b1,b2,b3,e3) are rational;
   * impose the single equation F₄(b2, b4, e3, y) = 0.

   Every rational point with nonzero, distinct values is an almost-septuple (Q = {b1,b2,b3,b4,e3}; x, y), by
   k = 0. It is a **septuple** iff x·y+1 = □. DKP b is analogous: T′ = {b1, b4, y}, {e2, b3} = d±(T′),
   b2 = e(b3,b4,e2,y), x = d(b2,b4,e2), and one equation F₅(b1,b2,b3,e2,x) = 0.

   Tasks, in order:
   1. write the surface explicitly;
   2. look for fibrations through the known point by rational or positive-rank elliptic curves (fix one of
      b1, e3, x, or one of the parameters a, r, m);
   3. on any such family, the septuple condition is one explicit double cover.

   This is the only route found here on which a septuple is a single square condition on a surface.
2. **The seed-1 curve C₁** (self-squaring, dimV = 1). The chain uses two twin-d's:
   * T₁ = {a1, a5, x} free, with w₁² = F₃(T₁)+1 and {a2, a3} = d±(T₁);
   * T₂ = {a2, a5, x}, with w₂² = F₃(T₂)+1 and a4 = the other d of T₂;
   * y = d(a1,a2,a4);
   * two equations: F₅(a1,a2,a3,a4,x) = 0 and F₄(a2,a3,a5,y) = 0.

   If C₁ has genus 0 (or genus 1 with positive rank), there are infinitely many seed-1-type almost-septuples.
   The septuple condition is then **one explicit curve**, which is the stated goal of SG3. If the genus is
   ≥ 2, seed 1 is essentially sporadic. The same computation applies to the double-E4E4 core (dimV 3, k 4),
   which is less constrained.
3. **Type-A hub search** (computational; covers 3 of the 5 known objects).
   * For hub triples T of rank ≥ 4, enumerate u, v ∈ S + 2E_T(Q) up to a canonical-height bound, e.g. with
     `src/p02/extend.py`'s coset enumerator.
   * Set x = x(P_v ± R) and y = x(P_u ± R), 4 sign choices, and test u·v+1, u·x+1, v·y+1 exactly.

   Every hit is an almost-septuple; run it through the census to see which extra relations it carries.
   N points cost N² × 4 × 3 square tests. Also test x·y+1.
4. **The seed-2 surface** (dimV 2, k 1): a double cover of a twin-d chain. Then **seed 3's 3-fold** (dimV 3,
   k 4).
5. **DKMS-based extensions** (unseen). For the family sextuples T(t) ∪ {d, e₊, e₋} (rank-1 t, points d), the
   extensions of the quintuple {T, d, e₊} other than e₋ are 2 accidental squares on an explicit 2-parameter
   family. The extension engine can search them per (t, d). A hit y with y·e₋+1 = □ would be a septuple.
6. **R-path** (unseen): two DKMS-type quadruples T∪{u}, T∪{v} sharing the regular quintuple T∪{u, v}. The
   genus-3 obstruction applies per hub, so it is worth trying only together with extra relations.
7. **Order-4 R-cycle**: only if a non-degenerate triple with a²bc − ab²c − abc² − 2bc − 1 = 0 (and its
   permutations) is found. None was found in 6,405 grid pairs, and the known Z/2×Z/8 triple of the tests,
   {−4/3, −7/12, 3/4}, has a zero square and R of order 2.

## 8. Verification record

* Both repository verifiers ran on every object of this census (`structure.certificates()`, 37
  certificates; `gcc -O2 -std=c99 -o /tmp/p02_verify verifiers/p02_verify.c -lgmp`):
  * 21 sextuples, `--size 6 --strict`: ACCEPT from both, no zero squares;
  * the 11 quintuples Q_G ∪ {e_i} and Q_D ∪ {e_i}, `--size 5 --strict`: ACCEPT from both;
  * the 5 almost-septuples, `--size 7`: REJECT from both, with `nonsquare_list` = [[6,7]] exactly.

  SHA-256 of the three input files (JSON lines, 5-, 6- and 7-element objects):
  1d1c73c9…afe, 2e53b405…30e, 0c4fbe31…0c9. The test `TestVerifiers.test_every_certificate` repeats this.
* No new numerical object (tuple) is claimed in this note. The grid search found only known T(t) triples.
* Tests: `python3 tests/p02/test_structure.py` gave 31 tests OK, on 2026-09-24 about 19:05 UTC, PARI 2.15.4 /
  cypari2 1.14.0, sympy, gcc and GMP present. They re-derive:
  * every relation list with independent code (own square test, own d±/e± formulas);
  * every extension list, the S₅ symmetry and all 10 splits;
  * the group-law statements on random triples and on the hubs;
  * the type digests and groups, and invariance under relabelling;
  * the Jacobian ranks with dual numbers on Dujella's split forms;
  * the DP costs against brute force over all 7! orders;
  * the calibration, the cores, and the counts of the hypothetical mechanisms;
  * the pattern enumeration (complete by brute force up to 3 relations; 15 optimal classes, 4 seen, at 4
    relations);
  * the ranks of the hub triples;
  * both verifiers.

## 9. Caveats

* δ is a heuristic. The frozen statement §4 shows how an elliptic fibre with an extra square turns into a
  genus-3 curve, which is where such counts can be optimistic. dimV and k are rigorous. But "self-squaring"
  only says that the almost-septuples of a type are exactly the rational points of V; it says nothing about
  how many rational points V has.
* The pattern enumeration uses only necessary consistency conditions. A pattern class being "plausible" does
  not mean that its relation variety has non-degenerate rational points, or even real points of the expected
  dimension.
* Ranks rely on PARI's `ellrank` upper bounds (2-descent); heights are PARI floating point.
* Families are only a lens. The census is exact for the 28 objects (21 sextuples, 5 almost-septuples, 2
  quadruples with their extensions), and nothing is claimed about objects outside `known.py`.
