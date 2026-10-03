# F01 The question as worded ("14 = C(6,3) real equilibria, arbitrary couplings") is already answered in print; the real open target is 20

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` · Track(s): P

## Claim
(a) Arithmetic: C(6,3) = 20, not 14. The Baillieul–Byrnes complex bound for n = 4 oscillators (K4) is 20. The number
14 is the degree of the elimination polynomial for the uniform-coupling n = 4 Kuramoto model (Xin–Kikkawa–Liu 2016,
as reported by Coss et al. 2018) and the max real count in a restricted susceptance family (Baillieul–Byrnes Prop.
2.14, as reported by Molzahn et al. 2016).
(b) Literature identification: for arbitrary (signed) couplings / lossless 4-bus PV systems, 16 real solutions were
published with explicit parameters (Molzahn, Niemerg, Mehta, Hauenstein, arXiv:1603.05908, Table I; we reproduced
16 exactly, verification/mnmh_table1_reproduction.out), and 18 were reported numerically (Lindberg, Zachariah,
Boston, Lesieutre, arXiv:2010.03069, Table XII and Sec. IV-B: "so far we have only found examples of at most 18
real solutions. It is open as to whether or not this bound is tight for any case n >= 4"). So ">= 14 real" is known.
(c) Tension in the literature: MNMH 2016 conjecture "the system has at most 16 real solutions" vs. the 18 reported by
Lindberg et al. 2020 (which does not cite MNMH 2016; grep of the full text).

## Evidence
Full texts read with pdftotext on 2026-10-03: arXiv:1603.05908 (nd.edu preprint copy), arXiv:2010.03069v1,
arXiv:1705.06568v2, arXiv:2002.04707 (Sec. 4). Details and inspection levels: deep_dive.md §2.

## Verification
Exact reproduction of MNMH Table I: verification/exact_count.py (Groebner basis over Q, multiplication matrix,
squarefree charpoly, Sturm count): D = 20, 16 real, two separating forms agree.

## Novelty
Novelty class: literature identification (for the question as worded). Not a result.

## Caveats and open questions
Baillieul–Byrnes 1982 itself was not read (UNVERIFIED_FROM_MEMORY whether their Question 5.1 restricts the sign of
susceptances). Positive-coupling (Kuramoto proper) maximum remains unaddressed in the sources read (see F04).

## Provenance
Probe run 2026-10-03, branch claude/jolly-faraday-w0hui6, research agent. Reproduce: `python3 verification/exact_count.py`.
Disclosure status: private.

## Promotion
Not promoted.
