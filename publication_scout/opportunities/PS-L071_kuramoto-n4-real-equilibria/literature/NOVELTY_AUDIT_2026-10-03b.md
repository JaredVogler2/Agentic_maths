# PS-L071 novelty / openness audit (brief §12), 2026-10-03 (run b)

Research agent, literature only, with no heavy computation. Accessed 2026-10-03. Downloaded copies and `pdftotext` extracts are in
`literature/src/`. Inspection levels: FULL = full text read or grepped at the relevant sections; ABS = abstract or
metadata only; SNIP = search-engine snippet only; NOT_FOUND = searched, no source located.

**Internal context discovered during the audit (important).** `work/A3_discriminant_search/README.md` (another agent,
same day) reports exactly certified instances with **20 real of 20 complex** for K4, including an instance with all
couplings positive (near-uniform b ~ 4.08, tiny nonzero P) and one with a frustrated signed pattern. This audit did
not re-check those certificates. It asks only whether anything in print already gives 20, or proves a bound below 20.

## 1. Sources (record)

| # | authors, year, title | venue / id | accessed | level | what it says on the questions |
|---|---|---|---|---|---|
| S1 | Baillieul, Byrnes 1982, "Geometric critical point analysis of lossless power system models" | IEEE Trans. Circuits Syst. 29(11):724-737, DOI 10.1109/TCS.1982.1085093 (Crossref metadata confirmed) | 2026-10-03 | ABS (metadata only; paywalled, IEEE Xplore page did not render) | Question 5.1 known only through S2, S5, S6 (see §4). |
| S2 | Molzahn, Niemerg, Mehta, Hauenstein 2016, "Investigating the maximum number of real solutions to the power flow equations: analysis of lossless four-bus systems" | arXiv:1603.05908v1 (only version; no journal version found: arXiv API has no journal_ref, and S6 cites it as an arXiv preprint in 2023/24) | 2026-10-03 | FULL | Explicit 16; conjecture <= 16 for "general four-bus systems of PV buses" (wording in §4); susceptances "may be positive (inductive), negative (capacitive)". |
| S3 | Lindberg, Zachariah, Boston, Lesieutre 2020/2023, "The distribution of the number of real solutions to the power flow equations" | arXiv:2010.03069v1; journal: IEEE Trans. Power Syst. 38(2):1058-1068 (2023), DOI 10.1109/TPWRS.2022.3170232 (Crossref + Semantic Scholar) | 2026-10-03 | FULL (arXiv v1); journal version NOT read (paywalled) | Model has zero injections. Question 1: "What is the maximum number of real solutions for a complete n-node network?" "...For n = 4 ... at most 20 ... only found examples of at most 18 real solutions. It is open as to whether or not this bound is tight for any case n >= 4." No parameters printed for the 18. Does not cite S2. |
| S4 | J. Lindberg, PhD thesis 2022, "Convex algebraic geometry with applications to power systems, statistics and optimization" | Univ. Wisconsin-Madison (ECE), defended 2022-05-06; https://asset.library.wisc.edu/1711.dl/6EBGPQLLOCMTM83/R/file-3cfb3.pdf | 2026-10-03 | FULL (Ch. 2 grepped and read §2.4-2.5) | Ch. 2 is essentially S3 plus extra material. K4 appears only in distribution figures (Fig. 2.5, 2.6). There is **no explicit 18 instance and no 18 or 20 claim for K4**: grep finds no "18 real" or "20 real", and the "open ... n >= 4" sentence of S3 is absent. Thm 2.4.4: cycles C_n with uniform susceptances attain the full complex count with all solutions real (n not divisible by 4). Lemma 2.4.7: uniform K_n (n >= 4 even) has infinitely many real solutions. Text after it: "when we perturb the susceptances in these cases ... we also find instances with many real solutions. This indicates that a good heuristic for finding instances with many real solutions is to consider when the susceptances are equal or almost equal." The abstract's "the number of complex solutions is achieved by all real solutions" refers to the cycle families. |
| S5 | Coss, Hauenstein, Hong, Molzahn 2018, "Locating and counting equilibria of the Kuramoto model with rank-one coupling" | SIAM J. Appl. Algebra Geom. 2(1):45-71, DOI 10.1137/17M1128198; arXiv:1705.06568v2 | 2026-10-03 | FULL (arXiv v2 §1, §4.1); journal version not compared | "an arbitrary coupling matrix kappa in R^{n x n} ... upper bound ... C(2n-2,n-1). This bound is sharp for n = 2 and n = 3. It is an open question (first posed in [2, Question 5.1]) whether the upper bound ... can be achieved for n >= 4." For rank-one coupling (k_i > 0) the bound is 2^n - 2 = 14 at n = 4; for uniform coupling the max is conjectured to be 10 (citing Xin et al.). |
| S6 | Bates, Breiding, Chen, Hauenstein, Leykin, Sottile 2023, "Numerical nonlinear algebra" | arXiv:2302.08585v2 (7 Mar 2024); journal venue not determined | 2026-10-03 | FULL (Kuramoto section) | Model: theta_i' = omega_i - sum k_ij sin(theta_i - theta_j), k_ij = k_ji, with no sign restriction stated. "For a complete network of four oscillators, they [BB] constructed 14 real equilibria. There are 20 complex equilibria. In the 2010s, Molzahn, et al. showed there could be 16 real equilibria and in 2020, Lindberg et al. improved this to 18. **It remains unknown if all 20 complex equilibria can be real.**" This is the latest explicit openness statement found, and it uses general omega. |
| S7 | Harris, Hauenstein, Szanto 2020+, "Smooth points on semi-algebraic sets" | arXiv:2002.04707 | earlier run (deep_dive §2) | FULL (§4) | Uniform coupling, n = 4: maximum 10 (Thm 4.1). |
| S8 | Chen, Korchevskaia, Lindberg 2022/2026, "On the typical and atypical solutions to the Kuramoto equations" | SIAM J. Appl. Algebra Geom. 10:412-449 (DOI 10.1137/24M1696718); arXiv:2210.00784v3 | 2026-10-03 | FULL (intro), grep rest | Complex counts and non-isolated solutions. No real maximum for K4. Says Lindberg et al. showed the cycle bound "is attainable by real roots". |
| S9 | Chen, Davis, Mehta 2018, "Counting equilibria of the Kuramoto model using birationally invariant intersection index" | SIAM J. Appl. Algebra Geom. 2:489-507 | earlier run | FULL (grep) | Complex counts only. |
| S10 | Lindberg, Boston, Lesieutre 2020, "Exploiting symmetry in the power flow equations using monodromy" | ACM Commun. Comput. Algebra; arXiv:2011.14977v1 | 2026-10-03 | FULL (grep) | Timing only. No K4 real maximum. |
| S11 | Ergür, Lindberg, Miller 2026, "Reinforcement learning for power-flow network analysis" | arXiv:2603.05673v1 (5 Mar 2026) | 2026-10-03 | FULL (grep + intro) | RL search for power-flow instances with many real solutions (experiments n = 10). No K4 claim. **Competition signal**: the Lindberg group is actively searching for many-real instances. |
| S12 | Zimmer, Pelleriti, Roux, Pokutta 2026, "The agentic researcher: a practical guide to AI-assisted research in mathematics and machine learning" | arXiv:2603.15914v1 (16 Mar 2026) | 2026-10-03 | FULL (case study section) | AI-agent extremal search adapting S3's pipeline, for **K7** (192 nontrivial real vs 120 by sampling). "The maximum real solutions problem for K7 remains open." No K4 claim. **Competition signal** (AI-assisted extremal search on this exact problem family). |
| S13 | Barnhart, Brysiewicz, Burr, Yahl 2026, "Restricted monodromy containing transpositions" | arXiv:2609.23238 | earlier run | ABS + grep | Power flow only as a monodromy example. |
| S14 | Breiding et al. 2026, "Numerical elimination: computing complements of real hypersurfaces using pseudo-witness sets" | arXiv:2601.04383v3 (10 Sep 2026) | 2026-10-03 | FULL (grep) | Kuramoto example is n = 3 only. No K4 count. |
| S15 | Harrington, Schenck, Stillman 2023/2025, "Algebraic aspects of homogeneous Kuramoto oscillators" | arXiv:2312.16069v2 | 2026-10-03 | grep | Exotic (positive-dimensional) solutions. No real-count maximum. |
| S16 | Sclosa 2022/2024, "Kuramoto networks with infinitely many stable equilibria" | arXiv:2207.08182; SIAM J. Appl. Dyn. Syst., DOI 10.1137/23M155400X | 2026-10-03 | grep | Not about counting. |
| S17 | Marecek, McCoy, Mevissen 2014/2016, "Power flow as an algebraic system" | arXiv:1412.8054v2 | 2026-10-03 | FULL (abstract, contributions) | Proves a BB *complex* bound extends to lossy circuits ("a conjecture of Baillieul and Byrnes"). Not about real counts. |
| S18 | Mehta, Daleo, Dörfler, Hauenstein 2015, "Algebraic geometrization of the Kuramoto model" | arXiv:1412.0666v2 | 2026-10-03 | grep | Uniform K with equidistant omega only. |
| S19 | D. Wu, PhD thesis 2017, "Algebraic set preserving mappings for electric power grid models and its applications" | Univ. Wisconsin-Madison; https://asset.library.wisc.edu/1711.dl/UQXIRDCI5DD468P/R/file-88b3e.pdf | 2026-10-03 | FULL (grep + Table 4.1) | Located while searching for the Zachariah thesis. "Bailleuil Brynes 4-bus": 12 solutions. Restates S2's conjecture. No 18 or 20. |
| S20 | Xin, Kikkawa, Liu 2016, "Analytical solutions of equilibrium points of the standard Kuramoto model: 3 and 4 oscillators" | Proc. ACC 2016 | 2026-10-03 | SNIP (+ secondary via S5) | Uniform coupling only (degree-14 polynomial, max 10 observed). |
| S21 | Lindberg, Zachariah, Boston, Lesieutre 2018, "The geometry of real solutions to the power flow equations" | Allerton 2018, pp. 596-603, DOI 10.1109/ALLERTON.2018.8635895 | 2026-10-03 | ABS (metadata only; paywalled) | Content assumed to be absorbed into S3/S4. Not verified. |
| S22 | Lesieutre, Lindberg, Zachariah, Boston 2019, "On the distribution of real-valued solutions to the power flow equations" | Allerton 2019, DOI 10.1109/ALLERTON.2019.8919943 | 2026-10-03 | ABS (metadata only; paywalled) | Precursor of S3. Not read. |
| -- | Zachariah PhD thesis | -- | 2026-10-03 | NOT_FOUND | MPI MiS member page found. No thesis located. |
| -- | Guo, Salam, "Determining the maximum number of ..." | -- | 2026-10-03 | NOT_FOUND | No record located with this title. |

