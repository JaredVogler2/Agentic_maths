# T2-N01 research log

All times are wall-clock; all computations single-threaded (CP-SAT num_workers=1).

## 1. Openness / prior art (hostile check), 2026-09-26

Sources read in full (text extracted locally from the PDFs/HTML; hashes are of the downloaded files):

| source | URL (accessed 2026-09-26) | what was read | sha256 |
|---|---|---|---|
| P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, INTEGERS 12A (2012) #A8 (Selfridge memorial issue) | https://math.colgate.edu/~integers/a8self/a8self.pdf | all 6 pages | `abab1c54a6ebafe80418e561eea13232e3ea91cf46c1a7905be6744d00be78c5` |
| P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie Univ. 2011 (figshare 19441907) | https://ndownloader.figshare.com/files/34541747 (`02whole.pdf`) | Chapter 6 (pp. 97-107, "IRDCS with only odd moduli"), §2.4 divisibility passages | `0d1f003a77a02f33a58705c90ca590c86dd27db8052741bf3c3f8b6084a980c8` (same hash as the 2026-09-25 repository audit) |
| MathOverflow 462981, community-wiki answer by G. Myerson (last edit 2026-08-17) | https://mathoverflow.net/questions/462981 | Q1-Q4 and the updates of 2026-08-09 and 2026-08-16, plus comments | `c9cd47d74ce036287963cd6ed735bec287a15e4eaffd51519f9971758eb35134` (HTML, fetched 07:12 UTC) |

**Emanuel 2012 / thesis Ch. 6 (odd IRDCS), exact content.**
* Definition = MPS IRDCS (distinct moduli, exact cover of [1,n], every class >= 2 points), "odd" = every modulus odd.
* Exhaustive search: shortest odd IRDCS has length 83, unique up to reversal, min modulus 9, heft 1.02042, order 27.
* **Theorem 2 (= thesis Thm 6.1): odd IRDCS exist for lengths 83 to 101 inclusive.** Exhaustive counts (with
  reversals): n=84: 14 (7 up to reversal); 85: 80; 86: 382; 87: 474; 88: 152; 89: 80; 90: 4. For n >= 91 one example per
  length (Knuth DLX); for n = 99 (second example), 100, 101 the search *assumed the middle position is covered by 9*.
  Examples are printed in compact notation for 90, 91-101 (thesis) and are re-verified in `certs/emanuel/` (see §3).
* Every odd IRDCS in the exhaustive range 83..90 has minimum modulus 9 (thesis tables).
* **Open questions (Emanuel 2012 §2, verbatim in substance):** (E1) "Is it true that all odd IRDCS must use moduli at
  least as large as 9?" (E2) is the middle position always covered by 9, and why? (E3) the number of odd IRDCS decays
  from 87 to 90 "so we do not know what is happening for larger lengths"; (E4) "Are there any odd IRDCS with heft less
  than 1?" Nothing in the paper or thesis asserts existence for any length > 101 or for all large lengths.

**MathOverflow 462981 (Myerson's answer, community wiki).** Q1 (>= 3 hits) and Q2 (m_1 >= 3 for every n >= 17) are
stated without solution. Q3 ("Is there, for some n, a cover of length n with every modulus a multiple of 4?") has the
update of **9 August 2026**: *a positive answer with n = 344 and 50 distinct moduli, all divisible by 4*, compact
notation printed; "found by OpenAI Codex after a prompt from Josiah Wilson on 20 July 2026. No earlier example is known
to us; references to prior or smaller constructions are welcome." Myerson (comment 2026-08-09): "The update 9 August 2026
is not my work. I checked it and approved it." So Q3 is answered by **one length only (344)**; no statement about
other lengths, about all large lengths, about 8 | m, or about general k. Q4 (heft) update of 2026-08-16.

**MPS 2009 (via the repository audit `research/PRIOR_ART_AUDIT_2026-09-25.md`, primary source read there).**
Open Problem (3): "does an IRDCS exist with every modulus divisible by k for any value of k?" Doubling gives k = 2; the
three-lane construction from two disjoint IRDCS of length 43 gives k = 3 at length 129. MPS also ask for IRDCS "in which
no modulus is even" (= odd IRDCS, answered by Emanuel at 83..101).

**Searches for later work (2026-09-26):** WebSearch for "Odd incongruent restricted disjoint covering systems",
"incongruent restricted disjoint covering" 2025/2026, "restricted disjoint covering" 2025/2026, the Codex/Josiah Wilson
note: only MPS 2007/2009, Emanuel 2011/2012, OEIS A123298, MathOverflow 462981 and unrelated classical covering-system
papers (Hough-Nielsen restricted divisibility, Balister et al. odd coverings) were found. OpenAlex was rate-limited and
the arXiv API returned empty responses (recorded as not checked today); the repository audit of 2026-09-25 found no
citations of Emanuel 2012 in Semantic Scholar/OpenCitations/OpenAlex. The Codex certificate/note mentioned on MO was
not located by search.

**Openness verdict (label: `OPEN_AS_FAR_AS_FOUND_2026-09-26`, not a proof of openness):**
* "odd IRDCS for every n >= N0": no source claims it; the only positive data are 83..101 (Emanuel). Emanuel explicitly
  says he does not know what happens beyond 101.
* "every modulus divisible by 4 for every large n", "by 2^k", "by k (k >= 4)": no source claims any length except 344
  (k = 4). For k = 3 the repository's T2-R05 work (repository P05) gives all n >= 109 (and 98..107), `PROOF_DRAFT`.
* Emanuel's questions E1 (min modulus 9) and E4 (heft < 1) are explicitly open in the 2012 paper.

## 2. Lane-lifting design
_(in progress)_

## 3. Base certificate search
_(in progress)_

## 4. Consequences (divisible by 2, 4, 2^k, k)
_(in progress)_

## 5. Failed designs
_(in progress)_
