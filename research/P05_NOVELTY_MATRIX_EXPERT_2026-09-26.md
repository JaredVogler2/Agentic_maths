# P05 novelty matrix — expert-review version (2026-09-26)

Sources: `research/PRIOR_ART_AUDIT_2026-09-25.md` [PA3] (primary sources read in full) and the fresh search
`research/P05_PRIOR_ART_SEARCH_2026-09-26.md` [PA4] (by mathematical substance, including the equivalent
"partition of [1, n] into maximal APs with distinct differences" formulation, with the pre-freeze red-team addendum
that added [LMT12]). All are AI-agent searches.

| Component | Status before this work | Claimed delta | Confidence |
|---|---|---|---|
| IRDCS definition | Myerson–Poon–Simpson [MPS07, MPS09]; the same definition as MathOverflow answer 499017 | none | established |
| existence at n = 11 and all n ≥ 17 | [MPS09] Theorem 2.1 (computer for 17..32, then doubling); asked as WCNT 2006 problem 006:13(ii) | none | established |
| doubling {x ≡ 1 (mod 2)} ∪ 2·C (uses modulus 2) | [MPS09] §2 | none (Theorem A's step is exactly this, applied inside N3) | established |
| residue-lane lifting | [MPS07, MPS09], [Ema11]; mod 4 in the 2026 divisible-by-4 answer | none | established |
| three-lane mod-3 step: S(3,0) plus two 3-lifted covers with disjoint modulus sets | [MPS09] Open Problem (3) (length 129), [Ema11] §2.4.0.1 (length 99), [MPS09] §3 good-IRDCS tripling | none for the step itself | established |
| tripling a modulus-2 cover and a modulus-3 cover with disjoint moduli, proposed as a route to infinitely many 9-6-3 lengths | [LMT12] ("sufficient condition"; speculative, no infinite family produced) | the N3/M3 families realise it at every length | established as an idea |
| lanes of unequal lengths n and n + 1 | [Ema11] §2.4.0.3 | none | established |
| minimum-modulus-3 IRDCS at every length 19–23 and 25–490 (as 9-6-3 IRDCS) | [LMT12] computations | none (finite evidence only) | established |
| minimum modulus 3 at a sparse infinite set of lengths | [MPS09] §3 good-IRDCS family, lengths 27·3^k (k ≥ 1) | none | established |
| large minimum modulus at particular lengths; 4M − 3 conjecture | [MPS09], [Ema11] Ch. 5 (M < 20 established; examples to M = 50) | none | established |
| odd-modulus IRDCS | [Ema12] (lengths 83–101) | none | established |
| some all-moduli-divisible-by-3 IRDCS | n = 129 [MPS09], n = 99 [Ema11] | none | established |
| N3 family (no modulus divisible by 3) for every length a ≥ 41 | no all-length statement found [PA3, PA4] | auxiliary closure theorem (Theorem A) | apparently new; expert check required |
| M3 family for every n ≥ 109 via 3-adic separation of the three lanes, iterated | only single lengths known; no all-length statement found | auxiliary closure theorem (Theorem B) | apparently new; expert check required |
| **every n ≥ 17 has an IRDCS with minimum modulus ≥ 3** | MathOverflow Q2 (answer 499017, posted 2025-08-11, unchanged through its last revision of 2026-08-17; still unanswered on 2026-09-26). For n ≥ 25 it is implied by the **unproved** Conjecture 1 of [LMT12] (a 9-6-3 IRDCS cannot contain modulus 2); finite evidence to n = 490 [LMT12]. No proof found | **headline theorem (a proof)** | **apparently new; specialist bibliographic confirmation required** |
| every n ≥ 327 has an IRDCS with moduli 9, 6, 3 at consecutive positions | open question [Ema11] §2.4.0.2; conjectured with N = 25 by [LMT12] (Conjecture 1), computed for 19–23 and 25–490 | proved with N ≤ 327 (paper Remark 9.7): a weak form of LMT Conjecture 1 | apparently new; expert check required |
| all-divisible-by-3 for 98 ≤ n ≤ 107 and every n ≥ 109 (Theorem C) | existence at 99 and 129 known | all-n form | `PARTIAL_PRIOR_ART`; secondary, not a headline dependency |
| exact characterisation of all-divisible-by-3 lengths (n ≥ 98, n ≠ 108) | none found | optional; non-existence side rests on solvers | keep secondary; candidate only |

## Claim discipline

"Apparently new" means only that the repository's primary-source reading and web searches did not locate the statement.
It does not establish priority. Recommended sentence (used in the paper and the expert packet):

> To our knowledge this answers affirmatively the second question in G. Myerson's MathOverflow answer 499017 (posted
> 2025-08-11; unresolved as of 2026-09-26). For n ≥ 25 the statement was implied by the unproved Conjecture 1 of Lyman,
> Morris and Toomey (2012). We found no prior proof in the MPS 2009 accepted manuscript, the IWOCA 2007 paper, WCNT
> 2006 problem 006:13, Emanuel's 2011 thesis or 2012 paper, LMT 2012, OEIS, arXiv, zbMATH, Semantic Scholar or Google
> Scholar's citing lists.

## Known gaps (human gate)

* MathSciNet was not accessed. Citing works of [MPS09]:
  * zbMATH and Semantic Scholar list one, [Ema12];
  * OpenAlex lists two, both versions of an irrelevant 2026 Zenodo deposit on Q1;
  * Google Scholar lists five: [MPS07], [Ema11], [Ema12] twice, and [LMT12].
* The **published** journal version of [MPS09] was not read; only the accepted manuscript and the IWOCA paper were. It
  evidently differs slightly from the manuscript ([PA4] §2). It is unlikely to contain a proof of the headline, since
  its co-author posed Q2 as open in 2025. It is in Elsevier's open archive, so a human reviewer can read it.
* [LMT12], an unrefereed REU report, was missed by the first two searches and found only through Google Scholar's
  citing list. Other grey literature, theses, proceedings and folklore may be missing too, so specialist review of
  MathSciNet and zbMATH is required.

## Closest-source delta

Myerson–Poon–Simpson establish the IRDCS framework and all-n existence. Their propagation uses modulus 2, so it does
not answer Q2. Their good-IRDCS tripling reaches least modulus 3 only at lengths 27·3^k, and their mod-3 lift gives
all-divisible-by-3 covers only at single lengths. Emanuel studies large least modulus and odd systems at particular
lengths. Lyman–Morris–Toomey (2012) conjecture 9-6-3 IRDCS for every n ≥ 25, which would imply Q2 for n ≥ 25. They
support it computationally up to 490 and sketch the modulus-2/modulus-3 tripling as a route to infinitely many
lengths, but prove no all-n statement. The proposed delta is the coupled N3/M3 closure — 3-adic valuation guarantees disjoint modulus sets on the
lanes at every step, so the one-step mod-3 construction iterates — together with finite bases (351 certificates), which
removes modulus 2 from every length n ≥ 17. The construction is elementary; an expert may regard it as routine or know
it as folklore, which is precisely what the human bibliographic gate must settle.
