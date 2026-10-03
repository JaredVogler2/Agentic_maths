# PS-L041 / F06 novelty audit (§12 steps 2-11), 2026-10-03, run v8tfe7

Opportunity: PS-L041 · Finding audited: F06 (helix family), together with the values it carries forward from F03/F04.
Auditor: AI research agent (Claude), 2026-10-03. All access dates are 2026-10-03. Raw search outputs (OEIS text
results, arXiv API XML, helper script) are in `literature/novelty_audit_2026-10-03_v8tfe7/`. The arXiv and thesis PDFs
were read from a scratch copy; only SHA-256 prefixes are recorded here, because the full texts are not ours to redistribute.

## 0. Statement audited (§12 step 1, frozen from `findings/F06_helix-family-odd-orders/FINDING.md`)

For k >= 1 and n = 2k+1, H(R; k, k+1) is the poset on {0..R-1} in which t covers t-k and t-k-1. The explicit
"helix" swap-schedule instance S_k of order n has rotation poset H(2k^2; k, k+1). This is verified for k = 1..9, and
a proof draft exists (`PROOF_helix_family.md`). Its numbers of stable matchings are 3, 16, 81, 388, 1790, 8048, 35525,
154684, 666498 for n = 3, 5, ..., 19. Claimed improved lower bounds on M(n): **n = 7: 85** (F03; not a helix instance),
**n = 9: 388**, **n = 11: 1790**, **n = 13: 8048**, **n = 15: 35525**, **n = 19: 666498**. The best previously
published values we know of are 81, 365, 1690, 7123 and 27059 (Ong et al. 2025, for n = 7..15) and 637336 (Thurber
2002 / A357271, for n = 19).

## 1. Verdict summary

| question | verdict |
|---|---|
| Do the numerical lower bounds (85, 388, 1790, 8048, 35525, 666498) appear anywhere we could read? | **No collision.** They are not in OEIS (28 searches), arXiv (5 API queries plus full texts of 9 papers) or citing-work lists (Semantic Scholar, 6 seed papers, 2023-2026), and the web gave nothing. |
| Is the helix family (two tracks, lags k and k+1, R = 2k^2, rotation poset H(2k^2;k,k+1)) published? | **No collision found.** We found no construction with this description and no enumeration of its ideal counts. |
| Does any classical result already realise H(2k^2;k,k+1) with 2k+1 men? | **No.** GILS 1987 needs size <= k_L^2 - k_L + 4, where k_L is the number of *lattice* elements, or <= n_0^4/8 (abstract plus zbMATH review). Cheng-Rosenbaum's construction (2021, full text) needs Θ(p) agents for a poset with p = 2k^2 elements, i.e. Θ(k^2). Irving-Leather / Gusfield-Irving §3.8 have p- and q-dependent sizes. None gives 2k+1. |
| Partial prior art? | **Yes, for the structure at small n (not the values).** The published n = 7 instance of Ong et al. (81) and the order-5 extremal instances (16; Eilers / A357269, A368419) already *are* helix instances, i.e. their rotation posets are H(18;3,4) and H(8;2,3) (our own structural analysis, `work/A6_structure/`). So the helix poset was realised in published instances at k = 2, 3 without being identified as a family. The family, the general construction, its proof, and all values for k >= 4 (n >= 9) are not in any source we found. |
| Overall F06 verdict | **No collision; partial prior art for the n = 5, 7 cases of the structure.** Novelty class: new result (improved lower bounds + explicit family). The verdict stays provisional because several key sources were seen only at abstract/metadata level (§4). |

## 2. Source records

Format: authors; year; title; venue; DOI/URL; inspection level; peer reviewed; relevance; what it implies for F06; verdict.

