# T2-R05 manuscript draft (`paper/`)

take2 ID: T2-R05 (= repository P05; MathOverflow 462981 Q2). Written 2026-09-26 (about 11:45-13:00 UTC) by the take2
publication-workflow agent. It responds to `../REFEREE_2026-09-26.md` §11 items 3-4 (scope decision, LaTeX manuscript,
verified bibliography).

**Status:** complete first LaTeX draft, **not compiled**. There is no TeX toolchain in this container; the syntax was
checked statically, see "Checks run". Labels:
* Theorem 1.1 (= S11) and Corollary 1.2: `PROOF_DRAFT`, `READY_FOR_EXPERT_REVIEW`.
* Theorem 1.3 (divisible by 3): `PROOF_DRAFT`.
* Finite hypotheses (H4), (H3), (H): `VERIFIED_FINITE_RESULT`.
* Novelty: `NOVELTY_REQUIRES_EXPERT_REVIEW`.
* Not `READY_FOR_SUBMISSION`: that needs human review, authorship and AI disclosure, a DOI archive, compilation and
  proofreading.

## Scope decision (recorded 2026-09-26)

Decided by the take2 workflow (the orchestrator's instruction). A human author may revise it.

* **Headline theorem = S11** (Theorem 1.1). For n >= 1, an IRDCS of length n with every modulus >= 4 exists iff
  n >= 17. It is conditional on (H4), 459 files, manifest `b714ca56...96eb` (`../MANIFEST_H4.md`). The "only if"
  direction uses the known enumeration for n <= 16 (MPS 2009, OEIS A123298), cited as prior work and re-checked.
* **Corollary 1.2.** For n >= 1, an IRDCS of length n with minimum modulus >= 3 exists iff n = 11 or n >= 17: the
  complete answer to MathOverflow Q2. Remark 6.3 says that the case n >= 17 also follows from the smaller 351-file
  hypothesis (H). n = 11 is given by the explicit 5-class cover (referee F7).
* **Theorem 1.3.** Every modulus divisible by 3 for 98 <= n <= 107 and every n >= 109. It uses (H3), 269 files,
  manifest `a4a2362c...f9b664`. Credit is given to MPS 2007/2009 (n = 129, and the one-step three-lane construction) and
  to Emanuel 2011 (n = 99).
* **Open questions (Section 11).** Odd IRDCS for all large n. Every modulus divisible by k (k = 4, 2^j) for all large
  n. Large minimum modulus (M >= 5) for all large n. The divisible-by-3 threshold (n = 108, n <= 97), stated as a
  question with an explicit "uncertified solver runs" caveat. A certificate-free proof.
* **Left out, with reasons:**
  * the characterisation "divisible by 3 iff n >= 98, n != 108": n = 108 is uncertified (AUDIT G2, referee F11);
  * the N3 existence set: its non-existence side is uncertified (G3);
  * the 9, 6, 3 remark: the thesis wording is not confirmed (G4);
  * the O(log^2 n) size bound (minor);
  * the base-first repository construction: the paper uses only the fixed deterministic rule (Definition 5.3);
  * all agent-audit machinery (audit IDs, repository label tables);
  * the T2-R04 three-hits material, a separate human decision (`PART_II_OUTLINE.md`).
* **Prior-art finding made while writing (2026-09-26).** Emanuel's thesis, §2.4.0.3 ("IRDCS using only even moduli
  that aren't doublings"), shows that an IRDCS with all moduli even and different from 2 splits into two IRDCS with
  disjoint sets of moduli on the odd and even positions, and reports that the first such IRDCS has length 66. This is
  the two-lane step (Lemma E / Proposition 4.3) in its general form, as a decomposition. The paper credits it in
  Remark 4.4 and in Section 10. What remains new, as far as the searches show, is only the use of the families N and M
  to make the disjointness automatic at every length, and the resulting all-n statements. The novelty label is
  unchanged (`NOVELTY_REQUIRES_EXPERT_REVIEW`); F9 of the referee report is reinforced. Source: the figshare PDF of the
  thesis (DOI 10.25949/19441907), text extracted by another take2 agent on 2026-09-26 (SHA-256 of the PDF
  `0d1f003a...a980c8`, the same file that the prior-art audit `research/PRIOR_ART_AUDIT_2026-09-25.md` read; hash re-checked here); pages 32-33 of the thesis.

## How the manuscript meets Prompt2 §15 (separation)

| Prompt2 §15 item | where in `main.tex` |
|---|---|
| mathematical theorem | §1.2: Theorem 1.1, Corollary 1.2, Theorem 1.3 |
| human proof | §2-§6: notation and families; lanes (Lemmas 3.2, 3.3, Corollary 3.4, Lemma 3.5); the three steps (Propositions 4.1 doubling, 4.2 three lanes with 3-adic separation, 4.3 two lanes); Definition 5.3 (fixed rule); Theorems 5.4 and 5.5 (inductions); §6 proofs. Only the fixed deterministic rule is used |
| computer-assisted components | §5 Hypotheses (H4), (H3) and Remark 6.3 (H); §7.1 (what the proofs take from computation) |
| exact verification procedure | §7.2 manifests and hashing convention, §7.3 how the certificates were found, §7.4 how they were checked (conditions (i)-(v), reference checker, mutation tests, further checkers, same-model caveat), §7.5 checks outside the proof; Appendix A prints the 30-line checker |
| computational environment | §8, with the reproduction command and a data-availability placeholder |
| prior work | §9 (covering systems of Z; exact covering systems; IRDCS; MathOverflow) |
| novelty | §10: what was searched, what is not new, what appears to be new; `NOVELTY_REQUIRES_EXPERT_REVIEW` |

Placeholders for the human author(s): author names, affiliation, e-mail, acknowledgements, the AI-use statement (§
"Statement on the use of AI tools" lists the facts to disclose), the archive DOI and the repository URL. No names,
affiliations or claims were invented.

## Files

| file | contents |
|---|---|
| `main.tex` | the manuscript (amsart, 11pt; packages amssymb, url, hyperref; ASCII only; about 890 lines) |
| `refs.bib` | 17 entries, each verified to exist on 2026-09-26 (table below); style `amsplain` |
| `check_h4.py` | the reference checker printed in Appendix A (30 lines, at most 85 characters per line, standard library). `check_latex.py` checks that the printed copy is byte-identical |
| `check_h4_mutations.py`, `check_h4_mutations.log` | mutation tests of the reference checker on a mirrored copy of the files in a temporary directory: 16 kinds of corruption plus an unmodified control |
| `check_latex.py` | static LaTeX/BibTeX checks (see below) |
| `PART_II_OUTLINE.md` | how the T2-R04 three-hits results could form Part II of a joint paper; a human decision point, not in `main.tex` |

## Building (for a human with TeX)

```sh
cd take2/T2-R05_irdcs-min-modulus-3/paper
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

All packages are standard in TeX Live (amsart, amssymb, url, hyperref). Things to look at in the first compiled
version:
* overfull boxes from the long `\path{...}` names in §7.2 and §8, and from the 64-digit hashes in `\small\texttt`;
* the 85-character lines of the `\footnotesize` verbatim listing in Appendix A, which should just fit the 30pc amsart
  text width;
* the page count; the target is about 10-12 pages.

## Checks run (2026-09-26, single core, well under one CPU-minute in total)

| check | result |
|---|---|
| `python3 check_h4.py take2/T2-R05_irdcs-min-modulus-3/referee_2026-09-26/H4_manifest_lines.txt` (from the repository root) | `ACCEPT 459 files; manifest b714ca56249e5a09366edb92cfc5ebdd08528b5498a3c19665119ba1e1c596eb` (about 0.05 s) |
| `TMPDIR=<scratch> python3 check_h4_mutations.py` | **17/17 as required**: the control is accepted, and all 16 corruptions are rejected. They are: changed file with the manifest not updated, shifted residue, dropped class, repeated modulus, header n off by one, residue a + m, float entry, Boolean entry, extra modulus-1 class, a 2-point class split into two 1-point classes (still exact), a P file with minimum modulus 3 in place of a `cert_m4` file, a P file in place of an N3 file and in place of an M3 file, and a missing, swapped or duplicated manifest line. Log: `check_h4_mutations.log` |
| `python3 check_latex.py` (in this directory) | `RESULT: OK` (0 errors). The only warnings are for labels that are never referenced. It checks brace balance, `\begin`/`\end` nesting against known environments, `$` parity per paragraph, `\[ \]` balance, that every `\cite` key is in `refs.bib`, that every `\ref`/`\eqref` has a `\label` and labels are unique, that every control sequence is defined or on a whitelist of standard macros, the BibTeX entry syntax and required fields, that the verbatim listing equals `check_h4.py`, and ASCII only |
| mutation test of `check_latex.py` (scratch copies) | **14/14 caught**: extra `}`, missing `}`, mismatched `\end`, unclosed environment, unknown cite key, dangling `\ref`, duplicate label, odd `$`, unknown macro, unbalanced `\[`, edited verbatim listing, a non-ASCII character, a missing bib field, a duplicate bib key; the unmodified files pass |

## Bibliography verification (all accessed 2026-09-26)

Each `refs.bib` entry was checked against at least one structured source. The Crossref entries are
`https://api.crossref.org/works/<DOI>`, and the zbMATH entries are `https://api.zbmath.org/v1/document/_search?search_string=...`.

| key | verified with | notes |
|---|---|---|
| MPS09 | Crossref `10.1016/j.disc.2009.02.002`; zbMATH Zbl 1209.11032 | Discrete Math. 309(13) (2009) 4428-4434 |
| MPS07 | proceedings PDF `https://www.mimuw.edu.pl/~rytter/MYPAPERS/IWOCA2007.pdf` (downloaded, SHA-256 `95bcb011528bce6b3b732bdf80cd9078e836551f255c3ea0b27b03816baff094`, the same file as in `research/PRIOR_ART_AUDIT_2026-09-25.md`); the Emanuel 2011 bibliography, item [24] | The preface gives the editors (L. Brankovic, Y. Lin, W. F. Smyth), the publisher (College Publications) and the workshop dates (5-9 Nov 2007, Lake Macquarie, NSW). In the table of contents the paper starts on p. 137 and the next paper on p. 143; the paper header lists Myerson, Poon, Simpson. A web-search snippet says the printed volume appeared in 2008; this is unverified, so the entry uses 2007, as Emanuel does. The PDF has no title page |
| Ema11 | DataCite `https://api.datacite.org/dois/10.25949/19441907`; thesis title page (figshare PDF text) | "Covering Systems", PhD thesis, Macquarie University, 2011 (repository record 2022) |
| Ema12 | Crossref `10.1515/integers-2012-0038` (vol. 12, issue 6, no pages); zbMATH Zbl 1291.11004 (pages 1239-1245, "A8"); PDF header "#A8 INTEGERS 12A (2012): John Selfridge Memorial Issue" | both forms are given in the entry |
| OEIS | `https://oeis.org/search?q=id:A123298&fmt=text` | name "Number of incongruent restricted disjoint covering systems (IRDCS) of length n", by Jamie Simpson, Jun 25 2007 |
| MO462981 | curl of `https://mathoverflow.net/questions/462981/...` at 11:48 UTC (HTTP 200, 205,371 bytes) | Q2 is listed without an update; only Q3 (9 Aug 2026) and Q4 (16 Aug 2026) have updates. WebFetch is blocked for mathoverflow.net |
| Erd50 | zbMATH Zbl 0041.36808 | Summa Brasil. Math. 2 (1950) 113-123 |
| Erd52 | zbMATH Zbl 0063.09152 | Mat. Lapok 3 (1952) 122-128 (Hungarian) |
| Zna69 | Crossref `10.1007/BF01350740`; zbMATH Zbl 0169.37405 | Math. Ann. 180 (1969) 227-232 |
| New71 | Crossref `10.1007/BF01350330`; zbMATH Zbl 0203.35205 | **pages: Crossref (publisher data) says 279-282, zbMATH says 278-282; the entry uses 279-282** |
| PS02 | zbMATH Zbl 1055.11007 | Bolyai Soc. Math. Stud. 11 (2002) 581-627; editors given only as "Halász, Gábor (ed.) et al." (the entry uses "and others") |
| Hou15 | Crossref `10.4007/annals.2015.181.1.6`; zbMATH Zbl 1344.11015 | Ann. of Math. (2) 181(1) (2015) 361-382; the bound 10^16 is quoted from the arXiv abstract of BBMST20 |
| BBMST22 | Crossref `10.1007/s00222-021-01087-5`; zbMATH Zbl 1511.11007 | Invent. Math. 228(1) (2022) 377-414 (online 2021) |
| BBMST20 | Crossref `10.1007/s10474-020-01048-z`; zbMATH Zbl 1474.11001; `https://arxiv.org/abs/2211.01417` | Acta Math. Hungar. 161(2) (2020) 540-549; expository note on the "distortion method" |
| BBMST20b | Crossref `10.1007/s10474-019-00980-z`; zbMATH Zbl 1463.11002 (review read) | Acta Math. Hungar. 161(1) (2020) 197-200; a new proof of the Crittenden-Vanden Eynden theorem. Related context only, not prior art for exact interval covers |
| Bal24 | Crossref `10.1017/9781009490559.003` and the book record `10.1017/9781009490559`; Cambridge page `https://www.cambridge.org/core/books/abs/surveys-in-combinatorics-2024/erdos-covering-systems/8C1FD7ABA25695B91DADC11251FB916D` | P. Balister, "Erdős covering systems", in Surveys in Combinatorics 2024 (eds. F. Fischer, R. Johnson), CUP, pp. 31-54. The LMS Lecture Note Series volume number was not verified and is omitted |
| HN19 | Crossref `10.1215/00127094-2019-0058`; zbMATH Zbl 1441.11005; `https://arxiv.org/abs/1703.02133` | Duke Math. J. 168(17) (2019) 3261-3295. The abstract reads "Every distinct covering system has a modulus divisible by either 2 or 3." (This does **not** settle the odd covering problem; the draft was corrected on this point during proofreading) |

Facts cited from the thesis and from Emanuel 2012 were checked against the extracted texts on 2026-09-26. From the
thesis:
* §2.3: MPS's questions (1)-(4);
* §2.4.0.1: the length-33 pair, giving n = 99;
* §2.4.0.2: good IRDCS;
* §2.4.0.3: the even non-doubling IRDCS;
* Chapter 5: the least lengths 11, 17, 18, ..., 57 for M = 3..15, Conjecture 5.1 (attributed there to MPS 2009), and
  examples up to M = 40 and M = 50.

From Emanuel 2012: the shortest odd IRDCS has length 83 and is unique up to reversal; Theorem 2 (odd IRDCS for
83..101); "we do not know what is happening for larger lengths".

Not re-verified here, and taken from `research/PRIOR_ART_AUDIT_2026-09-25.md`, which read the MPS 2009 preprint in
full: that MPS 2009 §3 contains the good-IRDCS construction; that Open Problem (3) is the divisibility question with
the length-129 example; and that MPS 2009 §2 proves existence for n >= 17 by doubling. The thesis restates all three.

## Open items

**For humans:**
1. Authorship, affiliation, acknowledgements and the AI-use statement (placeholders in `main.tex`); an accountable
   human author; an arXiv endorsement.
2. Expert review (G. Myerson is the natural first reader and the cheapest novelty check). Show him Remark 4.4 and ask
   whether the all-length statements are known.
3. A DOI archive of the certificates (Zenodo or a journal supplement): (H4) with manifest `b714ca56...`, or the v2
   copies with `aaaf3d0a...`; (H3) with `a4a2362c...`; the reference checker. Then fill in "Data availability".
4. Compile, proofread, choose a venue (the audit suggests *Integers* or *Discrete Mathematics*), and decide Part II
   (`PART_II_OUTLINE.md`).
5. MathSciNet / Google Scholar novelty checks (no access here).

**For agents:**
1. Compile check as soon as a TeX toolchain is available; fix overfull boxes.
2. A supplementary text file with all 459 (+10) certificates in MPS compact notation, with a round-trip decoding test
   against the JSON files.
3. Optional: a Lean 4 formalisation (lane lemma, the steps, the inductions, `decide` on (H4)).
4. Only if the characterisation is wanted: DRAT/LRAT certificates for M3(n) = empty (n <= 97, n = 108).
