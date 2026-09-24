# P02 frozen statement: rational Diophantine septuple

Frozen 2026-09-24 on branch `claude/optimistic-babbage-asvdof`. Sources:
- the offline dossier `research/P02_DIOPHANTINE_SEPTUPLE/README.md`, dated 2026-09-23;
- the prompt `prompts/P02_RATIONAL_DIOPHANTINE_SEPTUPLE.md`;
- the protocol `prompts/00_VERIFICATION_PROTOCOL.md`;
- the triage record `research/TRIAGE_2026-09-24.md`.

Reproduction code: `src/p02/regular.py` and `src/p02/known.py`. Tests: `tests/p02/test_known.py`.

## 1. Statement

**Definition** (Dujella's; recalled from memory and consistent with the dossier). A *rational Diophantine m-tuple* is
a set {a_1, ..., a_m} of m **nonzero** rationals, **pairwise distinct**, such that a_i·a_j + 1 is the square of a
rational number for every i < j.

**Target.** Show that the following holds, by exhibiting explicit a_i:

> ∃ a_1, ..., a_7 ∈ Q \ {0} with a_i ≠ a_j for all i ≠ j, such that ∀ 1 ≤ i < j ≤ 7 ∃ q_ij ∈ Q: a_i·a_j + 1 = q_ij².

These are 21 square conditions. The frozen conventions:

| point | frozen convention | reason |
|---|---|---|
| zero elements | forbidden | 0·x + 1 = 1 would make the problem trivial; the definition says "nonzero" |
| distinctness | by **value**, after reduction to lowest terms (2/4 = 1/2) | a set, not a multiset of tokens |
| signs | **any signs** allowed; the sign pattern is always reported | neither the dossier nor the definition requires positivity. Gibbs's sextuples are all positive, while sextuples with mixed signs are published (Dujella 2009) and the family in §4 has them. `--positive` in the verifiers checks the stronger positive variant |
| a_i·a_j + 1 = 0 | **accepted** (0 = 0² is the square of the rational 0) and **flagged** `ZERO_SQUARE` | the literal wording "square of a rational number" includes 0. See §2 |
| square test | reduced p/q (q > 0) is a square iff p ≥ 0 and p, q are both perfect squares (integer `isqrt`) | exact; no floating point anywhere |
| symmetry | {a_i} is a solution iff {−a_i} is one (the products do not change) | normalisation only |

**Not a solution** (anti-shortcuts, from the prompt): a 20/21 object, including every "almost-septuple" in §3; a
multiset with a repeated value; a set containing 0; a check done with floating point; a value repeated under two
spellings (6/4 and 3/2). A 20/21 object counts only as an improvement to a separately documented record.

**Certificate.** A claim consists of the following:
- JSON `{"elements": ["p/q", ...]}` in the format of `verifiers/p02_verify.py`, whose docstring gives the full format;
- ACCEPT from both independent verifiers (`verifiers/p02_verify.py`, Python Fraction; `verifiers/p02_verify.c`,
  C+GMP);
- all 21 exact roots q_ij, the ZERO_SQUARE flag, and the sign pattern;
- SHA-256 of the certificate, the source commit, and the exact command lines;
- a prior-art check by a web-enabled reviewer (§6).

## 2. The a_i·a_j + 1 = 0 question

If a_i·a_j = −1, then a_i·a_j + 1 = 0 = 0². This is literally the square of a rational. We found no statement
(memory, dossier, snippets) that excludes it or includes it explicitly. Frozen decision:
- **Primary (literal):** accept, with a mandatory `ZERO_SQUARE` flag. This is the default of
  `verifiers/p02_verify.py`.
- **Strict:** reject (`--strict`).

A septuple that is valid only under the literal convention would be reported as `CANDIDATE_CONSTRUCTION
(ZERO_SQUARE)`, with this caveat stated prominently. It must not be announced as a solution until a reviewer has
settled the convention against Dujella's current wording. All objects in §3 have no zero squares; they pass
`--strict`, and the tests check this.

The same edge case affects the 2-descent criterion of §5. The criterion holds for x ∉ {−1/a, −1/b, −1/c}. At those
x the point is 2-torsion and one factor is 0.

## 3. Openness and known results

**Classification: `OPEN_CONFIRMED_AS_OF_2026-09-23`** (offline dossier: Dujella's open-problems list of 2026-03-28
and a 2026 paper both state that the existence of a rational septuple is open).

Web evidence, snippets only:
- the triage's three searches on 2026-09-24 found no claimed septuple;
- five further searches in this session (2026-09-24) also found none;
- snippets repeat "no examples of rational Diophantine septuples are known" and "no upper bound on m is known".

Every primary page is egress-blocked from this VM: `dujella.github.io`, `web.math.pmf.unizg.hr` and `arxiv.org` all
return 403 at the proxy, and WebFetch returns EGRESS_BLOCKED. **A web-enabled prior-art check of full pages is
required before any claim** (§6).

Tags. The source tag says where our information came from:
- `DOSSIER`: the dated local dossier;
- `WEB`: a search snippet (2026-09-24), with the page itself not read;
- `MEMORY`: agent recall;
- `HERE`: reproduced or derived in this repository.

Confidence (H/M/L) is our confidence in the bibliographic claim. Every **numerical** object below also verifies
exactly (tests).

| # | result | source | conf. | exact status here |
|---|---|---|---|---|
| 1 | Diophantus: first rational quadruple {1/16, 33/16, 17/4, 105/16} | MEMORY | H | verified |
| 2 | Fermat: {1, 3, 8, 120}; Euler: every Diophantine pair {a, b} extends to the quadruple {a, b, a+b+2r, 4r(a+r)(b+r)}, and {1,3,8,120} extends to the rational quintuple with 777480/8288641 | DOSSIER (quintuple), MEMORY (attribution) | H | reproduced by `regular.euler_quadruple` / `euler_quintuple`; the other regular extension of {1,3,8,120} is 0 |
| 3 | Arkin–Hoggatt–Straus (1979): every triple extends to a regular quadruple, d± = a+b+c+2abc ± 2rst | MEMORY | H | derived and sympy-checked (`regular.symbolic_checks`) |
| 4 | Dujella (Acta Arith. 81, 1997): every rational quadruple with abcd ≠ 1 extends to a rational quintuple, e± = [(a+b+c+d)(abcd+1) + 2(abc+abd+acd+bcd) ± 2√∏(xy+1)] / (abcd−1)² | MEMORY | H | **derived here** from the ansatz (abcd−1)²(ae+1) = (a·r_bc·r_bd·r_cd ± r_ab·r_ac·r_ad)². Sympy-checked; checked exactly on over 300 quadruples |
| 5 | Gibbs (1999): first rational sextuple {11/192, 35/192, 155/27, 512/27, 1235/48, 180873/16} | MEMORY + triage brief | H | verified. Structure found here: {a1,a2,a3,a4,a6} is a regular quintuple; a5 = d(a1,a2,a4) = d(a3,a4,a6), which gives two regular quadruples |
| 6 | Dujella–Kazalicki–Mikić–Szikszai, "There are infinitely many rational Diophantine sextuples", IMRN 2017(2) 490–508, arXiv 1507.00569 | WEB (title, venue, arXiv id), DOSSIER | H | a construction of the same type (torsion Z/2×Z/6, sextuples {a,b,c,d,e+,e−}) was **re-derived here** (§4). Exact equality with the published family is unverified |
| 7 | Dujella–Kazalicki–Petričević, "Rational Diophantine sextuples containing two regular quadruples and one regular quintuple", arXiv 1904.00348 (infinitely many such sextuples) | WEB | M–H | the Gibbs 1999 sextuple has exactly this structure (test `test_gibbs_structure`) |
| 8 | Dujella–Kazalicki–Petričević, rational sextuples with square denominators (arXiv 1903.02805; a ScienceDirect/JNT 2019 page with the title "Rational Diophantine sextuples with square denominators" also appears in snippets) | WEB | M | not reproduced |
| 9 | Dujella, "Rational Diophantine sextuples with mixed signs", Proc. Japan Acad. Ser. A 85 (2009) 27–30 | MEMORY + triage WEB | M | not reproduced (the family in §4 has mixed signs) |
| 10 | Gibbs (2016): "almost septuples", i.e. quintuples with two sextuple extensions. Seed 1: {243/560, 1147/5040, 1100/63, 7820/567, 95/112} + 38269/6480 or 196/45. Seed 2: {7657/420, 480/91, 441/260, 425/1092, 191840/273} + 13/105 or 43953/39605 | DOSSIER + WEB | H | verified: exactly 20/21, and the failing pair is (x, y). Structure: see `known.py` |
| 11 | A third listed almost-septuple: {518/45, 7344/185, 4004/1665, 25900/690561, 216/185} + 100/333 or 166600/37 | WEB (triage snippet of `ratio.html`) | M | verified, 20/21 |
| 12 | Gibbs (2016): a quadruple with **six** quintuple extensions, {81/1400, 5696/4725, 2875/168, 4928/3}. The snippet shows 98/27, 104/525 and 96849/350 | WEB | M–H | **reconstructed here**: coset search on E_{a1a2a3} (rank 5, box \|m_i\| ≤ 4) finds exactly six extensions. The other three are 1549429/1376646, 3714303488/6103383075 (both regular) and 7694337252154322/1857424629984075. The quadruple plus {98/27, 104/525} is a sextuple |
| 13 | Dujella–Kazalicki–Petričević (2018): the quadruple {11825/2016, 51200/693, 9163/92160, 497/990} extends to a sextuple in **three** ways; DKP 2018 is also credited with almost-septuples | WEB | M–H | **reconstructed here**: five quintuple extensions (box \|m_i\| ≤ 5, rank 4) and exactly three compatible pairs. They chain and give two almost-septuples, Q+551/3080 (with 17577/1760 or 10989/280) and Q+10989/280 (with 551/3080 or 19035/9856) |
| 14 | "Rational Diophantine sextuples with strong pair", arXiv 2403.17959; "More on Diophantine sextuples", arXiv 1609.06986; "On elliptic curves induced by rational Diophantine quadruples", arXiv 2105.07293 | WEB (titles only) | M | not read |
| 15 | The 2026 paper (dossier; `infsextuples.pdf`) remarks that its Proposition-1 construction is unlikely to give a septuple: the relevant point S′ has order 3, so the natural extension repeats an existing element. The dossier may be describing the current PDF of item 6 | DOSSIER | M | **the mechanism is reproduced here**: in the §4 family S′ = 2S has order 3, and the regular extensions of {a,b,c,e±} are {d, e∓}, a 3-cycle (tested) |
| 16 | Rathbun, "The search for Diophantine sextuples and a possible septuple" (numbertheory.org PDF): an earlier computational search whose content is unknown | WEB (triage) | L | novelty risk for any search result |
| 17 | Dujella, "Open problems on Diophantine m-tuples and elliptic curves", 2026-03-28 (`open2.pdf`): septuple existence open | DOSSIER | H | none |
| 18 | Dujella, *Diophantine m-tuples and elliptic curves* (Springer, Developments in Mathematics, 2024): the standard monograph | MEMORY + WEB (Springer chapter link) | M | none |
| 19 | Context (integers): no integer Diophantine quintuple exists (He–Togbé–Ziegler, Trans. AMS 2019), and there is no integer sextuple (Dujella 2004). So a septuple must be genuinely rational | MEMORY | H | none |
| 20 | Off-target 2026 work: "Seven squares from three numbers" (arXiv 2604.08729), "Four squares from three numbers" (arXiv 2506.14013), Andrašek, "Quartic rational Diophantine quadruples and the Euler surface" (arXiv 2604.19140), and higher-power rational tuples (arXiv 2604.17018; Ramanujan J. 2025). None changes the septuple status | WEB (triage) | M | none |

## 4. The sextuple family derived here (DKMS type; not claimed new)

`src/p02/known.py` (`family_triple`, `family_sextuple`) and `src/p02/regular.py` (`symbolic_checks`) derive and
verify the following.

- **Lemma** (derived and sympy-checked). For a quadruple with p = abcd ≠ 1, the regular extensions satisfy
  e₊e₋ = (Σa² − 2Σ_{i<j}a_ia_j − 4p − 4)/(p−1)². Hence e₊e₋ + 1 = G/(p−1)², where
  G = p² + Σa² − 2Σa_ia_j − 6p − 3. So {a,b,c,d,e₊,e₋} is a sextuple iff G is a square (and the six numbers are
  distinct and nonzero). A regular quadruple has G = (p−1)² and e₊e₋ = 0.
- **Family.** Fix the triple and view G as a quadratic in d: G(d) = (A²+1)d² − 2(C+3A)d + (C²−4B−3), where
  A = abc, B = ab+ac+bc, C = a+b+c. Suppose G(x(T)) is a square for infinitely many T in the coset S + 2E(Q). Then
  G(d) must be a square constant times a perfect square in d; otherwise w² = G(x) is a genus-3 cover of E. G does
  not vanish at the 2-torsion value d = −1/a: a²·G(−1/a) = (a² − a(b+c) − 1)² + a²(bc+1)² is nonzero unless
  bc = −1 (sympy-checked). So G must have a double root. For a regular triple (c = a+b+2r), C² − 4B = 4, and the
  double-root condition becomes (C+3A)² = A²+1. As a polynomial in (a, r) this factors into three components. One is
  T(t) = {(1−2t²)/(2t), 2t(t²−1)/(1−2t²), (1−4t²)/(2t(1−2t²))} with ab+1 = t². In our numerical tests the other
  two components gave the same triples, up to order and negation. On T(t), (C+3A)² = A²+1 and
  G(d) = ((C+3A)d − 1)² identically.
- **Consequence.** Every d that extends T(t) gives a sextuple {a,b,c,d,e₊,e₋}. Such d are the x-coordinates of the
  coset S + 2E(Q). So each t for which E_T(t) has positive rank gives infinitely many sextuples. Ranks from PARI's
  `ellrank`: 1 for t = 3/2, 4/3, 3, 5/2, 4; 0 for t = 2, 5/3, 5/4, 7/2.
  Example: {−7/6, −15/14, 16/21, −624/847, 910/1083, 1680/3481}.
- **Structure** (exact group law, tested). On E_T(t), S = (0,1) has exact order 6.
  S′ = 2S has order 3 (Mazur's theorem then forces the torsion to be exactly Z/2×Z/6; PARI
  agrees). The three extra elements are {x(T), x(T+S′), x(T+2S′)}. The "natural" regular extension of
  any of its quintuples therefore returns an element already present. This is the order-3 obstruction of item 15, so
  the family cannot produce an almost-septuple or a septuple in that direct way.

## 5. Verified tools and facts for the search

- **Regular extensions** (`regular.py`): `pair_ext`, `triple_ext`, `quad_ext`, `quad_ext_sum_product`,
  `sextuple_discriminant`, `is_regular_quadruple` (independent of the pairing; tested), `regular_quintuple_relation`
  ((abcde + 2abc + a + b + c − d − e)² = 4(ab+1)(ac+1)(bc+1)(de+1); fully S5-symmetric on regular quintuples, tested),
  and `regular_substructure`.
- **2-descent criterion**, proved in the `regular.py` docstring and tested in both directions on the seed curves.
  Take E_abc: y² = (ax+1)(bx+1)(cx+1) with S = (0,1). For x ∉ {−1/a, −1/b, −1/c}, the numbers ax+1, bx+1, cx+1 are
  all squares iff (x, y) ∈ S + 2E(Q). The triage's integral form is `regular.monic_model`:
  Y² = (X + D²bc)(X + D²ac)(X + D²ab), X = D²abc·x, Y = D³abc·y, S ↦ (0, D³abc), with D the lcm of the
  denominators of ab, ac and bc. The model is cross-checked against PARI.
- **Almost-septuples.** `known.known_almost_septuples()` returns the five known to the repository: three listed and
  two from DKP. Each fails exactly at the pair (x, y). The x·y + 1 values:
  - seed 1: 1948081/72900
  - seed 2: 225234/198025
  - seed 3: 16672321/12321
  - DKP a: 2514889/6400
  - DKP b: 8168953/6071296

## 6. What would be novel, and what is not

**Headline (novel, and would solve the problem):** a rational Diophantine septuple that passes both verifiers. Report
its ZERO_SQUARE flag and sign pattern. Before any public statement, a web-enabled reviewer must read in full:
- `dujella.github.io/ratio.html` (mirror of `web.math.pmf.unizg.hr/~duje/ratio.html`);
- `open2.pdf` (2026-03-28);
- the 2026 `infsextuples.pdf`;
- Rathbun's search note;
- arXiv math.NT for 2025–2026.

**Plausibly new but unverifiable offline** (label `EXPERIMENTAL_SIGNAL` / `VERIFIED_FINITE_RESULT`; novelty to be
checked by the web reviewer):
- almost-septuples not in §3, especially with a structure other than the Gibbs/DKP regular-quintuple types;
- a quintuple with ≥ 3 sextuple extensions. None is known to us: the DKP quadruple has three sextuple extensions,
  but each of its quintuples has at most two;
- a quadruple with more than six quintuple extensions (Gibbs's six is the only count we know);
- height-certified extension censuses, e.g. "seed k has no further sextuple extension up to canonical height B on
  E_abc", stating the saturation bound on which the claim depends;
- parametric (one-parameter) families of almost-septuples, or a reduction of "the family extends to a septuple" to
  a single explicit curve, with its rational points determined.

**Not novel** (reproductions): every object in §3 and `known.py`, including the extensions we reconstructed for
items 12 and 13; the §4 family (DKMS type, re-derived); the regular-extension formulas; and the 2-descent criterion.

## 7. Reproduce

```
python3 -m src.p02.regular --symbolic   # regular-extension reproduction table + sympy derivations
python3 -m src.p02.known --list         # all known objects, verified; lists 21 sextuples, 5 almost-septuples
python3 tests/p02/test_known.py -v      # 26 tests (the verifier and PARI tests skip if unavailable)
```