Forward-citation sweeps (Semantic Scholar metadata, 2026-10-03):
- arXiv:2010.03069: 15 citers listed. Checked by title, and by grep where on arXiv: 2605.04302, 2603.15914, 2603.05673, 2304.08598, 2302.08585, 2210.00784, 2207.05323, 2011.05000.
- arXiv:1603.05908: 8 citers.

None claims 20 real for K4, gives an explicit or certified 18, or proves a bound below 20.

Web searches: about 14 queries (standard and extended) on "20 real" four-bus / K4 / four oscillators, "Baillieul Byrnes question" answered, positive-coupling records, Lindberg/Zachariah theses, and the journal versions.

## 2. Answers to the four questions

**(1) Is there 20 real for K4 in print, or a proof that the maximum is below 20?** None found. The latest explicit
statements of openness are S6 (v2, March 2024), "It remains unknown if all 20 complex equilibria can be real", for
general omega_i and k_ij; S3 (journal 2023) for zero injections; and S5 for an arbitrary coupling matrix. No proof of
an upper bound below 20 was found, for signed or positive couplings. S2 proves 16 only in a neighbourhood of
b_ik = 0 with P near 0, and conjectures 16 in general.

**(2) Is a certified 18, or an explicit 18 instance, already printed?** Not found in any source read.
- S3 (arXiv) gives 18 only as a sampling frequency. S4 (thesis) does not even mention 18 for K4.
- The TPWRS journal version of S3 was not read (paywalled). It is the only remaining place where explicit parameters could plausibly have been added. That is owner task T2.
- S6 states in print that "Molzahn, et al. showed there could be 16 ... Lindberg et al. improved this to 18". So the published literature already records, implicitly, that the MNMH <= 16 conjecture is contradicted, although no source says so explicitly.