**N1. R. W. Irving, P. Leather (1986).** "The complexity of counting stable marriages." *SIAM J. Comput.* 15:655-667.
doi:10.1137/0215048. Inspection: **abstract** (Crossref, zbMATH Zbl 0611.68015) plus secondary descriptions read in full
in N6, N7, N9 and OEIS A005154 (the recurrence g(N) = 3g(N/2)^2 - 2g(N/4)^4, g(1) = 1, g(2) = 2, N a power of 2,
p. 657). Peer reviewed. Relevance: origin of the rotation poset / ideal bijection and of the Ω(2.28^n) family for
n = 2^t. Implication: the IL family exists only for powers of 2 (values 1, 2, 10, 268, 195472). It is a recursive
doubling, not a two-track lag schedule, and it says nothing about odd n. Per N7 (Remark 1.1), the IL poset-realisation
construction has preference-list lengths that depend on the poset and a number of agents that depends on both the
number of elements and the number of Hasse edges. **No collision.** Full text not read (paywalled). The details of
the IL instances are UNVERIFIED_FROM_MEMORY beyond what N6/N7/N9/A005154 state.

**N2. D. Gusfield, R. W. Irving, P. Leather, M. Saks (1987).** "Every finite distributive lattice is a set of stable
matchings for a small stable marriage instance." *J. Combin. Theory Ser. A* 44:304-309. doi:10.1016/0097-3165(87)90037-9.
Inspection: **abstract + zbMATH review** (Zbl 0616.06009; Semantic Scholar abstract). Full text blocked: ScienceDirect
returned a bot challenge and CORE (core.ac.uk/download/pdf/82450004.pdf) returned 403. Peer reviewed. Relevance: the
question in the task brief, i.e. whether this implies that H(2k^2;k,k+1) can be realised with 2k+1 men. Abstract,
verbatim: "for any distributive lattice L of k elements, constructs an instance of size at most k^2 - k + 4. Further,
... if the smallest instance for lattice L has size 2n, then the construction in this paper has size at most n^4/4".
The zbMATH reviewer states the second bound as n <= n_0^4/8 and says "No proofs are given". Implication: the bounds
are in terms of the number of *lattice* elements (1790 for the k = 5 helix, so a size bound of about 3.2 million) or
the unknown minimum n_0. Neither yields 2k+1, and the paper gives no explicit small instance for any specific poset
family. **It does not imply** that H(2k^2;k,k+1) is realisable with 2k+1 men, so it does not anticipate F06.
**No collision.** Caveat: we read only the abstract and review. That the construction uses the poset of
meet-irreducibles comes from the zbMATH review.

**N3. E. G. Thurber (2002).** "Concerning the maximum number of stable matchings in the stable marriage problem."
*Discrete Math.* 248:195-219. doi:10.1016/S0012-365X(01)00194-7. Inspection: **metadata + zbMATH review**
(Zbl 0997.05002: "proves that f(n) is strictly increasing, and derives lower bounds for f(n)") + secondary descriptions
(N6 §1, N9 p. 2, OEIS A357271/A069124/A069156/A005154, N13). Full text not reachable: ScienceDirect was blocked, the
Biola repository link (digitalcommons.biola.edu/faculty-articles/640) now redirects to a library archive page, and
Unpaywall lists only the publisher copy. Peer reviewed. Relevance: the composition lower bounds for all n (A357271
values: 71, 330, 1231, 6720, 25011, 200832, 637336 at n = 7, 9, ..., 19). Implication: F06 exceeds A357271 at n = 7 (as
does Ong 81), 9, 11, 13, 15, 19, and falls below it at n = 17 and n >= 21. Thurber's constructions are compositions of
power-of-2 (IL) Latin blocks and pseudo-Latin subsquares (A069124 comments by Eilers, May 2025). Nothing in the
secondary descriptions suggests a two-track lag schedule. **No collision** (provisional: full text unread).

**N4. D. E. Knuth (1976).** *Mariages stables.* Presses Univ. de Montréal; web page
https://www-cs-faculty.stanford.edu/~knuth/ms.html. Inspection: **metadata** (via OEIS A357269 = Research Problem 5;
A005154 says it "gives 10 matchings illustrating a(2)"; per N6/N9/N13, Knuth analysed the IL recurrence to obtain
2.28^n). Book. Relevance: origin of the problem. **No collision** (no odd-n constructions are known to be in it; this is
UNVERIFIED_FROM_MEMORY, since the book was not read).

