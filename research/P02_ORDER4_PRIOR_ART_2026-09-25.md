# P02 prior-art audit: order-4 R, Z/2×Z/8 triples and 19/21 seven-sets (2026-09-25)

**Session:** branch `claude/optimistic-babbage-asvdof`, the skeptical-verifier stage of the P02 order-4 prior-art
check.
**Timing.** The three search angles ran on 2026-09-25 (evening UTC) and 2026-09-26 (about 00:05–00:20 UTC). The
skeptical verifier re-fetched and checked everything on **2026-09-26, 00:25–00:50 UTC**. The file name keeps the
workflow date.
**Scope.** Only literature and openness. No repository file other than this one was changed. Nothing was posted or
published anywhere. **No novelty is claimed:** the strongest label used is `NO_PRIOR_STATEMENT_FOUND_2026-09-25`.

**Labels:**
* `PRIOR_ART_FOUND`: the statement is in a primary source the verifier read.
* `PARTIAL_PRIOR_ART`: the ingredients, or a special case, are in print.
* `NO_PRIOR_STATEMENT_FOUND_2026-09-25`: nothing found in the sources listed. This is not a novelty claim.
* `NOT_CHECKABLE_OFFLINE`: the source exists but could not be read.
* `OPEN_CONFIRMED_AS_OF_2026-09-25`: openness, from `prompts/00_NOVELTY_AND_OPENNESS_GATE.md`.

**Evidence levels, used in every table:**
* **VF**: primary source fetched and read by the verifier on 2026-09-26. Quotes come from the verifier's own text
  extraction.
* **SF**: fetched by a searcher only.
* **SN**: search-engine snippet only.
* **BL**: blocked or unavailable.
* **MEM**: background memory, UNVERIFIED.

---

## 0. Verdicts

| item | verdict | one-line reason |
|---|---|---|
| (a) triples whose curve has Z/2×Z/8 torsion; the order-4 case of R | `PRIOR_ART_FOUND` | Covered below. |
| (b) an order-4 R makes the R-orbit of a coset point a 4-cycle, giving T ∪ {4 points} with 19/21 squares, where only the two "diagonals" can fail | `NO_PRIOR_STATEMENT_FOUND_2026-09-25` for the statement; `PARTIAL_PRIOR_ART` for its ingredients | Every ingredient is published (DKMS 2017 §2, Prop. 1 and Remark 5; the Dujella–Mikić 2020 criterion; Dujella 1997/2001 for the R-translation). The consequence itself was not found. It is a short corollary of those ingredients. **19/21 seven-sets as such are elementary** (§3.2). |
| (c) other publicly known 20/21 sets | `PRIOR_ART_FOUND` | Covered below. |
| (d) explicit searches for the diagonal conditions | `NO_PRIOR_STATEMENT_FOUND_2026-09-25` | No published search of x(P)x(P+2R)+1 or x(P+R)x(P+3R)+1 was found. |
| Q2: is a rational Diophantine septuple still unknown? | `OPEN_CONFIRMED_AS_OF_2026-09-25` | Covered below. |
| extra: the team's symmetric criterion 1/(1+AB) + 1/(1+AC) = 1/(1+BC) | `PRIOR_ART_FOUND` in substance | It is an algebraic reformulation of the Dujella–Mikić factor: its numerator equals (1+BC)² − BC(A−B)(A−C) exactly (sympy). This exact form was not seen in print. |
| extra: non-regular order-4 triples, e.g. T₀ = {−64/255, 119/120, 225/136}, and the team's Γ-family | curve of T₀: `PRIOR_ART_FOUND`; the order-4 inducing triples: `NO_PRIOR_STATEMENT_FOUND_2026-09-25` | E_{T₀} is Q-isomorphic to the Dujella–Peral §5 curve at w = 3, where 2w⁴+4w³+2w²+1 = 17² (§3.1). T₀ is the first Γ member; the verifier did not test the other Γ members' curves. Dujella–Mikić's criterion covers all order-4 triples implicitly; only the regular subfamily is worked out in print. |

**Details for the rows marked "covered below":**
* **(a)** The published results:
  * Dujella 2007 and Campbell–Goins: every Z/2×Z/8 curve over Q is induced by a triple. In that family ab = −1,
    so R is 2-torsion.
  * Dujella–Mikić 2014 (Remark 4) prints a positive Z/2×Z/8 example. The verifier checked that, after scaling, it is
    exactly the order-4 regular "6P" triple.
  * Dujella–Peral 2019 §5 builds the regular order-4 family. It forces the point with x = 1/abc to have order 4, so
    −4r⁴+4r²+1 = □, on Y² = X³+X²+X+1.
  * Dujella–Mikić 2020, Lemma 1(iii), gives the criterion "S is of order 4 iff …(ab+1)² − ab(c−a)(c−b)…". Its
    §3 draws the consequence Z/2×Z/8, and its §4 has the regular family.
  * The team's first regular member {−36/35, 49/60, −85/84} is the point r = −2/5 of that quartic.
* **(c)** Dujella's `ratio.html` lists **18** quintuples with two sextuple extensions: Gibbs 2016 (3) and DKP 2018
  (12 mixed-sign, 3 positive). It also lists a DKP quadruple with three sextuple extensions. Rathbun's Zenodo table
  (2024) gives **33** such pairs. The union is **34 distinct 20/21 sets up to global sign**, all re-verified exactly.
  None contains an order-4 triple. The README's "5" is an undercount.
* **Q2** Dujella's open-problems list, dated **2026-09-18** (server Last-Modified 2026-09-18 16:48 GMT), still has
  "Problem 3.2. Is there any rational Diophantine septuple?" without the [Solved] tag. Other items in the same list
  are tagged [Solved] in 2026. His reference list (Last-Modified 2026-09-24) records no septuple. The 2026 talks and
  papers say "No rational Diophantine septuple is known". No contrary claim was found on arXiv, MathOverflow,
  Math.SE, viXra or the web.

---

## 1. The claim audited, and a notation map

T = {a, b, c}, r² = ab+1, s² = ac+1, t² = bc+1, E_T : y² = (ax+1)(bx+1)(cx+1), **S = (0,1)**,
**R = (1/abc, rst/abc)**. Dujella's letters differ:

| our letter | Dujella 2001 (JTNB), DKMS 2017, Dujella–Mikić 2020 | Dujella 2007 (Glasnik), monic model | Dujella–Peral 2019 |
|---|---|---|---|
| S = (0, 1) | P = [0, 1]; monic P′ = [0, abc] | P = [0, abc] | – |
| R = (1/abc, rst/abc) | **S** = [1/abc, rst/abc]; monic S′ = [1, rst] | **Q** = [1, rst] | "the point with the first coordinate 1/abc" |
| a half of R | R (S = [2]R) | R (Q = 2R) | – |

In Dujella's letters the observation reads as follows. If S′ has order 4, then for T ∈ P + 2E(Q) the points T, T+S,
T+2S, T+3S form a cycle. The 7-set {a, b, c, x(T), x(T+S), x(T+2S), x(T+3S)} satisfies all conditions except possibly
x(T)x(T+2S)+1 and x(T+S)x(T+3S)+1. That makes 19/21.

---

## 2. Findings with evidence

### 2.1 (a) Z/2×Z/8 torsion and the order-4 case: `PRIOR_ART_FOUND`

All VF: the verifier fetched the files and re-extracted the text on 2026-09-26.

1. **Dujella, Glas. Mat. 42 (2007) 3–18, arXiv:0705.1875.**
   * "It is easy to verify that Q = 2R". For {a, b, a+b+2r}: "2P = −2R".
   * For ab = −1: "It is easy to see that 2P = Q = T3". In that family our R is 2-torsion and our S has order 4.
   * §6: "our elliptic curve will have the torsion group isomorphic to Z/2Z × Z/8Z if some of the points P, P + T1,
     P + T2, P + T3 is a double point". Also "every such curve is induced by a Diophantine triple. This fact has
     been independently proved by Campbell and Goins".
2. **Dujella, JTNB 13 (2001) 111–124** (Numdam PDF and author preprint `ja99.pdf`).
   * Prop. 1 (2-descent), then "x(P + S) = d− and x(P − S) = d+".
   * Theorem 1: "for the points T ± S = (u, v) it holds that x · u + 1 is a square".
   * Theorem 2: for positive integers a < b < c, "E′(Q)tors ≅ Z/2Z × Z/2Z or Z/2Z × Z/6Z".
   * Remark 4: if "c = a + b + 2r, then the direct computation shows that 2P = −S". So on regular triples our R is
     ∓2·(our S).