**(3) Positive couplings, n = 4: any published value above 16?** No published record for heterogeneous positive
coupling at n = 4 was found at all.
- Published values: uniform coupling max 10 (S7, a theorem); rank-one coupling bound 2^n - 2 = 14 (S5).
- F04's 16 exceeds both, so the positive coupling in F04 is necessarily not rank-one. Internal A3's positive 20 would exceed them further.
- S4 publishes the heuristic "susceptances equal or almost equal" give many real solutions, but only for zero injections, and with no K4 count. This is close methodological prior art for A3's near-uniform construction, but not a collision.

**(4) Exact wordings.**
- MNMH (S2; arXiv is the only version found), abstract: "From this analysis, it is conjectured that the system has at most 16 real solutions, which is strictly less than the maximum number of complex solutions, namely 20."
- MNMH §III end: "we conjecture that the upper bound of 16 real solutions extends to general four-bus systems of PV buses."
- MNMH §IV: "the power flow equations for a lossless, four-bus system of PV buses has no more than 16 real solutions."
- Scope: MNMH says "lines with arbitrary susceptances" and "may be positive (inductive), negative (capacitive)". The conjecture is stated for general PV four-bus systems, so it covers nonzero P (and voltage magnitudes). F02 (P = 0) and A3 (P != 0) both fall inside it.
- Baillieul-Byrnes Question 5.1: the original text was **not read**. Secondary paraphrases:
  - S2: "whether systems exist for which the number of real solutions is equal to the number of complex solutions" (footnote: "first posed as Question 5.1 in [39]").
  - S5: for "an arbitrary coupling matrix kappa in R^{n x n}", "whether the upper bound of C(2n-2,n-1) can be achieved for n >= 4".
  - S6: no sign restriction stated.
