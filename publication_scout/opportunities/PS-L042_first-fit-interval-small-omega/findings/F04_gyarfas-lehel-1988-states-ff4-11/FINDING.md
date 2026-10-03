# F04 Prior art: Gyárfás–Lehel (1988) state f(2) = 4, f(3) = 7, f(4) = 11 without proof

Opportunity: PS-L042 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` · Track(s): P

## Claim
A. Gyárfás and J. Lehel, "On-line and first fit colorings of graphs", J. Graph Theory 12 (1988) 217–227,
doi:10.1002/jgt.3190120212, Section 3, printed p. 223, define f(k) as the maximum First-Fit chromatic number (worst
presentation order) of a finite family of closed intervals with clique number k. That is the project's FF(k). They
write: "Lemma 3.2 gives f(2) <= 4, f(3) <= 7, f(4) <= 12, f(5) <= 17, etc. These upper bounds are tight only for
k = 2 and k = 3 (f(4) = 11)." They prove neither Lemma 3.2 nor f(4) = 11, and give no source for either.
Consequence: the values FF(2) = 4, FF(3) = 7 and FF(4) = 11 were stated in print in 1988. Kill criterion K1 is met for
the statement.

## Evidence
`literature/NOVELTY_REAUDIT_2026-10-03.md`. The auditor read the full text of an author-hosted scan (sha256 00d140d1…),
and the quote was checked against a rendered image of p. 223. A separate skeptic agent re-extracted the text from the
same file, found no definition mismatch (open or closed endpoints and the interval-order chain-partition form do not
change the values), and found no earlier or later proof of f(4) <= 11. Sources screened: 222 Semantic Scholar records
citing GL 1988 (titles only), KST 2016, Smith 2010 thesis, Chrobak–Słusarek 1988 (full text; gives FF(4) >= 10 only),
Li–Wu 2012 slides (claim FF(4) >= 11 only), the Bosek et al. survey, and the poset First-Fit papers.

## Verification
Two agents of one model family (auditor, then skeptic). The evidence is correlated. A human bibliographic check
(MathSciNet/zbMATH reviews of GL 1988 and of the papers citing it; Witsenhausen 1976; Woodall 1974) is still open.

## Novelty
Novelty class (§10) of the project's F02/F03 after this finding: **new proof of a known result**. The values were
stated without proof in 1988; apparently no proof was ever published (pending specialist confirmation). The project's
Lemma C plus the 4,876,733-state inductive-invariant certificate is apparently the first written, checkable proof of
f(4) <= 11.

## Caveats and open questions
* Possible origins of GL's parenthetical that were not inspected: Witsenhausen 1976 (JCTA 21), Woodall 1974, Kierstead's
  1998 surveys, Krawczyk's unpublished w² − 2w + 4 note.
* Whether a certified proof of a 1988 stated value is a publishable unit (for example a short note in a journal that
  accepts computer-assisted proofs) is a human judgement.

## Provenance
Found by the novelty re-audit workflow of run `claude/jolly-faraday-v7iv3b` on 2026-10-03. Private.

## Promotion
Not promoted.