**N5. A. T. Benjamin, C. Converse, H. A. Krieger (1995).** "How do I marry thee? Let me count the ways." *Discrete
Appl. Math.* 59:285-292. doi:10.1016/0166-218X(95)80006-P. Inspection: **zbMATH review** (Zbl 0827.05004) +
metadata. Peer reviewed. Relevance: a Latin construction for **even** order that is "comparable to a known lower
bound when the order is a power of 2". Implication: even orders only; Latin profiles (rank sum n+1). The helix
instances are not Latin (they have size-2 rotations and non-constant rank sums). **No collision.**

**N6. A. R. Karlin, S. Oveis Gharan, R. Weber (2017/2018).** "A Simply Exponential Upper Bound on the Maximum Number
of Stable Matchings." arXiv:1711.01032; STOC 2018, pp. 920-925, doi:10.1145/3188745.3188848 (per OEIS A005154).
Inspection: **full text** (arXiv v2, sha256 cfa83be29dd2ded7...). Peer reviewed (conference). Relevance: upper bound
c^n. Lower-bound survey (§1): 2^{n/2} trivial; IL Ω(2.28^n) for powers of 2; BCK; Thurber 2.28^n/c^{log n} for all n;
"To date, this lower bound of Ω(2.28^n) is the best known." No small-n tables or odd-n constructions. **No collision.**

**N7. C. T. Cheng, W. Rosenbaum (2020/2021).** "Stable Matchings with Restricted Preferences: Structure and
Complexity." arXiv:2008.08480v2 (later version EC'21/TEAC, UNVERIFIED_FROM_MEMORY). Inspection: **full text read for
intro, §1-§2 (constructions)** (sha256 056159bc650c7d09...). Peer reviewed (version-dependent). Relevance: the best
general *poset-realisation* constructions. Their generic algorithm realises any poset P with O(p+q) agents (4p agents
with a single colour), and k-range instances with O(kp) agents when H(P) has pathwidth k. Remark 1.1 describes the IL
construction as having incomplete lists, men's lists of length <= 3, and women's lists of unbounded length.
Implication: for P = H(2k^2;k,k+1) (p = 2k^2) these constructions need Θ(k^2) people per side or more, not 2k+1. The
helix's compactness (each man has up to 2k+1 stable partners, and the 2k^2 rotations sit close to the n(n-1)/2 =
2k^2+k ceiling for size-2 rotations) is not obtained by any generic realisation. **No collision**; this shows
that realising this poset compactly is not automatic.

**N8. C. Palmer, D. Pálvölgyi (2020).** "At most 3.55^n stable matchings." arXiv:2011.00915v2 (journal version
UNVERIFIED). Inspection: **full text** (sha256 5848222ee06570ad...). Peer-review status UNVERIFIED. Relevance:
3.55^n upper bound via tangled grids. Every rotation poset is a subposet of an n×n tangled grid (Prop. 12), so a
poset has at most n^2 elements. Concluding remarks: Clay Thomas showed TG(n) = Ω(4.17^n) "by modifying the
construction from [IL86]". Also: "We do not believe our upper bounds to be tight; the truth is probably closer to the
known lower bounds". No small-n values. The same content is in Palmer's BIRS 22w2245 talk slides (full text, sha256
f03d94632809432b...). **No collision.**

**N9. Clay Thomas (2019).** "A recurrence giving a lower bound for stable matchings." OEIS A005154 attachment,
https://oeis.org/A005154/a005154.pdf. Inspection: **full text** (sha256 073f4b563f741c54...). Not peer reviewed.
Relevance: asymptotics of the IL recurrence (s ≈ 2.280142). Cites [Thu02, appendix A] for the recurrence. **No
collision.**