- Whether BB required positive susceptances: UNVERIFIED_FROM_MEMORY / unresolved. Owner task T1.

## 3. Labels

- **20-question: `OPEN_CONFIRMED_AS_OF_20261003`** for the published literature. No collision was found with the internal A3 20-real certificates.
  - If A3's certificates hold, they would answer S6's "remains unknown" and S5's open question for n = 4. This includes the positive-coupling (Kuramoto proper) case and a frustrated signed case.
  - S3's zero-injection version (20 at P = 0) stays open. A3 needs P != 0, and the F02 probe found 18 only at P = 0.
  - Residual collision risk: the paywalled TPWRS version of S3 (T2), MathSciNet/zbMATH (T4), and unpublished work by the active Lindberg group (S11).
- **F02 (certified 18, P = 0, signed): certified verification of a known claim.** S3 already reports 18 (numerically, at P = 0), and S6 already juxtaposes 16 (MNMH) and 18 (Lindberg). The "correction of the MNMH conjecture" is therefore not new in substance. What is new is only the explicit rational instance and the exact certificate, pending T2. A3 supersedes F02 on the 20-question if A3 stands.
- **F04 (certified 16, all couplings positive): new result (minor), pending T2/T4.** No published value for n = 4 heterogeneous positive coupling was found; the published comparators are 10 (uniform) and 14 (rank-one bound). It is superseded internally by A3's positive 20 if that stands. The near-uniform heuristic itself is prior art (S4 §2.4.4), at P = 0.

## 4. Owner tasks (paywalled or human-only, each 10 minutes or less)

- **T1.** IEEE Xplore, DOI 10.1109/TCS.1982.1085093: copy the verbatim Question 5.1 of Baillieul-Byrnes 1982 and note whether susceptances are assumed positive (and the sign convention). Also note Prop. 2.14 (the 14-real family) and whether it assumes positivity.
- **T2.** IEEE Xplore, DOI 10.1109/TPWRS.2022.3170232: in the TPWRS version of Lindberg et al., search for "18", "20", "tight" and "open", and check whether any K4 parameters or a 20-real instance were added relative to arXiv v1.
- **T3.** IEEE Xplore, DOIs 10.1109/ALLERTON.2018.8635895 and 10.1109/ALLERTON.2019.8919943: skim for K4 real counts.
- **T4.** MathSciNet / zbMATH / Google Scholar: forward citations of S2, S3 and S6 dated 2024-2026, searching for "four-bus", "K4" or "20 real". Also confirm the journal venue of S6.
- **T5.** Optional: ACC 2016 Xin-Kikkawa-Liu, to confirm it covers uniform coupling only.
