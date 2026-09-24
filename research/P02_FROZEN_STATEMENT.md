# P02 frozen statement: rational Diophantine septuple

Frozen 2026-09-24 on branch `claude/optimistic-babbage-asvdof`; revised the same day (about 12:30 UTC) after a
harness restart, and again (about 13:40 UTC) after an adversarial review of `known.py` (findings F1–F10: a
coset-search completeness bug on curves with torsion larger than Z/2×Z/2, two self-check holes, provenance and
citation corrections). A second fix pass (about 19:10 UTC) reproduced all ten findings on the pre-fix code
(commit `5581be0`), confirmed each fix, checked that every regression test fails when its bug is re-introduced,
and completed F7 in §5 and F8 in §4. Sources:
- the offline dossier `research/P02_DIOPHANTINE_SEPTUPLE/README.md`, dated 2026-09-23;
- the prompt `prompts/P02_RATIONAL_DIOPHANTINE_SEPTUPLE.md`;
- the protocol `prompts/00_VERIFICATION_PROTOCOL.md`;
- the triage record `research/TRIAGE_2026-09-24.md`, and the workflow task brief of 2026-09-24 (tag `BRIEF`, §3);
- the prompt's first seed reference, the FrontierMath open-problem page
  <https://samaritan-research.org/frontiermath/open-problems/diophantine-septuple>. **Not read**: WebFetch of it,
  and of `epoch.ai/frontiermath/open-problems`, returned EGRESS_BLOCKED on 2026-09-24 (the reviewer's attempt, again
  at about 13:30 UTC, and again at about 19:00 UTC together with `dujella.github.io/ratio.html` and
  `web.math.pmf.unizg.hr/~duje/ratio.html`). Search summaries mentioning the page give only the generic definition
  (§1), and a search at about 19:00 UTC for the FrontierMath statement returned no snippet of it;
- web-search snippets of 2026-09-24 (§3). No primary page could be fetched.

Reproduction code: `src/p02/regular.py` and `src/p02/known.py`. Tests: `tests/p02/test_known.py`. Commands: §7.

## 1. Statement