**N10. R. Ong, B. Ang, A. Ho, D. Eilers, J. Marks, G. Buzi (2024/2025).** "Improved lower bounds for n=7, 9, 11, 13,
15" (OEIS file https://oeis.org/A357271/a357271_1.txt) and poster "Improved Hill Climbing for the Stable Marriage
Problem", IFoRE 2024 (https://www.jstor.org/stable/community.39515645). Inspection: **full text of the file** (already
stored as `oeis_a357271_1_ong2025.txt`). The poster was **not readable** (JSTOR page fails to load for automated
fetch). Not peer reviewed. Relevance: the strongest current small-n bounds (81, 365, 1690, 7123, 27059). The file
contains only ranking tables and the numbers, with no structural description. Implication: F06's values exceed all
five. **Partial prior art:** our analysis (`work/A6_structure/poset_structure.out`, `levels.out`) shows that their
order-7 instance has 18 rotations, all of size 2, with rotation poset H(18;3,4) (a helix), and that their 365/1690/7123
instances are defective helices. A helix instance was therefore published at n = 7 but not recognised as a family,
and the family's values at n >= 9 are new. The poster may contain a structural remark we have not seen (open risk).
**Verdict: partial prior art (structure at n = 7), no collision on values.**

**N11. Biola University news (2025-03-10).** "Three Biola students make significant discoveries regarding a matching
algorithm." https://www.biola.edu/blogs/biola-news/2025/three-biola-students-make-significant-discoveries-regarding-a-matching-algorithm.
Inspection: full text (previous run, S16; re-confirmed by snippet today). Not peer reviewed. No numbers, no structure.
**No collision.**

**N12. D. Eilers (OEIS entries, 2022-2025).** A357269 (rev. #30, May 16 2025), A357271 (rev. #23, May 26 2025),
A351413, A368419, A069124 (Eilers comments May 2025), A069194, A371810. Inspection: **full text** (re-fetched
A357269/A357271 today: `novelty_audit_2026-10-03_v8tfe7/A357269.now.txt`, `A357271.now.txt`; both unchanged).
Not peer reviewed. Relevance: M(5) = 16 by MiniZinc ("in preparation" paper: D. R. Eilers, "The Maximum Number of
Stable Matchings in the Stable Marriage Problem of Order 5 is 16"). Eilers' 1999 pseudo-Latin technical report (ICC
TR1999-2) is cited by Thurber (snippet only). **"Eilers 2016": no such item found.** OEIS cites no 2016 Eilers work,
and web searches for one returned nothing. The physics review (N14) credits Eilers with the exhaustive proof of f(4)
= 10 and its uniqueness, citing Thurber 2002. Implication: the order-5 extremal instances (176130 reduced ones, A368419)
include ones with rotation poset H(8;2,3) (our A4 CP-SAT instances), so the helix structure appears at k = 2 among
known extremal instances (**partial prior art, structural**). No values above A357271 except via Ong et al. **No
collision on values.**

**N13. M. Borodin et al. (11 authors, incl. T. Khovanova) (2021/2023).** "Sequences of the Stable Matching Problem",
arXiv:2201.00645 (**full text**, sha256 fdad42b775ca9604...); and "The Stable Marriage Problem and Sudoku", College
Math. J. (2023) doi:10.1080/07468342.2023.2261183 (abstract). Peer reviewed: CMJ yes; the arXiv sequences paper
UNVERIFIED. Relevance: Latin-profile sequence A069124 (1, 2, 3, 10, 12, 32, 42, 268, ...) presented as a lower bound.
No values above those, no odd-n constructions. **No collision.**

**N14. A. Fenoaltea, I. Baybusinov, J. Zhao, L. Zhou, Y.-C. Zhang (2021).** "The Stable Marriage Problem: an
Interdisciplinary Review from the Physicist's Perspective", arXiv:2103.11458 (Physics Reports version UNVERIFIED;
author list taken from memory, UNVERIFIED_FROM_MEMORY). Inspection: **full text of §5.3.1** (sha256
9c36a8747abce57e...). It restates the IL recurrence, Knuth's 2.28^n and Thurber; nothing new at small n. **No
collision.**