3. **Dujella, Acta Arith. 81 (1997) 69–79** (author's copy `pdf/acta2.pdf`).
   * Theorem 1 is the regular extension of a D(q²)-quadruple, with "x_i x5 + q² … square".
   * JTNB 2001 derives its Theorem 1 from "[8, Theorem 1]", which is this paper.
   * DKMS cite the fact x(T)x(T±S)+1 = □ as "[6, Proposition 2]". In the author's copy, Prop. 2 is about zero
     extensions instead. This is a numbering mismatch; the published journal version was not read.
4. **Dujella–Mikić, An. Şt. Univ. Ovidius Constanţa 22 (2014) 79–90** (author's copy `pdf/dtuplestorsion.pdf`).
   * Corollary 4: D(1)-triples of positive integers have torsion Z/2×Z/2 or Z/2×Z/6.
   * Remark 4: "there are examples with torsion group Z/2Z × Z/8Z, e.g. for the D(52208405404435206419201940²)-triple
     {3871249317729019929807383; 101862056999203416732147408; 217448139952121636379025175}".
   * **Verifier's check:** dividing by n = 52208405404435206419201940 gives exactly the Dujella–Peral/Mikić "6P"
     triple. R has order 4 on it and it is regular (§3.1). So the first positive regular order-4 triple was in print
     in 2014. The construction itself was described in 2019 and 2020.
5. **Dujella–Peral, RACSAM 113 (2019) 791–806, arXiv:1712.02082v2, §5.**
   * "every elliptic curve over Q with torsion Z/2Z × Z/8Z is induced by a Diophantine triple".
   * A positive family with Z/2×Z/8 and positive rank, needing 2w⁴+4w³+2w²+1 = □, "equivalent to the family C13"
     of Lecacheux. The verifier checked w = 26/89, 3 and −2/7: these triples are regular and R has **infinite**
     order.
   * "The construction starts with the triple {a, b, c}, where b = (r²−1)/a, c = a+b+2r, and we force the point with
     the first coordinate 1/abc to be of order 4. The condition becomes −4r⁴ + 4r² + 1 = square … Y² = X³+X²+X+1
     with rank 1 and the generator P = [0, 1]. The first multiple of P producing the triple with positive elements
     is 6P (the next is 11P)".
   * The candidate is credited to "[10, 22]", that is Dujella–Mikić 2014 and Mikić's thesis.
   * Nothing is said about tuple extension or septuples.
6. **Dujella–Mikić, Rad HAZU Mat. Znan. 24 (2020) 29–37, arXiv:2005.11666.**
   * Lemma 1(iii): "The point S is of order 4 if and only if ((ab+1)² − ab(c−a)(c−b))(…)(…) = 0". As extracted, the
     printed statement repeats ab(c−a)(c−b) in all three factors, apparently a typo. The proof: "Let us assume that
     2S′ = C′ (other two cases are completely analogous) … (ab + 1)² = ab(c − a)(c − b)".
   * §3: "It remains the case when the point S is of order 4. Then the point R, such that 2R = S is of order 8 and
     therefore the torsion group of E is Z/2Z × Z/8Z".
   * §4: with b = (r²−1)/a and c = a+b+2r, the discriminant "1 + 4r² − 4r⁴" must be a square, giving "E1 : Y² = X³ +
     X² + X + 1 with rank 1". 11P gives a positive triple whose curve has rank 0 (Fisher's descent, Magma).
   * "The triple … is regular, i.e. c = a + b ± 2r if and only if S = ∓2P".
   * No extension or septuple remark.
7. **Related, but a different setting or a negative result:**
   * Dujella–Soydan, Proc. Japan Acad. 98 (2022), arXiv:2105.07293: curves induced by *quadruples* with torsion
     Z/2×Z/k for k = 2, 4, 6, 8.
   * Adžaga, arXiv:2608.01057 (Aug 2026): regular *integral* triples have torsion Z/2×Z/2. For one family,
     "E_k(Q)tors contains neither Z/2Z × Z/4Z nor Z/2Z × Z/8Z".
   * Dujella's open-problems list (2026-09-18), note after Problem 3.13: "every elliptic curve over Q with torsion
     subgroup Z/2Z × Z/8Z is induced by a rational Diophantine triple". Problem 2.3 lists infinite rank-≥1 Z/2×Z/8
     families (Atkin–Morain 1993, Kulesz 1998, Lecacheux 2002, Campbell–Goins 2003, Rabarison 2008).
8. **Book.** Dujella, *Diophantine m-Tuples and Elliptic Curves* (Springer DEVM 79, 2024). The table of contents
   (VF, author's page) has "3.2 Rational Diophantine sextuples via points of order 3", "3.6.5 Torsion group
   Z/2Z × Z/8Z" and "3.7 Rank zero elliptic curves induced by rational Diophantine triples". The text itself is
   `NOT_CHECKABLE_OFFLINE`: the Springer chapter redirects to a login.

**The team's claims under (a):**
* The criterion (1+BC)² = BC(A−B)(A−C) is Dujella–Mikić 2020, Lemma 1(iii).
* R of order 4 ⇒ E_T(Q)_tors = Z/2×Z/8 is Dujella–Mikić 2020 §3.
* The regular order-4 triples on s² = −4r⁴+4r²+1, with E1 of rank 1, are Dujella–Peral 2019 §5 and Dujella–Mikić
  2020 §4.
* That the explicit half R′ of R is rational is Dujella 2007 ("Q = 2R") and DKMS ("S = [2]R").
* They must be attributed and must not be presented as new.

### 2.2 (b) The 19/21 R-orbit statement: `NO_PRIOR_STATEMENT_FOUND_2026-09-25` (ingredients `PARTIAL_PRIOR_ART`)

**Closest published text (VF, DKMS, IMRN 2017, arXiv:1507.00569v3 and author PDF `infsextuples.pdf`):**
* §2: "the union of these two quintuples, {a, b, c, x(T − S), x(T), x(T + S)}, is 'almost' a rational Diophantine
  sextuple. Assuming that T, T ± S ∉ {O, ±P}, the only missing condition is x(T − S)x(T + S) + 1 = □".
* Lemma 1 then closes it with [3]S′ = O.
* Remark 3: 3S = O gives Z/2×Z/6.
* Remark 5: "It seems unlikely that a construction based on the application of Proposition 1 could be used to obtain a
  rational Diophantine septuple. The point S′ = [1, rst] must be of order 3 …, which makes it unsuitable for
  extending the given triplet to the septuple (at least with our approach), since the natural choice for extending
  the set, the number x(T + 2S′), is already in the set (it is equal to x(T − S′))".

**Not found anywhere:** the order-4 variant, in which x(T+2S′) is new and closes a 4-cycle; the count 19 of 21; the
phrases "two missing conditions" or "diagonal". The sources checked are listed in §4 (about 45 documents, 34 of them
VF with full-text keyword scans) and §5 (about 190 queries in all).

**Caveats that any write-up must carry:**
1. **Immediacy.** The statement follows in a few lines from DKMS §2 and Prop. 1 (adjacent pairs), the 2-descent coset
   (T-pairs), and the order-4 triples of Dujella–Mikić 2020 and Dujella–Peral 2019. Experts may regard it as implicit
   in Remark 5.
2. **19/21 is cheap by itself** (verifier's own reasoning, checked exactly). Take any rational Diophantine sextuple and
   add the regular fifth element of one of its sub-quadruples (Dujella 1997, Theorem 1). This generically gives a
   7-set with exactly 19/21, whose two missing pairs **share a vertex**. Checked on:
   * Gibbs' 1999 sextuple: 23 of 23 non-degenerate extensions are 19/21;
   * the DKMS family at t = 2, 3 and 1/5: 15 of 15 each.

   Since there are infinitely many sextuples (DKMS), "infinitely many 7-sets with 19/21" is **not** a meaningful
   claim on its own. What distinguishes the order-4 construction:
   * its two missing pairs are **disjoint** (complement 2K₂);
   * the 7-set contains **no** sextuple;
   * it is a triple plus a circular Diophantine 4-tuple, in the sense of Lasić's "circular Diophantine m-tuple",
     whose members each extend T;
   * each diagonal alone is a one-condition route to a 20/21 set.
3. **Not checkable.** The 2024 book (§3.2, §3.6.5) and Mikić's 2014 thesis (in Croatian) could not be read (§6).
   Either might contain an order-4 remark.

### 2.3 (c) Other known 20/21 sets: `PRIOR_ART_FOUND`

All VF, exact re-verification by the verifier (`ratio_check.py`, `zen_check.py`, `union_check.py`).

* **`ratio.html`** (Last-Modified 2024-08-20) lists 18 quintuples with two sextuple extensions:
  * Gibbs 2016: 3;
  * "In 2018, Dujella, Kazalicki & Petricevic found many examples with mixed signs": 12;
  * "and also three examples with positive elements": 3.

  All 18 seven-sets are exactly 20/21. The page also lists the DKP quadruple {11825/2016, 51200/693, 9163/92160,
  497/990} with three sextuple extensions. Its 8-set has 25/28; its 7-subsets are two at 20/21 and two at 19/21,
  where the two missing pairs share a vertex.
* **Rathbun**, *The search for Diophantine sextuples and a possible septuple* (PDF created 2024-09-12): "33 pairs of
  Diophantine sextuples are known which share a common quintuple". The Zenodo table (doi 10.5281/zenodo.13362704,
  2024-08-22) has 2001 sextuples, all valid. It has exactly 33 quintuples with two sextuple extensions. All 33
  seven-sets are exactly 20/21, and 11 are single-signed.
* **Union up to global sign: 34 distinct almost-septuples.** The overlap is 17. The DKP-quadruple 20/21 sets are
  already among Rathbun's 33.
* **None of the 34 contains an order-4 triple** (35 sub-triples each were tested with the criterion).
* None of the 39,490 distinct triples inside Rathbun's 2001 sextuples is an order-4 triple. His header annotates 263
  Z6×Z2 triples, 17 Z4×Z2 triples and no Z8×Z2 triple.
* The open-problems list (2026-09-18, Problem 3.3) still cites only "Gibbs (2016) and Dujella-Kazalicki-Petričević
  (2018)".
* No other 20/21 set was found. In particular, no 20/21 set arising from an R-cycle is known.

### 2.4 (d) Searches for the diagonal conditions: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`

No paper, talk, web page or data set that was read, or found by search, tests x(P)x(P+2R)+1 or x(P+R)x(P+3R)+1.

Own remark, not literature. On the monic model, S′ = [1, rst] is our R. Then [2]S′ = T_A = (−BC, 0), and DKMS
Prop. 1 with Q = [2]S′ forces 1 − BC·x(P)x(P+2R) = □ automatically.
The verifier checked this on T₀ with P = 3S, 5S and 7S: the companion is a square every time, and 1 + u is never a
square. Here BC = ac = −120/289 and 2R′ = (120/289, 0).

### 2.5 Q2, openness: `OPEN_CONFIRMED_AS_OF_2026-09-25`

**Primary sources (VF):**
* `open2.pdf`, "September 18, 2026". "Problem 3.2. Is there any rational Diophantine septuple?" has no [Solved]
  tag, whereas Problems 1.2, 3.9, 4.3 and 5.6–5.9 carry [Solved] with 2026 solutions. The README cites the
  2026-03-28 version, which is superseded.
* Dujella's reference list `ref.html` (Last-Modified 2026-09-24): the only "septuple" is in Rathbun's title. Its 2026
  entries (Wildner, Adžaga, Andrašek, Jurasić, "Seven squares from three numbers", and others) contain no septuple
  claim.
* Talks: Bilecik, 2026-01-13: "Open question: Is there any rational Diophantine septuple?". Debrecen, 2026-05-22:
  "No rational Diophantine septuple is known."
* Papers:
  * DKP, arXiv:2604.08729 (Apr 2026): "No example of a rational Diophantine septuple is currently known". This is the
    exotic-triples paper; beware the name clash.
  * Andrašek–Kazalicki–Vlah, arXiv:2604.19140: "No examples of rational Diophantine septuples are known."

**Searches:**
* arXiv metadata search, 2026-09-26: "Diophantine septuple" gives 0 results. "septuple" gives 102 results; 5 are in
  math categories, none about Diophantine tuples.
* arXiv math.NT listings for 2026-09-21 to 09-25 contain no m-tuple paper.
* StackExchange API: no MathOverflow or Math.SE thread on septuples. MO 233538, 233367 and 450685 were read through
  the API.
* Web searches: no claim, including on viXra and ResearchGate.
* The Zagreb conference "Diophantine m-tuples and related problems IV" page says "we have decided to postpone the
  conference until next year", so there are no conference abstracts to check.

**Limits:**
* arXiv search covers metadata only, not full text.
* The mathoverflow.net site filter of WebSearch is blocked; the SE API was used instead.
* Google Books API: quota exhausted (HTTP 429).

---

## 3. Verifier's own exact checks

Scripts are in the scratchpad `verifier_pa/`. They use Fraction arithmetic and are independent of `src/p02`.

### 3.1 `o4check.py`, `dp_w3.py`, `gamma_vs_dp.py`

| triple | order(R) | order(R/2) | order(S) | regular | criterion holds with A = | 19/21 test |
|---|---|---|---|---|---|---|
| T₀ = {−64/255, 119/120, 225/136} | 4 | 8 | ∞ (no order ≤ 16) | no | 119/120 | P = 3S and P = 5S: 7 distinct nonzero elements, exactly 19/21, failing pairs exactly (d₀,d₂) and (d₁,d₃) |
| {−36/35, 49/60, −85/84} | 4 | 8 | **8** | yes (r = −2/5; 1+4r²−4r⁴ = (31/25)²) | −85/84 | cycles from 3S and 5S are degenerate (repeated elements), because S is torsion |
| Dujella–Peral/Mikić 6P triple (= Dujella–Mikić 2014 Remark 4 after scaling) | 4 | 8 | 8 | yes | c | degenerate from multiples of S |
| Dujella–Peral w-family at w = 26/89, 3, −2/7 | ∞ | – | ∞ | yes | none | – |

* **Torsion.** R/2 of order 8 and full 2-torsion give Z/2×Z/8 ⊆ E(Q)_tors, with equality by Mazur. On regular
  order-4 triples S is torsion. Non-degenerate 4-cycles there need rank E_T(Q) ≥ 1, which is why Dujella–Mikić could
  use this family to find rank 0.
* **The curve of T₀ is in the Dujella–Peral family.** j(E_{T₀}) = j(E_w) has the rational solutions
  w ∈ {3, −4, −2/7, −5/7}. At all four, 2w⁴+4w³+2w²+1 is a square: 289, 289, 2601/2401 and 2601/2401. The twist
  test gives u² = (34/23)², so the curves are **Q-isomorphic** to Dujella–Peral's w = 3 curve.
* That curve is induced there by the regular triple {2023/1380, −128/345, 225/92}, on which R has infinite order.
  So the curve is prior art. The order-4 triple T₀ inducing it was not found in print.

### 3.2 `trivial19.py`, `trivial19_dkms.py`

Sextuple plus the regular extension of a sub-quadruple gives 19/21 with two missing pairs that share a vertex (§2.2,
caveat 2).

### 3.3 `companion.py`

Covers the companion condition of §2.4.

### 3.4 The criterion is a reformulation

Numerator of 1/(1+AB) + 1/(1+AC) − 1/(1+BC) = −A²BC + AB²C + ABC² + 2BC + 1 = (1+BC)² − BC(A−B)(A−C) (sympy).

---

## 4. Sources

VF items were fetched on 2026-09-26. Their SHA-256 values are listed in §7.

| # | citation | URL | access | what it says (short quotes) | overlap with our observation |
|---|---|---|---|---|---|
| 1 | Dujella–Mikić, *Rank zero elliptic curves induced by rational Diophantine triples*, Rad HAZU Mat. Znan. 24 (2020) 29–37; arXiv:2005.11666 (24 May 2020) | https://arxiv.org/abs/2005.11666 | VF | Lemma 1(iii): "The point S is of order 4 if and only if ((ab+1)² − ab(c−a)(c−b))…"; proof: "(ab + 1)² = ab(c − a)(c − b)". §3: "It remains the case when the point S is of order 4 … Z/2Z × Z/8Z". §4: "1 + 4r² − 4r⁴" square, "E1 : Y² = X³ + X² + X + 1 with rank 1"; 11P gives rank 0. No extension remark. | partial (criterion, torsion, regular family) |
| 2 | Dujella–Peral, *Elliptic curves induced by Diophantine triples*, RACSAM 113 (2019) 791–806; arXiv:1712.02082v2 (22 Feb 2018) | https://arxiv.org/pdf/1712.02082 | VF | §5: "we force the point with the first coordinate 1/abc to be of order 4. The condition becomes −4r⁴ + 4r² + 1 = square … Y² = X³+X²+X+1 with rank 1 … 6P (the next is 11P)". Candidate credited to "[10, 22]". w-family ≡ Lecacheux C13 (R of infinite order). No septuple use. | partial (regular order-4 family) |
| 3 | Dujella–Mikić, *On the torsion group of elliptic curves induced by D(4)-triples*, An. Şt. Univ. Ovidius Constanţa 22 (2014) 79–90 (author's copy) | https://web.math.pmf.unizg.hr/~duje/pdf/dtuplestorsion.pdf | VF | Cor. 4: positive-integer D(1)-triples have Z/2×Z/2 or Z/2×Z/6. Remark 4: "there are examples with torsion group Z/2Z × Z/8Z" for a D(n²)-triple of positive integers. Verifier: after scaling this is the 6P order-4 regular triple. | partial (first printed positive order-4 triple) |
| 4 | Dujella, *On Mordell-Weil groups of elliptic curves induced by Diophantine triples*, Glas. Mat. 42 (2007) 3–18; arXiv:0705.1875 | https://arxiv.org/pdf/0705.1875 | VF | "Q = 2R"; for {a, b, a+b+2r}, "2P = −2R"; for ab = −1, "2P = Q = T3"; §6 Z/2×Z/8 family and "every such curve is induced by a Diophantine triple … independently proved by Campbell and Goins". | partial (Z/2×Z/8 via triples, but with R of order 2) |
| 5 | Dujella–Kazalicki–Mikić–Szikszai, *There are infinitely many rational Diophantine sextuples*, IMRN 2017(2) 490–508; arXiv:1507.00569v3; author PDF infsextuples.pdf | https://arxiv.org/pdf/1507.00569 | VF | Prop. 1; "'almost' a rational Diophantine sextuple … the only missing condition is x(T − S)x(T + S) + 1"; Lemma 1 ([3]S′ = O); Remark 3 (Z/2×Z/6); Remark 5 (order 3 "unsuitable … x(T + 2S′) is already in the set"). No order-4 case. | partial (mechanism; closest text) |
| 6 | Dujella, *Diophantine m-tuples and elliptic curves*, J. Théor. Nombres Bordeaux 13 (2001) 111–124 | http://www.numdam.org/item/JTNB_2001__13_1_111_0.pdf (and preprint https://web.math.pmf.unizg.hr/~duje/pdf/ja99.pdf) | VF | Prop. 1 (T − P ∈ 2E(Q)); "x(P + S) = d− and x(P − S) = d+"; Thm 1 "x · u + 1 is a square"; Thm 2 (torsion for positive integers); Remark 4 "2P = −S" for c = a+b+2r. | partial (R-translation fact) |
| 7 | Dujella, *On Diophantine quintuples*, Acta Arith. 81 (1997) 69–79 (author's copy) | https://web.math.pmf.unizg.hr/~duje/pdf/acta2.pdf | VF (author's copy; matwbn journal PDF not read) | Thm 1: regular extension x5 with "x_i x5 + q² … square"; Prop. 2 concerns zero extensions (DKMS's "[6, Proposition 2]" does not match this copy's numbering). | partial (algebraic origin of R-translation) |
| 8 | L. Lasić, Appendix "Circular Diophantine m-tuples", in Kazalicki–Naskręcki, *Diophantine triples and K3 surfaces*, JNT 236 (2022); arXiv:2101.11705 | https://arxiv.org/pdf/2101.11705 | VF | "Definition 4.4. A sequence of m rational numbers (a1, …, am) is called a circular Diophantine m-tuple if a_{i−1}a_i + 1 is a perfect square"; parametrisation. No triples-and-torsion link. | partial (the name for the 4-cycle structure only) |
| 9 | Dujella, *Open problems on Diophantine m-tuples and elliptic curves*, dated September 18, 2026 | https://web.math.pmf.unizg.hr/~duje/pdf/open2.pdf | VF (Last-Modified 2026-09-18 16:48:22 GMT) | Problems 3.2 (septuple) and 3.3 (infinitely many almost septuples) are open; 2.2 and 2.3 (Z/2×Z/8 ranks) are open; the 3.13 note says every Z/2×Z/8 curve is induced by a rational triple. Nothing on order-4 R or 19/21. | none |
| 10 | Dujella, *5. Rational Diophantine m-tuples* | https://web.math.pmf.unizg.hr/~duje/ratio.html | VF (Last-Modified 2024-08-20) | "still not known whether there exist any rational Diophantine septuple (7-tuple)"; 18 two-extension quintuples; DKP quadruple with three extensions. | none (Q1c prior art) |
| 11 | Rathbun, *The search for Diophantine sextuples and a possible septuple* (PDF, 2024-09-12) | http://www.numbertheory.org/ntw/pdfs/search_for_Diophantine_sextuples.pdf | VF (HTTP 200 on 2026-09-26; a searcher's 503 was transient) | "33 pairs of Diophantine sextuples are known which share a common quintuple"; "It remains an open question if a Diophantine septuple exists". | none |
| 12 | Rathbun, *2001 Diophantine Sextuples of Low Height*, Zenodo 10.5281/zenodo.13362704 (2024-08-22) | https://zenodo.org/records/13362704 | VF (record and data file) | 2001 sextuples; header: 263 Z6×Z2 triples, 17 Z4×Z2, rest Z2×Z2. Verifier: 33 pairs, all 20/21; 0 order-4 triples. | none |
| 13 | Gibbs, *A Survey of Rational Diophantine Sextuples of Low Height*, viXra:1610.0016v1 (2016) | https://www.vixra.org/pdf/1610.0016v1.pdf | VF | "Three examples of near-septuples … fails … only in one pair"; Z2×Z6 relation noted; no Z2×Z8. | none |
| 14 | Gibbs, *Regular Rational Diophantine Sextuples*, viXra:1609.0425v2 (2016) | https://vixra.org/pdf/1609.0425v2.pdf | VF | Explains "why there is no generalisation to septuples" of the regularity identities; no torsion or order-4 content. | none |
| 15 | Dujella, slides *Diophantine m-tuples and elliptic curves*, Bilecik, 2026-01-13 | https://web.math.pmf.unizg.hr/~duje/pdf/bilecik2026.pdf | VF | "Open question: Is there any rational Diophantine septuple?"; the DKMS almost-sextuple; "D. & Mikić (2014): … m = 2 and m = 4 are not possible"; every Z/2×Z/8 curve induced (D. 2007, Campbell & Goins). | none |
| 16 | Dujella, slides *Four (and seven) squares from three numbers*, Debrecen, 2026-05-22 | https://ntrg.math.unideb.hu/Dujella2026talk.pdf | VF | "No rational Diophantine septuple is known." | none |
| 17 | Dujella, slides (Congo 2024) and *What is a Diophantine m-tuple?* (Notices, 2016) | https://web.math.pmf.unizg.hr/~duje/pdf/congo2024.pdf, https://web.math.pmf.unizg.hr/~duje/pdf/notices-dtuples.pdf | VF | Almost septuples; order-4 points only on auxiliary curves; Notices: "No example of a rational Diophantine septuple is known." | none |
| 18 | Dujella–Kazalicki–Petričević, *Seven squares from three numbers*, arXiv:2604.08729 (9 Apr 2026) | https://arxiv.org/pdf/2604.08729 | VF | "No example of a rational Diophantine septuple is currently known." Exotic triples (a+1, …, abc+1). | none (name clash) |
| 19 | Andrašek–Kazalicki–Vlah, *Quartic rational Diophantine quadruples and the Euler surface*, arXiv:2604.19140 | https://arxiv.org/pdf/2604.19140 | VF | "No examples of rational Diophantine septuples are known." | none |
| 20 | Adžaga, *Arithmetic of elliptic curves induced by regular Diophantine triples*, arXiv:2608.01057 (2 Aug 2026) | https://arxiv.org/abs/2608.01057 | VF | Integral regular triples have torsion Z/2×Z/2; "E_k(Q)tors contains neither Z/2Z × Z/4Z nor Z/2Z × Z/8Z" for its family. | none |
| 21 | Dujella–Soydan, *On elliptic curves induced by rational Diophantine quadruples*, Proc. Japan Acad. 98 (2022); arXiv:2105.07293 | https://arxiv.org/pdf/2105.07293 | VF | Quadruple-induced curves with Z/2×Z/k, k = 2, 4, 6, 8. | none |
| 22 | Dujella–Kazalicki, *More on Diophantine sextuples* (2017), arXiv:1609.06986; DKP arXiv:1903.02805, 1904.00348, 2403.17959, 2011.01684; Dujella–Kazalicki, finite fields (finite.pdf) | https://arxiv.org/pdf/1609.06986 and others | VF | Each says no septuple is known. Their "point of order 4" lives on auxiliary curves (the D_t/E_t quadruple models), not on the triple curve. | none |
| 23 | arXiv:2209.12864, 2005.10706, 1604.06136, 2001.10702, 2508.18550, 2105.06574, 1306.0027 | arXiv | VF | Keyword scans: nothing on order-4 R extensions, 19/21 or septuple constructions. | none |
| 24 | Recent abstracts: Dujella 2609.01789 and 2609.03448; Jurasić–Jurasić 2608.22635; Bagchi–Zhou-Zheng 2608.27697; Andrašek 2604.17018 | arXiv abs pages | VF | Integer, Fibonacci, D(n) and prime-power topics; no septuple or order-4 content. | none |
| 25 | Dujella, reference list `ref.html`; `dtuples.html` | https://web.math.pmf.unizg.hr/~duje/ref.html | VF (Last-Modified 2026-09-24) | The only septuple item is Rathbun's title; the 2026 entries contain no septuple claim. | none |
| 26 | MathOverflow 233538, 233367, 450685 | https://mathoverflow.net/questions/233538 | VF (StackExchange API bodies) | Sextuple constructions and Z/2×Z/6 comments; no septuple, order-4 or 19/21 content. Last activity on 233538: 2026-07-11. | none |
| 27 | Dujella, *Diophantine m-Tuples and Elliptic Curves*, Springer DEVM 79 (2024) | https://web.math.pmf.unizg.hr/~duje/diophantine-mtuples-book.html (table of contents); https://link.springer.com/chapter/10.1007/978-3-031-56724-7_3 | table of contents VF; text BL | Sections 3.2, 3.6.5 and 3.7 exist; content unread. | unclear: `NOT_CHECKABLE_OFFLINE` |
| 28 | M. Mikić, *Mordell-Weilove grupe i izogenije familija eliptičkih krivulja*, PhD thesis, Zagreb 2014 | https://repozitorij.pmf.unizg.hr/object/pmf:5763 ; https://dr.nsk.hr/islandora/object/pmf:5763 | BL (proxy tunnel reset; HTTP 418) | Cited by Dujella–Peral as [22] for the order-4 candidate. Unread. | unclear: `NOT_CHECKABLE_OFFLINE` |
| 29 | Campbell–Goins, *Heron triangles, Diophantine problems and elliptic curves*, preprint | http://www.swarthmore.edu/NatSci/gcampbe1/papers/heron-Campbell-Goins.pdf | BL (a searcher got 404; not retried) | Known through Dujella 2007 and Dujella–Peral 2019 citations only. | unclear |
| 30 | L. Marconi, *Analysis of Rational Diophantine Triples via Algebraic Geometry*, ETH master thesis 2026; Z. Zeng, *The regular neighbourhood of the parametric rational Diophantine [sextuples] …*, preprint 2026 (both listed in `ref.html`) | – | BL (not found online) | Titles only. | unclear: `NOT_CHECKABLE_OFFLINE` |
| 31 | Dujella, Sabanci 2019 slides; `tors/z2z8.html`; Dujella–Peral LMS JCM 17 (2014) (Z/2×Z/4); Dujella–Mikić 2014 abstract page | various | SF or SN (searchers) | Almost septuples; 3S = O ⇒ Z/2×Z/6; the order-4 point there is on the Edwards model; table of rank-3 Z/2×Z/8 curves. | none |
| 32 | Semantic Scholar citations of 2005.11666 (3 citing), 1712.02082 (9), 1507.00569 (53) and 0705.1875 (39) | api.semanticscholar.org | VF (titles and abstracts) | No citing work with a septuple or order-4-extension title or abstract, beyond the papers above. | none |
| 33 | Zagreb conference *Diophantine m-tuples and related problems IV* | https://www.grad.unizg.hr/dioph/ | VF | "we have decided to postpone the conference until next year". A search snippet that said it took place on 7–9 Sep 2026 is contradicted. | n/a |

---

## 5. Query log (merged)

### 5.1 Verifier (2026-09-26, 00:25–00:50 UTC)

| # | tool | query | returned |
|---|---|---|---|
| V1 | Bash curl | the PDFs of arXiv 1712.02082, 2005.11666, 1507.00569, 0705.1875, 2101.11705; open2.pdf; ja99.pdf; infsextuples.pdf; bilecik2026.pdf; Dujella2026talk.pdf | all HTTP 200; text via pdfminer; hashes identical to the searchers' copies |
| V2 | WebFetch | arxiv.org/abs/2005.11666 | Rad HAZU 24 (2020) 29–37; abstract (rank-0 positive triple) |
| V3 | WebFetch | arxiv.org/abs/1712.02082 | RACSAM 113 (2019) 791–806; v1 6 Dec 2017, v2 22 Feb 2018 |
| V4 | Bash grep | the V1 texts | quotes of §2 (DP §5; DM Lemma 1(iii), §3, §4; DKMS §2 and Remarks 3, 5; JTNB Thm 1 and Remark 4; Glasnik 2007 §6; Lasić Def. 4.4) |
| V5 | Bash curl -I | open2.pdf | Last-Modified Fri, 18 Sep 2026 16:48:22 GMT |
| V6 | WebSearch | `"Diophantine triple" "point of order 4" "Z/2Z × Z/8Z" septuple` | Glasnik 2007, DP 2019, congo2024, notices, finite.pdf, 2105.07293; nothing on 19/21 |
| V7 | WebSearch | `"almost Diophantine septuple" OR "almost rational Diophantine septuple"` | ratio.html, bilecik2026, sabanci2019, Rathbun, DKMS, 2201.06232; only one-exception almost septuples |
| V8 | WebSearch | `seven rationals "product of any two" "increased by 1" square "except" two pairs Diophantine` | only "Seven squares from three numbers" (a different problem) |
| V9 | WebSearch | `"19 of the 21" Diophantine rational squares septuple` | no page with the phrase |
| V10 | WebSearch | `Diophantine triple induced elliptic curve "S′ = [1, rst]" "order 4" extension septuple` | DP, Glasnik, Adžaga, 2105.07293, 2005.10706, 2403.17959; nothing on order-4 extension |
| V11 | WebSearch | `"circular Diophantine" quadruple triple extension elliptic curve torsion point translation` | torsion papers; no circular-tuple/torsion link |
| V12 | WebSearch | `rational Diophantine septuple two missing conditions seven numbers quintuple extensions torsion Z/2Z×Z/8Z` | notices, bilecik, DKMS, DP; nothing on two missing conditions |
| V13 | WebSearch | `"Diophantine septuple" September 2026` | conference-IV page, Rathbun, math.NT listing, 2508.18550; no claim |
| V14 | WebFetch + curl | https://www.grad.unizg.hr/dioph/ | "postpone the conference until next year" |
| V15 | Bash curl | arXiv search (metadata; newest first): septuple / "Diophantine septuple" / "Diophantine sextuple(s)" / "Diophantine triples elliptic" / "Diophantine m-tuples" | 102 (5 math, unrelated) / 0 / 8 / 14 (newest 2609.01789) / 44 results; no septuple claim |
| V16 | Bash curl | arXiv abs 2609.01789, 2608.22635, 2608.27697, 2604.17018, 2608.01057 | no septuple or order-4 content |
| V17 | Bash curl | Semantic Scholar citations API for 1712.02082, 2005.11666, 1507.00569, 0705.1875 | first calls HTTP 429, then 200 with backoff; no septuple or order-4 extension work |
| V18 | Bash curl | Google Books API (4 queries on the Dujella book) | BL: HTTP 429 daily quota exhausted; not retried |
| V19 | WebSearch | `Mikić "Mordell-Weilove grupe i izogenije familija eliptičkih krivulja" pdf` | repository pages (repozitorij.pmf.unizg.hr, dr.nsk.hr) |
| V20 | WebSearch | `Gibbs "Regular Rational Diophantine Sextuples" viXra` | viXra 1609.0425v2, 1610.0016v1 |
| V21 | Bash curl; WebFetch | repozitorij.pmf.unizg.hr/object/pmf:5763; dr.nsk.hr/islandora/object/pmf:5763 | BL: proxy relay "tunnel closed"; HTTP 301 then 418; not retried |
| V22 | Bash curl | viXra 1609.0425v2, 1610.0016v1 | 200; read (items 13, 14) |
| V23 | Bash curl | notices-dtuples.pdf, congo2024.pdf, arXiv 2209.12864, 2508.18550, 2105.06574, 2604.08729, 2604.19140, 2105.07293, 1609.06986, 2403.17959, 1904.00348, 1903.02805, 2011.01684, 2005.10706, 1604.06136, 2608.01057, 2001.10702, 1306.0027, finite.pdf | all 200; keyword scan over 31 texts for septuple, order 4, Z/8, "19 of", "two missing", circular; only the hits described in §4 |
| V24 | Bash curl + python | ratio.html | 18 two-extension quintuples, all exactly 20/21; DKP quadruple 8-set 25/28 |
| V25 | Bash python | `o4check.py` | table of §3.1 |
| V26 | Bash python | `trivial19.py`, `trivial19_dkms.py` | 23/23 and 3×15 sets at 19/21 with the missing pairs sharing a vertex |
| V27 | Bash python | `companion.py` | 1 − BC·u square at every tested diagonal; 1 + u never |
| V28 | Bash curl | Rathbun PDF (numbertheory.org) | 200, created 2024-09-12; quotes in item 11 |
| V29 | Bash curl | Dujella book page | table of contents 3.2, 3.6.5, 3.7 |
| V30 | Bash curl + python | Zenodo API record and data file | 2001 valid sextuples; 33 pairs, 20/21; union with ratio.html 34 up to sign; 0 order-4 triples in 39,490 |
| V31 | Bash curl | StackExchange API (`search/excerpts`: septuple, "Diophantine sextuple", "Diophantine triple torsion" on MO and MSE; bodies of MO 233538, 233367, 450685) | no septuple thread; no order-4 or 19/21 content |
| V32 | WebFetch | numdam.org/item/JTNB_2001__13_1_111_0/ | JTNB 13(1) (2001) 111–124; abstract |
| V33 | WebSearch | `"x(T+2S)" OR "x(T + 2S)" Diophantine triple point S "order 4" quintuples sextuples septuple` | finite.pdf, quint.html, DKMS, others; no order-4 septuple remark |
| V34 | WebSearch | `"Diofantova sedmorka" OR "Diofantove sedmorke" racionalna` | hr.wikipedia ("ne zna ima li ijedna racionalna Diofantova sedmorka"); nothing new |
| V35 | WebSearch | `Dujella book "Diophantine m-Tuples and Elliptic Curves" 2024 septuple "order 4" point S extension remark` | book pages, ResearchGate, 2609.03448; no content |
| V36 | WebSearch | `rational Diophantine seven numbers "all but two" OR "two exceptions" OR "two missing" products plus one squares` | 2604.08729 and its Kazalicki reprint, DKMS, MathPages; nothing relevant |
| V37 | Bash curl | arXiv abs 2609.03448; MathPages kmath678; hr.wikipedia Diofantova_m-torka; en.wikipedia Diophantine_quintuple | no septuple claim |
| V38 | WebSearch | `"1/(ab+1)" "1/(ac+1)" "1/(bc+1)" Diophantine triple` | unrelated (four squares, extensibility); the symmetric criterion was not found verbatim |
| V39 | WebSearch | `Diophantine triple Pythagorean triple "Z/2Z × Z/8Z" non-regular infinite family point "1/abc" order four rank one` | nothing relevant |
| V40 | Bash sympy | symmetric criterion vs the Dujella–Mikić factor | identical |
| V41 | Bash curl | arxiv.org/list/math.NT/recent (21–25 Sep 2026, 206 titles) | no m-tuple paper |
| V42 | Bash curl | Numdam JTNB 2001 PDF | Thm 1 and Remark 4 confirmed in the published text |
| V43 | WebSearch | `Dujella "On Diophantine quintuples" Acta Arithmetica 81 1997 69-79 pdf eudml` | eudml 207056, matwbn aa8117.pdf, Dujella papers page |
| V44 | Bash curl | papers1.html, then pdf/acta2.pdf | author's copy read: Theorem 1 regular extension; Prop. 2 on zero extensions |
| V45 | Bash curl | dtuples.html, intro.html, ref.html | ref.html Last-Modified 2026-09-24; one septuple hit (Rathbun's title) |
| V46 | WebSearch | `Zeng "regular neighbourhood" parametric rational Diophantine sextuples 2026` | not found |
| V47 | WebSearch | `Marconi "Analysis of Rational Diophantine Triples via Algebraic Geometry" ETH Zürich master thesis` | not found |
| V48 | Bash curl | pdf/dtuplestorsion.pdf (Dujella–Mikić 2014) | Remark 4 example = 6P triple (scaled) |
| V49 | WebSearch | `"64/255" "119/120" "225/136"`; `"36/35" "49/60" "85/84" Diophantine` | no relevant hit; the fractions also do not occur in ratio.html or the Zenodo table as these triples |
| V50 | Bash python | `gamma_vs_dp.py`, `dp_w3.py` | E_{T₀} ≅_Q DP w = 3 curve; DP w = 3 triple has R of infinite order |
| V51 | Bash python | `union_check.py` (order-4 test on the 34 almost-septuples) | 0 order-4 sub-triples |

### 5.2 Searcher A (angle: Z/2×Z/8 triples and the point R), as reported, with the verifier's status

| # | tool | query | returned (as reported) | verifier |
|---|---|---|---|---|
| A1 | WebSearch | `Diophantine triples elliptic curves torsion Z/2 x Z/8 Dujella Peral` | 1712.02082, Bilecik 2026, torsion tables, 1306.0027, 2105.06215; every Z/2×Z/8 curve induced; rank-3 triple {408/145, −145/408, −145439/59160} | snippet claims consistent with VF items 2 and 4 |
| A2 | WebSearch | `"Elliptic curves induced by Diophantine triples" Dujella Peral` | abstract, Springer chapter, Glasnik 55 paper | confirmed (V3) |
| A3 | WebSearch | `rational Diophantine septuple 2026` | Debrecen talk, 2604.19140, 2604.17018, Rathbun; no septuple | confirmed |
| A4 | WebFetch + pdfminer | Dujella2026talk.pdf | 22 May 2026; "No rational Diophantine septuple is known" | confirmed (VF) |
| A5 | WebFetch + pdfminer | bilecik2026.pdf | 13 Jan 2026; open question; nothing on order-4 S | confirmed (VF) |
| A6 | WebSearch | `"There are infinitely many rational Diophantine sextuples" … point of order 3 torsion` | 1507.00569, IMRN, More on sextuples, 2604.08729 | – |
| A7 | WebSearch | `Dujella Mikić "Z/2Z × Z/8Z" Diophantine triples positive integers torsion not possible` | project pages, 2604.08729, DM D(4) paper | – |
| A8 | WebSearch | `"almost septuple" OR "almost septuples" rational Diophantine` | ratio.html, Bilecik, Sabanci, Rathbun | confirmed (V7) |
| A9 | WebFetch | arxiv.org/pdf/1507.00569 | Prop. 1, Lemma 1, Remarks 3 and 5; "[6, Proposition 2]" | confirmed (VF); see §6 on the numbering |
| A10 | WebSearch | `Dujella "On Mordell-Weil groups…" Glasnik 2007` | Glasnik page, 0705.1875 | – |
| A11 | WebSearch | `Dujella "Diophantine m-tuples and elliptic curves" JTNB 2001 torsion Z/2Z x Z/8Z` | 2608.01057, 1609.06986, 2105.07293 | – |
| A12 | WebFetch | arxiv.org/abs/2608.01057 | Adžaga abstract | confirmed |
| A13 | WebFetch | arxiv.org/pdf/0705.1875 | ab = −1: P order 4, Q = T3 order 2; every Z/2×Z/8 curve induced | confirmed (VF) |
| A14 | WebFetch | arxiv.org/pdf/1712.02082 | §5 order-4 regular construction | confirmed verbatim (VF) |
| A15 | WebFetch | arxiv.org/pdf/1609.06986 | Piezas pattern; order 4 on an auxiliary curve | confirmed (VF) |
| A16 | WebFetch | ratio.html | "lists 3 Gibbs almost septuples … No other 20/21 sets" | **corrected**: 18 listed, plus the DKP quadruple (V24) |
| A17 | WebSearch | `"seven" rationals "19" of "21" products plus one squares Diophantine` | only 2604.08729 and talk | – |
| A18 | WebSearch | `Dujella "Open problems on Diophantine m-tuples and elliptic curves" septuple problem list 2026` | open2.pdf, 2608.22635, 2609.03448, 2608.01057 | – |
| A19 | WebSearch | `Diophantine triple elliptic curve point "of order 4" "1/abc" regular triple torsion Z/2Z x Z/8Z rank zero positive elements` | DP snippet on the −4r⁴+4r²+1 condition | confirmed (VF) |
| A20 | WebFetch | open2.pdf | Sept 18, 2026; 3.2 not solved | confirmed (V5) |
| A21 | WebSearch | `Gibbs 2016 "Diophantine" septuple search rational sextuples extended two ways arXiv` | nothing new | – |
| A22 | WebSearch | `mathoverflow rational Diophantine septuple` | no MO hit | confirmed (V31) |
| A23 | WebSearch | `arXiv 2026 "Diophantine septuple" OR "Diophantine 7-tuple" rational` | 2604.19140, 2604.17018 | confirmed |
| A24 | WebFetch | numbertheory.org Rathbun PDF | HTTP 503 | **superseded**: 200 on 2026-09-26 (V28) |
| A25 | WebSearch | `Rathbun "The search for Diophantine sextuples and a possible septuple"` | 2001 sextuples; none known | confirmed |
| A26 | WebSearch | `Campbell Goins "Heron triangles…" Z/2Z x Z/8Z Diophantine triple` | snippet on v² = u³+(t²+2)u²+u | SN only |
| A27 | WebFetch | ricerca.matfis.uniroma3.it Rathbun mirror | HTTP 503 | – |
| A28 | WebSearch | `Dujella Kazalicki Petričević almost septuple "sextuples" two ways quintuple 2018 elliptic curve` | restates; 1904.00348 | – |
| A29 | WebSearch | `math.stackexchange seven rational numbers product of any two plus one square septuple` | no MSE hit | confirmed (V31) |
| A30 | WebFetch | tors/z2z8.html | rank-3 Z/2×Z/8 table | SF |
| A31 | WebSearch | `"Z/2Z × Z/8Z" "Diophantine quintuples" OR "Diophantine sextuples" torsion point S order 4 triple` | nothing new | – |
| A32 | WebSearch | `Dujella Mikić "On the torsion group of elliptic curves induced by D(4)-triples" …` | abstract | full text VF (V48) |
| A33 | WebFetch | arxiv.org/html/2608.01057 | Theorem 1 integral only | confirmed |
| A34 | WebSearch | `"Diophantine" triple induced curve "S is of order 4" OR "S of order 4" OR "point S has order 4" sextuple` | only order-3 statements | – |
| A35 | WebSearch | `Dujella Peral "-4r^4+4r^2+1" OR "−4r4 + 4r2 + 1" …` | no new source | – |
| A36 | WebFetch | radhazumz/vol24/no24_03.html | DM 2020 abstract | full text VF (item 1) |
| A37 | WebFetch | arxiv.org/abs/2604.08729 | exotic triples | confirmed |
| A38 | WebFetch | arxiv.org/pdf/1904.00348 | "No example of a rational Diophantine septuple is known" | confirmed |
| A39 | WebFetch | arxiv.org/abs/2105.07293 | quadruple-induced Z/2×Z/2k | confirmed |
| A40 | WebSearch | `Kazalicki Naskręcki "Diophantine triples and K3 surfaces" torsion sextuples` | 2101.11705 | – |
| A41 | WebFetch | arxiv.org/pdf/2101.11705 | Lasić Def. 4.4 | confirmed (VF) |
| A42 | WebSearch | `rational Diophantine seven numbers "two conditions" missing septuple sextuples sharing quintuple Piezas Gibbs` | only Gibbs | – |
| A43 | WebSearch | `Lecacheux family C13 torsion Z/2Z x Z/8Z … Kubert … "double point"` | general material; 1110.0357 | – |
| A44 | WebSearch | `"Diophantine" "T+2S" OR "T + 2S" order 4 torsion triple extension quintuples four points seven elements` | no hit | – |
| A45 | WebFetch | link.springer.com chapter 978-3-031-56724-7_3 | BL: 303 to login | not retried |
| A46 | WebSearch | `"torsion group of elliptic curves induced by D(4)-triples" pdf Ovidius Constanta 2014 Dujella Mikić` | DOI page | – |
| A47 | WebFetch | reference-global.com/article/10.2478/auom-2014-0033 | abstract only | superseded (V48) |
| A48 | WebFetch | numdam.org/item/JTNB_2001__13_1_111_0/ | abstract only | superseded (V42) |
| A49 | WebSearch | `"rational Diophantine septuple" found OR exists OR construction` (arxiv.org) | no claim | confirmed (V15) |
| A50 | WebSearch | `Diophantine sextuples septuple` (mathoverflow.net, math.stackexchange.com) | BL: mathoverflow.net not accessible to the search tool | replaced by the SE API (V31) |
| A51 | WebSearch | `rational Diophantine septuple product of two plus one square seven rationals` (math.stackexchange.com) | nothing | – |
| A52 | WebFetch | arxiv.org/abs/2604.19140 | no septuple or torsion content | confirmed |
| A53 | WebFetch | sabanci-diophantine2019.pdf | almost septuples; order 4 on the Edwards model | SF |
| A54 | WebSearch | `"circular Diophantine" quadruple Lasić elliptic curve torsion translation` | K3 appendix, Dujella–Soydan | – |
| A55 | WebSearch | `Diophantine septuple "19 conditions" OR "nineteen conditions" OR "19 of the 21" OR "20 of the 21" rational` | no page | – |
| A56 | Bash | exact order-4 checks | criterion holds for the three order-4 triples; fails for the DP w-triple | confirmed (V25) |

### 5.3 Searcher B (angle: almost septuples and status), as reported

| # | tool | query | returned (as reported) | verifier |
|---|---|---|---|---|
| B1 | WebSearch | `rational Diophantine septuple almost septuple 20 of 21 conditions` | ratio.html, Rathbun, Debrecen talk, Notices | – |
| B2 | WebSearch | `Dujella open problems Diophantine m-tuples 2026 rational septuple` | dtuples.html, ratio.html, 2403.17959, 2609.03448; snippet of an 8 Aug 2026 list version | the current version is dated 18 Sep 2026 (V5) |
| B3 | WebSearch | `Gibbs "almost septuples" rational Diophantine` | Gibbs 2016 only | – |
| B4 | WebSearch | `Adžaga regular Diophantine triples torsion group Z/2Z × Z/6Z arXiv 2026` | 2608.01057 | confirmed |
| B5 | WebSearch | `Dujella Peral "Z/2Z × Z/8Z" Diophantine triple induced elliptic curve point of order 4 "1/abc"` | 1712.02082, tors pages, 2608.22635 | – |
| B6 | WebSearch | `"Diophantine" seven rationals "19" of 21 conditions squares products plus one` | only 2604.08729 | – |
| B7 | WebSearch | `"x(T+2S)" OR "T+2S" Diophantine sextuple septuple point of order 4 induced elliptic curve` | DKMS, 1604.06136, 2105.07293, Bilecik | – |
| B8 | WebSearch | `mathoverflow rational Diophantine septuple` | no MO thread | confirmed |
| B9 | WebSearch | `rational Diophantine septuple found 2026 arXiv` | 2604.19140: none known | confirmed |
| B10 | WebSearch | `Dujella "Diophantine m-tuples and elliptic curves" Journal de Théorie des Nombres de Bordeaux 13 (2001) 111-124 pdf` | publication list; the PDF was then fetched | confirmed (V42) |
| B11 | WebSearch | `Dujella "On Mordell-Weil groups…" Z/2Z×Z/8Z` | 0705.1875 | confirmed |
| B12 | WebSearch | `Dujella Mikić "On the torsion group… D(4)-triples" point of order 4` | D(4) paper | confirmed (V48) |
| B13 | WebSearch | `"regular" Diophantine triple elliptic curve torsion "Z/2Z × Z/8Z" "-4r^4+4r^2+1" OR …` | no direct hit | – |
| B14 | WebSearch | `"Diophantine m-tuples and Elliptic Curves" Dujella 2024 book chapter rational sextuples septuple "almost"` | paywalled | BL |
| B15 | WebSearch | `Diophantine triple elliptic curve point "[1, rst]" order 4 OR "order four" septuple OR "seven" rationals` | nothing beyond DKMS and slides | – |
| B16 | WebSearch | `Piezas Diophantine septuple "almost" OR "near" OR "pseudo" seven rationals` | nothing | – |
| B17 | WebSearch | `"seven" rational numbers "product of any two" plus one square "except" two pairs … Z/2Z×Z/8Z` | nothing | – |
| B18 | WebSearch | `Kazalicki "Diophantine triples and K3 surfaces" point order torsion sextuples` | not relevant | – |
| B19 | WebSearch | `rational Diophantine septuple exists proof 2026 OR "no rational Diophantine septuple" claim` | none | – |
| B20 | WebSearch | `"infinitely many almost" rational Diophantine septuples OR "almost rational Diophantine septuples"` | ratio.html, slides | – |
| B21 | WebSearch | `Diophantine sextuple "Z/2Z × Z/8Z" triple extension quintuple "order 4" point S construction septuple attempt` | snippet traced to DM 2020 | confirmed (item 1) |
| B22 | WebSearch | `Rathbun Diophantine sextuples Zenodo 2025 OR 2026 septuple search distributed` | nothing newer than 2024 | – |
| B23 | WebSearch | `"Diophantine septuple" viXra OR researchgate OR "claim" rational 2025` | none | – |
| B24 | WebSearch | `Tito Piezas "Collection of Algebraic Identities" Diophantine sextuples septuple` | nothing | – |
| B25 | WebFetch + pdfminer | Dujella2026talk.pdf | read | confirmed |
| B26 | WebFetch + pdfminer | open2.pdf | Sept 18, 2026 version | confirmed |
| B27 | WebFetch | abs and html of 2608.01057 | read | confirmed |
| B28 | WebFetch | arxiv.org/abs/1712.02082 | abstract | confirmed |
| B29 | WebFetch → curl | mathoverflow.net/questions/233538 | BL via WebFetch; read via curl | confirmed via API (V31) |
| B30 | WebFetch | Springer chapter | BL (login) | – |
| B31 | Bash curl + pdfminer | arXiv 1712.02082, 1507.00569, 0705.1875, 2005.11666, 1609.06986, 1904.00348, 1903.02805, 2403.17959, 2604.08729, 2604.19140, 1604.06136, 1603.00080 | read | – |
| B32 | Bash curl | ratio.html (and its dujella.github.io mirror), coell.html, dtuples.html, papers1.html | 18 almost septuples; papers1 updated 2026-08-30 | confirmed (V24) |
| B33 | Bash curl + pdfminer | Gibbs viXra 1610.0016v1, Rathbun PDF, Bilecik and Sabanci slides, JTNB 2001 (Numdam) | read | confirmed |
| B34 | Bash curl | StackExchange API searches | no septuple thread | confirmed (V31) |
| B35 | Bash curl | arXiv search pages; export.arxiv.org API | no septuple paper; the API returned HTTP 406 | "full-text" corrected to "metadata" (V15) |
| B36 | Bash curl + python | Zenodo 13362704 | 2001 sextuples; 33 pairs; 11 positive | confirmed (V30) |
| B37 | Bash curl | ResearchGate book PDF; AMS Notices rnoti-p772.pdf | BL: HTTP 403 | the Notices article was read from Dujella's copy (V23) |
| B38 | Bash python | local checks (chk.py, orb.py, zen.py) | 20/21 checks; 19/21 for T₀; degenerate regular orbit | confirmed (V25, V30) |

### 5.4 Searcher C (angle: the group-law mechanism), as reported

| # | tool | query | returned (as reported) | verifier |
|---|---|---|---|---|
| C1 | WebSearch | `Diophantine triple induced elliptic curve point "1/abc" "order 4" torsion Z/2Z×Z/8Z` | 1712.02082, 0705.1875, 2608.01057 | – |
| C2 | WebSearch | `Dujella Peral "Elliptic curves induced by Diophantine triples" Z/2Z×Z/8Z "4r^4" regular triple order 4` | DP, tors.html, book | – |
| C3 | WebSearch | `"infinitely many rational Diophantine sextuples" point S order 3 "septuple" remark "x(T+2S)"` | DKMS Remark 3 snippet | – |
| C4 | WebSearch | `"almost" rational Diophantine septuple seven rationals "19" of 21 conditions products plus one squares` | only 20/21 | – |
| C5 | WebSearch | `Dujella "Diophantine m-tuples and elliptic curves" 2001 Theorem "T ± S" quintuple extension point S = (1/abc, rst/abc)` | bibliographic | – |
| C6 | WebSearch | `rational Diophantine septuple 2026` | no claim | – |
| C7 | WebSearch | `"near-septuple" OR "near septuple" OR "almost septuple" Diophantine rational` | Gibbs and DKP only | – |
| C8 | WebSearch | `mathoverflow rational Diophantine septuple` | none | – |
| C9 | WebSearch | `"Diophantine triple" "point of order 4" regular quintuple extension "x(P+R)" … quintuples` | no 4-cycles | – |
| C10 | WebSearch | `"first rational Diophantine septuple" OR "rational Diophantine septuple exists" OR "found a rational Diophantine septuple"` | none | – |
| C11 | WebSearch | `Diophantine triple condition "(1+bc)^2" "bc(a-b)(a-c)" OR "1/(ab+1)+1/(ac+1)" elliptic curve torsion eight` | no DM hit | – |
| C12 | WebSearch | `Campbell Goins "Heron triangles…" Z/2Z x Z/8Z Diophantine triple` | snippet | SN |
| C13 | WebSearch | `Garikai Campbell Edray Goins Heron triangles Diophantine quintuples … Z/2Z × Z/8Z pdf` | no PDF | – |
| C14 | WebSearch | `"More on Diophantine sextuples" Dujella Kazalicki "order 4" OR "order four" point` | different curve | confirmed (VF) |
| C15 | WebSearch | `Kubert family Z/2Z×Z/8Z Diophantine quadruple quintuple construction "point of order 8" …` | finite-fields snippet (curve D_t) | confirmed (VF) |
| C16 | WebSearch | `"Diophantine" sextuple OR septuple "torsion group Z/2Z × Z/8Z" triple extension "S has order 4" …` | none | – |
| C17 | WebSearch | `Dujella Kazalicki Petričević 2018 almost septuples mixed signs quintuple extended two sextuples` | ratio.html | confirmed |
| C18 | WebSearch | `Mikić thesis "Mordell-Weil groups and isogenies…" … rank 0 candidate` | metadata only | BL (V21) |
| C19 | WebSearch | `Dujella book … chapter "Rational Diophantine" sextuples septuple "almost" contents` | table-of-contents hints | confirmed (V29) |
| C20 | WebSearch | `arXiv 2026 "Diophantine septuple" OR "Diophantine septuples"` | no claim | – |
| C21 | WebSearch | `Tito Piezas Diophantine septuple "two" missing conditions seven rationals mathoverflow OR math.stackexchange` | nothing | – |
| C22 | WebSearch | `"Diophantine" "seven" rationals "all but two" OR "except two" products plus one squares septuple elliptic curve torsion` | nothing | – |
| C23 | WebSearch | `regular quintuples translation by point of order 4 … "four quintuples" OR "cycle of quintuples" OR "chain of regular quintuples"` | Gibbs Stern–Brocot paper, irr.pdf | – |
| C24 | WebSearch | `Diophantine triple elliptic curve "x(P+nS)" OR "x(T+nS)" OR "multiples of S" chain extensions …` | standard x(T±S) only | – |
| C25 | WebSearch | `Piezas "collection of algebraic identities" Diophantine sextuples septuple "Diophantine m-tuples" rational` | nothing | – |
| C26 | WebSearch | `"Diophantine" triple infinite sequence "consecutive" elements quintuples "x(T+S)" iterate …` | a student note | – |
| C27 | WebSearch | `site:mathoverflow.net Diophantine septuple rational` | no MO pages | – |
| C28 | WebSearch | `site:math.stackexchange.com rational Diophantine septuple seven rationals product plus one square` | no MSE pages | – |
| C29 | WebSearch | `"Diophantine" "Z/2Z × Z/8Z" septuple OR "seven elements" OR "almost septuple" triple induced curve extension` | nothing | – |
| C30 | WebSearch | `"rational Diophantine" "order 4" "x(T + 2S)" OR "T+2S" OR "2S′" septuple extension natural choice` | DKMS Remark 5 | confirmed |
| C31 | WebSearch | `Dujella "On Diophantine quintuples" Acta Arithmetica 81 1997 … regular quintuple` | matwbn and EUDML | author's copy VF (V44) |
| C32 | WebSearch | `"Heron triangles, Diophantine problems and elliptic curves" Campbell Goins pdf …` | URL returned 404 | BL |
| C33 | WebFetch | arxiv.org/abs/1712.02082 | metadata | confirmed |
| C34 | WebFetch | arxiv.org/pdf/1712.02082 | §5 verbatim | confirmed |
| C35 | WebFetch | arxiv.org/pdf/1507.00569 | DKMS | confirmed |
| C36 | WebFetch | open2.pdf | Sept 18, 2026 | confirmed |
| C37 | WebFetch | ratio.html | the summariser said 13; raw text shows 18 | 18 confirmed |
| C38 | WebFetch | 2005.11666 abs and pdf; radhazumz vol24 | Lemma 1(iii); E1 | confirmed |
| C39 | WebFetch | finite.pdf | R = (t, 2t) on E_t | confirmed |
| C40 | WebFetch | ja99.pdf; Numdam item | Thm 1 | confirmed |
| C41 | WebFetch | matwbn aa8117.pdf | BL: HTTP 403 | author's copy read instead (V44) |
| C42 | WebFetch | Springer chapter | BL (login) | – |
| C43 | WebFetch / curl | book page, diophell.html, errata | table of contents | confirmed |
| C44 | WebFetch | arxiv.org/abs/math/9903035 | Gibbs Stern–Brocot | – |
| C45 | WebFetch | arXiv search pages | 0 / 8 / 4 results | consistent (V15) |
| C46 | WebFetch | abs 2604.08729, 2608.01057, 0705.1875 | metadata | confirmed |
| C47 | WebFetch | Zenodo DOI | record | confirmed (V30) |
| C48 | WebFetch / curl | swarthmore Campbell–Goins PDF | BL: blank page or HTTP 404 | – |
| C49 | Bash curl | ratio.html, infsextuples.pdf, bilecik2026.pdf | read | confirmed |
| C50 | Bash curl | export.arxiv.org API | BL: HTTP 406 | – |
| C51 | Bash grep | scratchpad full texts | quotes | – |
| C52 | Bash python | lit_check_dp.py, prop1_check.py, sympy | DP w-family: R of infinite order; the symmetric criterion equals the DM factor | confirmed (V25, V40) |

---

## 6. Corrections to the search reports and to repository notes

1. **ratio.html count.** Searcher A read "3 Gibbs almost septuples … No other 20/21 sets", and a WebFetch summary gave
   13. The page lists **18**, plus the DKP quadruple with three extensions. Together with Rathbun's table there are
   34 distinct sets up to sign. `research/P02_DIOPHANTINE_SEPTUPLE/README.md` and the "5 almost-septuples" in the
   task text undercount the public record. The repository's `known.py` holds 5.
2. **Rathbun PDF.** It was not blocked on 2026-09-26 (HTTP 200); the earlier 503s were transient.
3. **Attribution of the R-translation fact.**
   * The algebraic statement (regular extension; x_i x5 + 1 = □ for i ≤ 4) is Dujella 1997, Acta Arith. 81,
     Theorem 1 (author's copy).
   * The elliptic-curve statement (x(P ± S) = d∓; x(T)·x(T ± S) + 1 = □) is Dujella 2001, JTNB 13: Prop. 1, the
     remark right after it, and Theorem 1.
   * DKMS cite "[6, Proposition 2]". In the author's copy of the 1997 paper, that number belongs to a different
     statement, a numbering mismatch; the journal version was not checked. Cite both 1997 (Thm 1) and 2001 (Prop. 1
     and Thm 1).
   * Searcher A's advice to replace JTNB 2001 by Acta Arith. 1997 is therefore only half right.
4. **"Full-text" arXiv search.** arXiv's search covers metadata only (title, abstract, comments), not full text.
5. **Positive-integer torsion.** The Bilecik slides credit "D. & Mikić (2014)". The positive-integer statement is
   already JTNB 2001 Theorem 2; Dujella–Mikić 2014, Corollary 4, re-derives it.
6. **Open-problems version.** The README cites the 2026-03-28 list. The current list is 2026-09-18, and Problem 3.2 is
   still open there.
7. **Conference.** A search snippet said "Diophantine m-tuples and related problems IV" took place on 7–9 Sep 2026.
   The official page says it is postponed.
8. **New precise attributions found by the verifier:**
   * Dujella–Mikić 2014, Remark 4, already prints the regular order-4 "6P" triple, in integer D(n²) form.
   * The curve of T₀ is the Dujella–Peral w = 3 curve (§3.1).

## 7. Limits, and what could not be checked

**Not read (`NOT_CHECKABLE_OFFLINE`):**
* Dujella's 2024 Springer book text (login wall; Google Books API quota exhausted).
* Mikić's 2014 thesis: repozitorij.pmf.unizg.hr reset the tunnel, and dr.nsk.hr returned HTTP 418.
* The Campbell–Goins preprint (404).
* The journal PDF of Acta Arith. 81 (1997); a searcher reported HTTP 403, and it was not retried.
* Marconi's 2026 ETH thesis and Zeng's 2026 preprint (not found online).
* ResearchGate and the AMS Notices PDF (403). The same Notices article was read from Dujella's own copy.

**Coverage limits:**
* MathOverflow and Math.SE were searched only through the StackExchange API; the WebSearch site filter for
  mathoverflow.net is blocked.
* arXiv was searched by metadata only.
* Citation coverage relies on Semantic Scholar, which misses theses and some proceedings.

**Snippet-only claims:** Campbell–Goins' family, and the LMS JCM 2014 Z/2×Z/4 paper. Neither is used for any label.

**Memory (UNVERIFIED) used:** only standard facts: Mazur's theorem (torsion ⊆ Z/2×Z/8 when full 2-torsion is
present) and the Q-isomorphism test through c4 and c6 for j ≠ 0, 1728.

**The verdict (b) is a statement about the sources listed.** An expert, the unread book sections or Mikić's thesis
may contain the order-4 analogue of DKMS Remark 5.

## 8. Reproduction

**Scratch directory:** `/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/verifier_pa/`
(not part of the repository).

**Scripts:**
* `o4check.py`: the order-4, torsion and 19/21 checks.
* `companion.py`
* `trivial19.py`, `trivial19_dkms.py`
* `ratio_check.py`, `zen_check.py`, `union_check.py`
* `gamma_vs_dp.py`, `dp_w3.py`
* `ext_all.py`: pdfminer text extraction.

**SHA-256 of the key files read:**

| file | SHA-256 |
|---|---|
| arXiv 1712.02082 | `02d8e512a44ca1e422e935388f7eb5d7811050514d1c7397237e082b84f6dd72` |
| arXiv 2005.11666 | `84ada60ab150770e404f8d69a1e9958642d6f79428361174dbc0c32a1971eaa4` |
| arXiv 1507.00569 | `823b7f173b57e30de29c46d2f8cb27260cfb6220f54bc80c68849893d59fa8b8` |
| arXiv 0705.1875 | `291fe9620dadb3e8eb7a9c2e8e6e87216d48ac8a2d55ac62fe38e360185f1f74` |
| arXiv 2101.11705 | `a6edb7f1b92f1013685214e1a0d7fa9cc1df1e3ea1264af704f1c55760d665af` |
| open2.pdf | `d466d9fceaa04066c3efd25b812db4eba57f0af5051b7099004c4dd865bbceb0` |
| JTNB 2001 (Numdam) | `fb11a51ec60c8bbe4ef010687d0b96aa1e21500d32553824156726037cfba899` |
| ja99.pdf | `cc7502581b5df4017ad9b505d7e77ebc542c103fccfb1b09434fedd083f93efe` |
| acta2.pdf | `7b5ad2b8a1652dc09c7cf5da407a3baa51467cf9e5119812440ce951b1c53cd7` |
| dtuplestorsion.pdf | `dcf499d43afceb800a1e50cd494062fafdbf56920c5a3a78ed22699c2f4ad790` |
| ratio.html | `d642042e3a1cc5ee06745e36521434065cc15636929e8aa1f913b0c1d2e86d9b` |
| Rathbun PDF | `915534ed151a97479db9a1a82f71bbd580625061103ee8a32638e664f531d127` |
| Zenodo 2001.sextuples.txt | `426551f283946c238e0b2ff54b8d2c1454b1717f701dca7862fd8c98892af933` |
| bilecik2026.pdf | `caeeeb5986c4ac4a613d9a3b66b73b77f4ea76faa348816acdb24db9bafcf8e2` |
| Dujella2026talk.pdf | `88f4e097fc3aa3284872740f5b978543f9901ea57594c9cdd0c99905e36ac959` |
| infsextuples.pdf | `ff8b11e25b5aa12c97cf94241ee5da771a09aaad4d8675b72e257c72d7efddbc` |
| Gibbs 1610.0016v1 | `125fb71f2708f37cb60dc97fc1517eb878967cc2daf91dbccb62e8ef8eee80f8` |
| Gibbs 1609.0425v2 | `43a69b73201c88d8217c3445b145df2e91f13049940064b62e650ca662ce34d4` |