**Definition** (Dujella's). A *rational Diophantine m-tuple* is a set {a_1, ..., a_m} of m **nonzero** rationals,
**pairwise distinct**, such that a_i·a_j + 1 is the square of a rational number for every i < j. We recalled this
from memory. It agrees with the dossier, and a snippet of 2026-09-24 gives the same wording ("a set of m distinct
nonzero rationals such that the product of any two plus 1 is a perfect square").

**Target.** Exhibit explicit a_i satisfying

> ∃ a_1, ..., a_7 ∈ Q \ {0} with a_i ≠ a_j for all i ≠ j, such that ∀ 1 ≤ i < j ≤ 7 ∃ q_ij ∈ Q: a_i·a_j + 1 = q_ij².

These are 21 square conditions. The frozen conventions:

| point | frozen convention | reason |
|---|---|---|
| zero elements | forbidden | the definition says "nonzero". With 0 allowed the problem would be easier: 0·x + 1 = 1 holds for every x |
| distinctness | by **value**, after reduction to lowest terms (2/4 = 1/2) | a set, not a multiset of tokens |
| signs | **any signs** allowed; the sign pattern is always reported | neither the dossier nor the definition requires positivity. Sextuples with mixed signs are published (Dujella 2009, item 9), and the family in §4 has mixed signs. The Gibbs 1999 sextuple and all almost-septuples in §3 are positive. `--positive` in the verifiers checks the stronger positive variant. **UNCONFIRMED** against the prompt's authoritative statement (the FrontierMath page, not readable from this VM): report `--positive` and `--strict` results for every candidate |
| a_i·a_j + 1 = 0 | **accepted** (0 = 0² is the square of the rational 0) and **flagged** `ZERO_SQUARE` | the literal wording "square of a rational number" includes 0. See §2. **UNCONFIRMED** against the FrontierMath page, like the sign convention |
| square test | reduced p/q (q > 0) is a square iff p ≥ 0 and p, q are both perfect squares (integer `isqrt`) | exact; no floating point anywhere |
| symmetry | {a_i} is a solution iff {−a_i} is one (the products do not change) | normalisation only |

**Not a solution** (anti-shortcuts, from the prompt):
- a 20/21 object, including every "almost-septuple" in §3;
- a multiset with a repeated value, or a set containing 0;
- a check done with floating point;
- a value repeated under two spellings (6/4 and 3/2).

A 20/21 object counts only as an improvement to a separately documented record.

**Certificate.** A claim consists of the following:
- JSON `{"elements": ["p/q", ...]}` in the format of `verifiers/p02_verify.py`, whose docstring gives the full format;
- ACCEPT from both independent verifiers (`verifiers/p02_verify.py`, Python Fraction; `verifiers/p02_verify.c`,
  C+GMP);
- all 21 exact roots q_ij, the ZERO_SQUARE flag, and the sign pattern;
- SHA-256 of the certificate, the source commit, and the exact command lines;
- a prior-art check by a web-enabled reviewer (§6).

## 2. The a_i·a_j + 1 = 0 question

If a_i·a_j = −1, then a_i·a_j + 1 = 0 = 0². This is literally the square of a rational. No statement we found
(memory, dossier, snippets) excludes or includes this case explicitly. Frozen decision:
- **Primary (literal):** accept, with a mandatory `ZERO_SQUARE` flag. This is the default of
  `verifiers/p02_verify.py`.
- **Strict:** reject (`--strict`).

A septuple that is valid only under the literal convention would be reported as `CANDIDATE_CONSTRUCTION
(ZERO_SQUARE)`, with this caveat stated prominently. It must not be announced as a solution until a reviewer has
settled the convention against Dujella's current wording. All objects in §3 and `known.py` have no zero squares.
They pass `--strict` in both verifiers, and the tests check this.

The same edge case enters the 2-descent criterion of §5. With 0 counted as a square, the criterion holds for
**every** affine point, including the 2-torsion points x ∈ {−1/a, −1/b, −1/c} where one factor is 0: there the
descent map's component is replaced by the product of the other two, and the point lies in S + 2E(Q) iff the other
two factors are squares (proof in the `regular.py` docstring; tested against an independent descent-map
implementation). Such x are zero-square extensions. Example: on every §4 family curve 3S = (−1/a, 0) lies in the
coset, and `coset_extensions` returns −1/a with the `zero_square` flag.

## 3. Openness and known results

**Classification: `OPEN_CONFIRMED_AS_OF_2026-09-23`.** The offline dossier cites Dujella's open-problems list of
2026-03-28 and a 2026 paper. Both state that the existence of a rational septuple is open.

Web evidence, from snippets only:
- the triage ran three searches on 2026-09-24, the first attempt of this workflow ran five, and this revision ran six
  more (about 12:30 UTC). None found a claimed septuple;
- snippets repeat "no examples of rational Diophantine septuples are known" and "it is not known whether there
  exist any rational Diophantine septuple";
- one snippet adds that Lang's conjecture would bound the size of rational Diophantine tuples by an absolute
  constant.

Every primary page is egress-blocked from this VM. At 12:30 UTC, `dujella.github.io`, `web.math.pmf.unizg.hr`,
`arxiv.org`, `vixra.org`, `numbertheory.org`, `hrcak.srce.hr` and `ntrg.math.unideb.hu` all gave "CONNECT tunnel
failed, response 403" at the proxy. **A web-enabled prior-art check of full pages is required before any claim**
(§6).

Tags. The source tag says where our information came from:
- `DOSSIER`: the dated local dossier. Every number of a DOSSIER-tagged object occurs in it (tested);
- `BRIEF`: the workflow task brief of 2026-09-24 (triage output: numbers recalled by an agent and verified exactly
  during triage, not copied from a source document);
- `WEB`: a search snippet of 2026-09-24. The page itself was not read. A snippet is the search engine's summary,
  not a quotation;
- `MEMORY`: agent recall;
- `HERE`: reproduced or derived in this repository.

Confidence (H/M/L) is our confidence in the bibliographic claim. Every **numerical** object below also verifies
exactly: `tests/p02/test_known.py` checks it with its own checker and with both repository verifiers.

| # | result | source | conf. | exact status here |
|---|---|---|---|---|
| 1 | Diophantus: first rational quadruple {1/16, 33/16, 17/4, 105/16} | MEMORY | H | verified |
| 2 | Fermat: {1, 3, 8, 120}. Euler: every Diophantine pair {a, b} extends to the quadruple {a, b, a+b+2r, 4r(a+r)(b+r)}, and {1,3,8,120} extends to the rational quintuple with 777480/8288641. A snippet also credits Euler with infinitely many rational quintuples | BRIEF (quintuple; it is **not** in the dossier), MEMORY (attribution), WEB | H | reproduced by `regular.euler_quadruple` and `euler_quintuple`. The other regular extension of {1,3,8,120} is 0 |
| 3 | Arkin–Hoggatt–Straus (1979): every triple extends to a regular quadruple, d± = a+b+c+2abc ± 2rst | MEMORY | H | derived and sympy-checked (`regular.symbolic_checks`) |
| 4 | Dujella (Acta Arith. 81, 1997): every rational quadruple with abcd ≠ 1 extends to a rational quintuple, e± = [(a+b+c+d)(abcd+1) + 2(abc+abd+acd+bcd) ± 2√∏(xy+1)] / (abcd−1)². One of e± can be 0 or repeat an element, as for {1,3,8,120}; the exact nondegeneracy clause of the theorem is recalled only vaguely | MEMORY | H | **derived here** from the ansatz (abcd−1)²(ae+1) = (a·r_bc·r_bd·r_cd ± r_ab·r_ac·r_ad)². Sympy-checked, and checked exactly on more than 300 quadruples |
| 5 | Gibbs (1999): first rational sextuple {11/192, 35/192, 155/27, 512/27, 1235/48, 180873/16}. Published in P. Gibbs, "Some rational Diophantine sextuples", Glas. Mat. 41(61) (2006) 195–203 | BRIEF + MEMORY; WEB (title and venue) | H | verified. Structure found here: {a1,a2,a3,a4,a6} is a regular quintuple, and a5 = d(a1,a2,a4) = d(a3,a4,a6) gives two regular quadruples |
| 6 | Dujella–Kazalicki–Mikić–Szikszai, "There are infinitely many rational Diophantine sextuples", IMRN 2017(2) 490–508, arXiv 1507.00569. A snippet links the construction to curves with torsion Z/2×Z/6 | WEB (title, venue, arXiv id, torsion), DOSSIER | H | a construction of the same type (torsion Z/2×Z/6, sextuples {a,b,c,d,e+,e−}) was **re-derived here** (§4). Exact equality with the published family is unverified |
| 7 | Dujella–Kazalicki–Petričević, "Rational Diophantine sextuples containing two regular quadruples and one regular quintuple", arXiv 1904.00348 (infinitely many such sextuples) | WEB | M–H | the Gibbs 1999 sextuple has exactly this structure (test `test_gibbs_structure`) |
| 8 | Dujella–Kazalicki–Petričević, rational sextuples with square denominators (arXiv 1903.02805; snippets also show a ScienceDirect/JNT 2019 page titled "Rational Diophantine sextuples with square denominators") | WEB | M | not reproduced |
| 9 | Dujella, "Rational Diophantine sextuples with mixed signs", Proc. Japan Acad. Ser. A 85 (2009) 27–30 | MEMORY + WEB (title, venue) | H | not reproduced (the family in §4 has mixed signs) |
| 10 | "Almost septuples": rational quintuples that extend to a sextuple in two ways, so that only x·y + 1 fails. Seed 1 (Gibbs 2016): {243/560, 1147/5040, 1100/63, 7820/567, 95/112} + 38269/6480 or 196/45. Seed 2 (Gibbs 2016): {7657/420, 480/91, 441/260, 425/1092, 191840/273} + 13/105 or 43953/39605. A snippet adds that they are septuples over the quadratic field Q(√(xy+1)), which is trivially true | DOSSIER + WEB | H (numbers), M–H (seed 1 attribution) | verified: exactly 20/21, and the failing pair is (x, y). Earlier ratio.html snippets credited Gibbs 2016 explicitly only with seeds 2 and 3; a search summary of 2026-09-24 (about 13:30 UTC; sources ratio.html and Dujella's 2019 Sabancı slides) reads "In 2016, Gibbs found examples of 'almost' septuples … One such quintuple is {243/560, …, 95/112}". A second summary (about 19:00 UTC) reads "Gibbs (2016) found examples of 'almost' septuples … A specific example is {243/560, 1147/5040, 1100/63, 7820/567, 95/112} which can be extended with 38269/6480 or 196/45". The page itself was not read, so the attribution stays M–H. Structure: see `known.py` |
| 11 | Seed 3 (Gibbs 2016): {518/45, 7344/185, 4004/1665, 25900/690561, 216/185} + 100/333 or 166600/37 | WEB (two snippets of ratio.html) | M–H | verified, 20/21 |
| 12 | Gibbs (2016): the quadruple {81/1400, 5696/4725, 2875/168, 4928/3} extends to a quintuple in **six** ways: 98/27, 104/525, 96849/350, 1549429/1376646, 3714303488/6103383075, 7694337252154322/1857424629984075 | WEB | H | **reconstructed here, then confirmed.** Before we saw the full list, a coset search on E_{a1a2a3} (ellrank [5,5], torsion Z/2×Z/2, box \|m_i\| ≤ 4) found exactly these six **in its box** (complete for the box only if PARI's saturated basis generates E(Q) mod torsion, i.e. its index has no prime factor above the saturation bound 100; not checked). The later snippet (12:30 UTC) lists the same six values. Box 6 (371,293 coset points) also finds exactly six. Two are the regular extensions of the quadruple, and 96849/350 = d_−(a1,a3,a4). The quadruple plus {98/27, 104/525} is a sextuple (checked here); no other pair of the six is compatible |
| 13 | Dujella–Kazalicki–Petričević (2018): the quadruple {11825/2016, 51200/693, 9163/92160, 497/990} extends to a sextuple in **three** ways, with {10989/280, 551/3080}, {10989/280, 19035/9856} or {551/3080, 17577/1760} | WEB (pairs: snippet at 12:30 UTC; attribution: earlier snippet) | H (numbers), M–H (attribution) | **reconstructed here, then confirmed.** The coset search (ellrank [4,4], torsion Z/2×Z/2, box \|m_i\| ≤ 5; box 8 = 83,521 points gives the same) finds five quintuple extensions and exactly these three compatible pairs **in its box** (same saturation-index condition as item 12, not checked). The fifth extension is the regular extension 40014926235/38308421536. The pairs chain, which gives two almost-septuples: Q+551/3080 (with 17577/1760 or 10989/280) and Q+10989/280 (with 551/3080 or 19035/9856). We noticed this chaining here; that it is published is plausible but unverified |
| 14 | P. Gibbs, "A survey of rational Diophantine sextuples of low height", viXra 1610.0016 (2016). A snippet says it discusses near-septuples formed by combining pairs of sextuples. It is probably the source of items 10–12 | WEB | M | not read |
| 15 | "Rational Diophantine sextuples with strong pair", arXiv 2403.17959; Dujella–Kazalicki, "More on Diophantine sextuples", arXiv 1609.06986 (a snippet says DK and DKP also gave infinite families of sextuples); "On elliptic curves induced by rational Diophantine quadruples", arXiv 2105.07293 | WEB (titles only) | M | not read |
| 16 | The 2026 paper (dossier; `infsextuples.pdf`) remarks that its Proposition-1 construction is unlikely to give a septuple: the relevant point S′ has order 3, so the natural extension repeats an existing element. The dossier may be describing the current PDF of item 6. A search summary of 2026-09-24, whose sources include Dujella's 2026 slides `bilecik2026.pdf`, says that the relevant curves have torsion Z/2×Z/6 "since they contain a point S of order 3" | DOSSIER + WEB | M | **the mechanism is reproduced here**: in the §4 family S′ = 2S has order 3, and the regular extensions of {a,b,c,e±} are {d, e∓}, a 3-cycle (tested) |
| 17 | Randall L. Rathbun, "The search for Diophantine sextuples and a possible septuple" (numbertheory.org PDF): an earlier computational search whose content is unknown | WEB | L–M | novelty risk for any search result |
| 18 | Dujella, "Open problems on Diophantine m-tuples and elliptic curves", 2026-03-28 (`open2.pdf`): septuple existence open. Also 2026 talks by Dujella: "Diophantine m-tuples and elliptic curves" (`bilecik2026.pdf`) and "Four (and seven) squares from three numbers" (Debrecen) | DOSSIER; WEB (talk titles) | H | none |
| 19 | Dujella, *Diophantine m-tuples and elliptic curves* (Springer, Developments in Mathematics, 2024): the standard monograph | MEMORY + WEB (Springer chapter links) | M–H | none |
| 20 | Context (integers): no integer Diophantine quintuple exists (He–Togbé–Ziegler, Trans. AMS 2019), and there is no integer sextuple (Dujella 2004). So a septuple must be genuinely rational | MEMORY | H | none |
| 21 | Off-target 2026 work: "Seven squares from three numbers" (arXiv 2604.08729), "Four squares from three numbers" (arXiv 2506.14013), Andrašek, "Quartic rational Diophantine quadruples and the Euler surface" (arXiv 2604.19140), and higher-power rational tuples (arXiv 2604.17018; Ramanujan J. 2025). None changes the septuple status | WEB | M | none |

## 4. The sextuple family derived here (DKMS type; not claimed new)

`src/p02/known.py` (`family_triple`, `family_sextuple`, `family_ranks`) and `src/p02/regular.py`
(`symbolic_checks`) derive and verify the following.

- **Lemma** (derived and sympy-checked). Take a quadruple with p = abcd ≠ 1. Its regular extensions satisfy
  e₊e₋ = (Σa² − 2Σ_{i<j}a_ia_j − 4p − 4)/(p−1)², and hence e₊e₋ + 1 = G/(p−1)², where
  G = p² + Σa² − 2Σa_ia_j − 6p − 3. So {a,b,c,d,e₊,e₋} is a sextuple iff G is a square and the six numbers are
  distinct and nonzero. A regular quadruple has G = (p−1)² and e₊e₋ = 0.
- **Why a double root.** Fix the triple and view G as a quadratic in d:
  G(d) = (A²+1)d² − 2(C+3A)d + (C²−4B−3), where A = abc, B = ab+ac+bc, C = a+b+c.
  - Suppose G(x(T)) is a square for infinitely many T in the coset S + 2E(Q).
  - G does not vanish at the 2-torsion value d = −1/a, because a²·G(−1/a) = (a² − a(b+c) − 1)² + a²(bc+1)²
    (sympy-checked). This is nonzero unless bc = −1. The values −1/b and −1/c follow by symmetry.
  - So if G has two distinct roots, the curve w² = G(x) is a double cover of E branched at the four points above
    them. It has genus 3, hence only finitely many rational points (Faltings). Therefore G must have a double
    root, and its leading coefficient A²+1 must then be a square.
  - For a regular triple (c = a+b+2r) we have C² − 4B = 4. The double-root condition then becomes
    (C+3A)² = A²+1.
- **Classification** (sympy-checked, `family_classification`). On regular triples {a, (r²−1)/a, a+b+2r}, the
  numerator of (C+3A)² − (A²+1) is a product of three irreducible factors in (a, r). Each factor is a rational curve
  with an explicit parametrization by t and a rational inverse. So, apart from finitely many degenerate points,
  every such triple is, as a set, T(t) = {(1−2t²)/(2t), 2t(t²−1)/(1−2t²), (1−4t²)/(2t(1−2t²))}, with
  ab+1 = t², ac+1 = 1/(4t²) and bc+1 = t²/(1−2t²)². Also T(−t) = −T(t). On T(t), G(d) = ((C+3A)d − 1)²
  identically.
- **Torsion** (sympy-checked, `family_order6_equivalence`). On the curve y² = (ax+1)(bx+1)(cx+1) of any regular
  triple, x(2S) = 1/A, x(3S) = 4A + 2C and y(3S) = (C+3A)² − (A²+1). So the double-root condition holds exactly
  when S = (0,1) has order 6. Then the torsion is Z/2×Z/6 (Mazur); PARI agrees for nine values of t.
- **Consequence.** Let d extend T(t), i.e. d = x(P) for a point P of the coset S + 2E(Q). Then {a,b,c,d,e₊,e₋}
  is a sextuple provided the six numbers are nonzero and pairwise distinct (and, under the strict convention, no
  product of two of them is −1). `family_sextuple` checks all of this exactly.
  - The proviso fails at the torsion points of the coset, S, 3S and 5S. Here x(S) = x(5S) = 0, and d = x(3S) = −1/a
    extends T(t) with the zero square ad + 1 = 0 but gives e₊ = e₋ = 0 for every t (e₊ + e₋ = e₊e₋ = 0
    identically; sympy-checked in `family_identities`, and tested exactly).
  - Otherwise it fails for only finitely many d, for every t at which some d satisfies it. The sum e₊ + e₋ and the
    product e₊e₋ are rational functions of d, so each failure (e.g. e₊ = e₋, e₊ = a, or e₊·d = −1) is a rational
    equation in d. At such a t none of these equations holds identically in d. The tests exhibit such d for the
    five rank-1 values of t below (four values of d each). As polynomials in (t, d) the equations are therefore
    nonzero, so they can hold identically in d for at most finitely many t.

  So each of the five rank-1 values of t gives infinitely many sextuples, since E_T(t)(Q) is infinite and each
  sextuple comes from at most three d. The same holds for every positive-rank t outside a finite set. PARI's
  `ellrank` gives rank bounds [1,1] for t = 3/2, 4/3, 3, 5/2 and 4, and [0,0] for t = 2, 5/3, 5/4 and 7/2
  (`python3 -m src.p02.known --reconstruct`; test `test_family_ranks`). Example:
  {−7/6, −15/14, 16/21, −624/847, 910/1083, 1680/3481}.
- **Structure** (exact group law, tested). S′ = 2S has order 3. The three extra elements are
  {x(T), x(T+S′), x(T+2S′)}. For each z in {d, e₊, e₋}, the two regular extensions of the quadruple {a, b, c, z}
  are the other two elements. So the "natural" next extension always returns an element already present. This is
  the order-3 obstruction of item 16. The family therefore cannot give an almost-septuple or a septuple in that
  direct way.

## 5. Verified tools and facts for the search

- **Regular extensions** (`regular.py`):
  - `pair_ext`, `triple_ext`, `quad_ext`, `quad_ext_sum_product`, `sextuple_discriminant`;
  - `is_regular_quadruple`, which does not depend on the pairing (tested);
  - `regular_quintuple_relation`: (abcde + 2abc + a + b + c − d − e)² = 4(ab+1)(ac+1)(bc+1)(de+1). This is fully
    S5-symmetric on regular quintuples (tested);
  - `regular_substructure`.
- **2-descent criterion.** The proof is in the `regular.py` docstring. It is tested in both directions on the seed
  curves, and against an independent implementation of the descent map at every 2-torsion point.
  - Take E_abc: y² = (ax+1)(bx+1)(cx+1) with S = (0,1). For **every** affine point (x, y), with 0 = 0² counted as a
    square, the numbers ax+1, bx+1, cx+1 are all squares iff (x, y) ∈ S + 2E(Q). This includes the 2-torsion
    points x ∈ {−1/a, −1/b, −1/c}. There one factor is 0 (a zero square, §2), and the point is in the coset iff the
    other two factors are squares (review F7; e.g. 3S = (−1/a, 0) on every §4 family curve).
  - The triage's integral form is `regular.monic_model`: Y² = (X + D²bc)(X + D²ac)(X + D²ab), with
    X = D²abc·x, Y = D³abc·y and S ↦ (0, D³abc). Here D is the lcm of the denominators of ab, ac and bc. The model
    is cross-checked against PARI.
- **Coset box search** (`known.coset_extensions`, needs cypari2). It enumerates S + 2T + 2Σm_iG_i with
  |m_i| ≤ box, T running over **every** torsion point (base points S + 2T for the distinct 2T: |E(Q)_tors|/4 of
  them, asserted; 1, 2, 3, 4 for Z/2×Z/2, Z/2×Z/4, Z/2×Z/6, Z/2×Z/8). The G_i come from `ellrank` and
  `ellsaturation(·, 100)`. The criterion is asserted at every point. The search is complete only for its box,
  and only if the G_i generate E(Q) modulo torsion: this needs equal rank bounds (recorded as `rank_certified`)
  and a saturation index with no prime above the recorded `saturation` bound (not checked: no index bound is
  computed). Extensions with a zero square (v·x = −1 for an element v) are kept, as under the primary convention,
  and listed in `zero_square`. Box coordinates refer to PARI 2.15.4's basis. Given the first three elements of
  seed 1, box 1 recovers both sextuple extensions (tested). This is a small reproduction tool. The certified
  extension engine of the plan is a separate component.
  - *Fixed after review F1:* the first version used only PARI's torsion **generators** (`elltors(E)[2]`) as T. On
    Z/2×Z/2 curves this is harmless (2·E_tors = {O}), so items 12 and 13 are unaffected (the reviewer also
    re-derived both sets independently on all four triples). On Z/2×Z/6 curves, which include every §4 family
    curve, it skipped the coset of 3S and missed, e.g., 910/1083 on E_T(3/2). On Z/2×Z/8 curves it used 2 of the 4
    base points. Regression tests: `test_coset_extensions_all_torsion_points` (E_T(t), compared with an exact
    enumeration without PARI), and `test_torsion_points_every_structure` and `test_coset_extensions_z2z4_z2z8`.
    The last two cover torsion Z/2×Z/2k for k = 1..4. For Z/2×Z/8 they use the Diophantine triple
    {−85/84, 49/60, −36/35}, derived here: S has order 8 with 4S = (−1/a, 0) exactly when
    (a−b−c)⁴ = 16bc(a−b)(a−c). Its curve has rank 0, and its coset gives the single extension 20/21.
- **Almost-septuples.** `known.known_almost_septuples()` returns the five known to the repository: three listed
  and two implied by the DKP sextuples. Each fails exactly at the pair (x, y); both verifiers REJECT each one on
  exactly the pair (6, 7). The x·y + 1 values:
  - seed 1: 1948081/72900
  - seed 2: 225234/198025
  - seed 3: 16672321/12321
  - DKP a: 2514889/6400
  - DKP b: 8168953/6071296

  A septuple hidden in the corpus would show up as two known sextuples that share five elements with x·y + 1 a
  square. `known.septuples_from_sextuples` returns such pairs (none for the current data), and
  `python3 -m src.p02.known` prints each as `SEPTUPLE CANDIDATE` and exits with status 2. Earlier versions dropped
  such pairs silently (review F2). `known.almost_septuple_problems` also rejects degenerate almost-septuples such as
  x = y (review F3).
- **Sextuples.** `known.known_sextuples()` returns 21 distinct sextuples:
  - Gibbs 1999;
  - 6 from the three seeds;
  - 1 over Gibbs's six-extension quadruple;
  - 3 over the DKP quadruple;
  - 10 from the §4 family (two points each for five values of t).

## 6. What would be novel, and what is not

**Headline (novel, and would solve the problem):** a rational Diophantine septuple that passes both verifiers,
reported with its ZERO_SQUARE flag and sign pattern. Before any public statement, a web-enabled reviewer must read
these in full:
- the FrontierMath page <https://samaritan-research.org/frontiermath/open-problems/diophantine-septuple> (the
  prompt's authoritative statement). Confirm the sign convention and whether a_i·a_j = −1 (a zero square) is
  allowed, and re-check every candidate under the confirmed convention;
- `dujella.github.io/ratio.html` (mirror of `web.math.pmf.unizg.hr/~duje/ratio.html`);
- `open2.pdf` (2026-03-28);
- the 2026 `infsextuples.pdf`;
- Gibbs's viXra survey 1610.0016;
- Rathbun's search note;
- arXiv math.NT for 2025–2026.

**Plausibly new, but unverifiable offline.** Label these `EXPERIMENTAL_SIGNAL` or `VERIFIED_FINITE_RESULT`; the
web reviewer must check novelty.
- Almost-septuples not in §3, especially those with a structure other than the Gibbs/DKP regular-quintuple types.
  Gibbs's viXra survey may already contain many, so a new one needs its full list for comparison.
- A quintuple with ≥ 3 sextuple extensions. None is known to us: the DKP quadruple has three sextuple extensions,
  but each of its quintuples has at most two.
- A quadruple with more than six quintuple extensions (Gibbs's six is the only count we know).
- Height-certified extension censuses, e.g. "seed k has no further sextuple extension up to canonical height B on
  E_abc", stating the saturation bound on which the claim depends.
- One-parameter families of almost-septuples, or a reduction of "the family extends to a septuple" to a single
  explicit curve whose rational points are determined.

**Not novel** (reproductions):
- every object in §3 and `known.py`, including the extensions we reconstructed for items 12 and 13 (both now
  confirmed by snippets);
- the §4 family (DKMS type, re-derived), together with its classification and torsion equivalence. They are
  elementary consequences that are presumably known;
- the regular-extension formulas;
- the 2-descent criterion.

## 7. Reproduce

Run from the repository root:
```
python3 -m src.p02.regular --symbolic   # regular-extension reproduction table + 8 sympy derivations (~2 s)
python3 -m src.p02.known --list         # all known objects, verified: 21 sextuples, 5 almost-septuples,
                                        # 0 septuple candidates (exit 0; 1 = a check failed; 2 = septuple candidate)
python3 -m src.p02.known --reconstruct  # PARI: coset searches (boxes 4 and 5) + family ranks (~10 s)
python3 tests/p02/test_known.py -v      # 43 tests (~5 s); sympy, PARI and verifier tests skip if unavailable
```
The larger boxes of items 12 and 13 (6 and 8) were a one-off run, about 90 s, of
`known.reconstruct({<Gibbs name>: 6, <DKP name>: 8})`.