**N15. Y. Ishida (2026).** "Regular anti-phase templates in the stable marriage problem: a generator criterion, its
converse, and a counting bound", arXiv:2607.10306v1 (version 15, July 2026). Inspection: **full text** (sha256
042bd5b194c2b2c8...). Not peer reviewed. Relevance: group-template (Latin, constant rank sum) instances P(G,A). Counting
bound n + Σ(2^{[G:<q_b>]} - 2). Examples: Klein template = 10 at n = 4 with rotation poset A2⊕A2⊕A2; Z6 example 24.
Open Problem 4 asks how large |Stab(P(G,A))| can be. No odd-n values beyond small cases. For prime n the templates
have exactly n stable matchings, so they are useless for odd prime n. **No collision.**

**N16. Y. Ishida (2026).** "A Quadratic Lower Bound for the Shield Number of the Stable Marriage Problem...",
arXiv:2609.17418v1. Inspection: **full text skimmed** (sha256 9c863e094ffceda4...). About blocking pairs (the shield
number), not the number of stable matchings. **No collision.** Also checked: Ishida arXiv:2609.19237 (deferred
acceptance operator formulation) and arXiv:2607.03167 (Euler constraints / complete bipartite preference structures),
full text grep: no stable-matching counts. **No collision.**

**N17. C. En, Y. Faenza (2025).** "All finite lattices are stable matching lattices", arXiv:2504.17916v3.
Inspection: **full text read for the background section** (sha256 8d0c60641976e9f0...). Relevance: restates Gusfield-Irving 1989
Thm (every poset is a rotation poset; GI instance computable in O(|X|^2) time) and Blair 1984. Generic realisation
sizes are polynomial in |X|, nothing near 2k+1. **No collision.**

**N18. D. Gusfield, R. W. Irving (1989).** *The Stable Marriage Problem: Structure and Algorithms*, MIT Press.
Inspection: **metadata + secondary** (N7 says its §3.8 presents the IL realisation construction; N17 Thm 11; OEIS
A005154 cites p. 25 for the IL recurrence; A357269 cites Open Problem #1). Book, not read. Relevance: the remaining
risk that "realise a poset with size-2 rotations on two tracks" is a textbook exercise. Nothing in the secondary
sources suggests a compact (2k+1)-person realisation of a lag poset. **No collision found** (UNVERIFIED: book unread).

**N19. Citing-work sweeps (Semantic Scholar Graph API, citations of N3, N6, N8, N5, N2, N1; 2023-2026 items
listed).** Thurber 2002: 36 citing works, 4 since 2023, none about small-n lower bounds. KOW: 31, of which Ishida
2607.10306, Sheng-Yokoi 2607.07160, a parameterized SM/SR paper (2603.26943), priority-neutral lattices (2404.02142)
and others are relevant only as background. Palmer-Pálvölgyi: 5 (Samotij's ICM 2026 entropy survey 2607.24414, among
others). BCK: 20 (Ishida 2026, Danilov 2023 review). GILS: 36, none since 2023 relevant. IL 1986: 250, with about 34
items since 2023 skimmed by title: model counting (Kůla et al., AAMAS 2026, counting with k preference classes),
choice-function lattices (Karzanov), etc. Nothing gives maximum-count constructions. Inspection: metadata/abstract.
OpenAlex was BLOCKED (daily rate budget exhausted). Google Scholar was not queried directly; the WebSearch engine was
used instead. **No collision.**

**N20. Other items checked and found irrelevant:** J. Hidakatsu, MA thesis (U. South Carolina, 2016), "Structure of
the Stable Marriage and Stable Roommate Problems and Applications" (full text grep: no max-count material); UCI ICS 269
seminar (2022-10-28, R. Gangam presenting Thurber 2002; snippet only, page now 404); R. Weber PhD thesis (UW 2020,
"Pairing Things Off", abstract only, PDF download failed with proxy 502); ELTE 2022 MSc thesis (download reset;
unknown content); Glitzner-Manlove, Pittel, Hoffman-Levy-Mossel (random/roommates, metadata only).

## 3. Search log (§12 steps 4, 5, 6, 9, 12)

* **OEIS** (28 queries, outputs in `novelty_audit_2026-10-03_v8tfe7/oeis_*.txt`, 24 with "No results"): the full
  helix diagonal 3,16,81,388,1790,8048,35525,154684,666498 and seven sub-windows, plus the next term 2848096; the
  new-record sequence variants 1,2,3,10,16,48,85 / 3,10,16,48,85 / 16,48,85 / 85,268,388 / 10,16,48,85,268,388 /
  388,1000,1790 / 1790,6472,8048; fixed-k rows of the helix ideal counts (k = 3: 1,2,4,8,12,16,21,...; k = 4:
  1,2,4,8,16,24,32,42,55,68,81,94, generated by `helix_ideals.py`, which was cross-checked against brute force on 45
  (R,k) cases and printed `helix_ideals.out`). Keyword searches: "stable matchings helix", "two track" stable matching
  (no results), "rotation poset stable" (7 generic hits: Catalan, Pell, ...), "stable marriage lower bound" (8 hits,
  all the known A-numbers), "stable matchings" (49 hits) and "stable marriage" (53 hits), reviewed by title: nothing
  new. A005154 fetched.
* **arXiv API** (sorted by date): abs:"number of stable matchings" (12 hits; newest relevant Ishida 2607.10306);
  "stable matchings" AND maximum AND instance (20 hits, none relevant); au:Ishida AND stable (4 SMP papers, all
  checked); abs:"rotation poset" (5); abs:"distributive lattice" AND "stable matchings" (13; En-Faenza, Karzanov,
  Cheng-Rosenbaum). XML in `novelty_audit_2026-10-03_v8tfe7/arxiv_*.xml`.
* **Web** (about 12 queries): GILS title; Thurber pdf; 2025/2026 new instances / hill climbing / Eilers; the exact
  values 1790/8048/35525/666498 together with "stable matchings"; Eilers 2016; Ong et al. poster title; "rotation
  poset" + max + odd n; "size-2 rotations" lattice construction; UCI seminar. No hit carries any of the new values or a
  helix/lag/two-track construction.
* **zbMATH Open API**: reviews of IL 1986, GILS 1987, BCK 1995 and Thurber 2002 read. KOW review unavailable due to
  licensing.
* **Not accessible**: full texts of IL 1986, GILS 1987, Thurber 2002, BCK 1995 (publisher bot walls); the Ong et al.
  poster (JSTOR); the Weber thesis (proxy 502); the Converse 1992 thesis; the Gusfield-Irving 1989 and Knuth 1976
  books; Manlove 2013.

## 4. Residual risks and what would change the verdict

1. **Thurber 2002 full text** (25 pp, with appendices A-C) is the most likely place for an odd-n construction better
   than the composition values. However, its values are recorded in OEIS A357271 by Eilers, who has read it, and they
   are below F06's at n = 9..15 and 19. A collision on *values* is therefore very unlikely. A *structural* overlap (a
   lag-type construction used only as a building block) cannot be excluded without reading it.
2. **The Ong et al. poster** could describe the structure of their instances. Their own values (365, 1690, 7123) are
   defective helices, which suggests they did not have the clean family.
3. **Gusfield-Irving 1989 §3.8 and exercises**: the poset-realisation construction there is the IL construction,
   whose size depends on the poset (N7). An exercise constructing many stable matchings at odd n cannot be excluded.
4. **Eilers' unpublished work** (the order-5 paper "in preparation") and later Biola student projects may contain the
   same instances. Since the order-5 extremal instances include helix ones, Eilers may have seen the k = 2 structure.
5. Recommended before any public action: obtain Thurber 2002 and GILS 1987 full texts through a library (human
   owner); ask nobody yet (§3.4 public-action rule).

## 5. Novelty classification (§10)

F06 = **new result, provisionally**: explicit family S_k with rotation poset H(2k^2;k,k+1); improved lower bounds
M(9) >= 388, M(11) >= 1790, M(13) >= 8048, M(15) >= 35525, M(19) >= 666498, and (F03) M(7) >= 85. **Partial prior
art:** helix-structured instances already published at n = 5 (extremal order-5 instances, Eilers/A368419 population)
and n = 7 (Ong et al. 81), not identified as a family. **No collision** found in any source at any inspection level.
The audit stays below full-text level for N1-N5 and N18, so the novelty gate counts as *provisionally passed*, not
closed.
