# take2 scouting report — curated open-problem lists

Scout area: curated open-problem lists — erdosproblems.com (finite / computational handle only; AI-lab competition
assessed), AIM problem lists (aimpl.org), FrontierMath Open Problems (Epoch AI), MathOverflow threads on computationally
amenable open problems, Open Problem Garden, follow-ups to R. K. Guy's *Unsolved Problems in Number Theory* (UPINT),
A. Dujella's Diophantine m-tuples / elliptic-curve pages (excluding the rational Diophantine septuple = T2-R02).

Date of this pass: 2026-09-26. Governing program: `Prompt2` (sections 1, 2, 4, 22). Naming: provisional keys only
(`CL-...`); no `T2-Nxx` numbers are assigned here (the pool clerk assigns them, see `take2/README.md`).

Exclusions honoured: Baillie–PSW (T2-R01), rational Diophantine septuple (T2-R02), Earth–Moon (T2-R03), IRDCS covering
problems (T2-R04, T2-R05), Gog–Magog (T2-R06), odd / divisible-by-k IRDCS (T2-N01). Candidates already written by
sibling scouts (`scout_graphs.md`, `scout_numbertheory.md`, `scout_oeis.md`, `scout_geometry-designs-codes.md`,
`scout_arxiv-conjectures.md`) are not repeated; where a lead overlaps, this file says so.

Claim discipline: every "open" below means "no resolution found by the searches recorded in the candidate's status
line on 2026-09-26"; it is never inferred from the absence of exact wording. No novelty is claimed for anything in this
file (all candidates: status label CONJECTURE / open problem as stated by the cited source; any computation done here is
an EXPERIMENTAL_OBSERVATION unless marked VERIFIED_FINITE_RESULT with a reproducible script).

## Environment assumed for cost estimates

4 shared CPUs (at most 1 core per agent), 15 GB RAM; python3 (ortools CP-SAT, pysat, networkx, sympy, gmpy2, numpy),
PARI/GP (`gp`), `cadical`, nauty (`nauty-geng` ...), gcc/g++, cargo. "Cheap" = under 1 CPU-day; "moderate" = 1–30
CPU-days; "heavy" = more than 30 CPU-days.

## Resume note

An earlier run of this task was cut off by a usage limit before it wrote anything to this file (checked 2026-09-26:
file absent, no partial output). This pass starts from scratch.

## Index of candidates

(filled in as candidates are written)

## Candidates

### Landscape note (read first): curated lists are being swept in 2026 — by hobbyists with AI agents, not only by labs

Recorded 2026-09-26. This note changes the prior-art risk of every candidate below and of some repository problems.

- **erdosproblems.com.** The site database (T. Tao et al., `teorth/erdosproblems`, file `data/problems.yaml`,
  https://github.com/teorth/erdosproblems , downloaded 2026-09-26) lists 1221 problems: 590 `open`, 25 `falsifiable`
  (open, a finite counterexample would disprove), 8 `decidable` ("resolved up to a finite check"), 7 `verifiable`
  (a finite example would prove), the rest solved/proved/disproved (about 580). Quanta Magazine, "Why the Legendary Erdős
  Problems Are Falling to AI" (2026-08-03), https://www.quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803/
  (accessed 2026-09-26, search summary): as of 2026-09-11 the site had 1,220 problems with 586 solved, and "most of the
  new results had come from hobbyists and undergraduates using publicly available LLMs". The AI-contributions wiki
  (https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems) stopped being updated on
  2026-06-30.
- **The finite-check problems on erdosproblems are being computed right now** (all read on the forum pages
  https://www.erdosproblems.com/forum/thread/<n> , accessed 2026-09-26):
  - #743 (Gyárfás tree packing conjecture): the page cites Fishburn 1983 (n <= 9), but a forum comment by user
    pawelkwaczynski (2026-09-08) reports an exhaustive check at n = 12 (about 220 core-hours; n <= 11 agrees with
    [GuMa90]; code at github.com/pawelkwaczynski/erdos743; single implementation at n = 12, by the poster's own
    account). REJECTED for take2: n = 13 is 1301 top trees and far more states; the frontier moved this month.
  - #583 (Erdős–Gallai path decomposition, <= ceil(n/2) paths): exhaustive check "carried to n = 11" in forum comments
    (2026, several users, public deciders). REJECTED: n = 12 means about 1.6 x 10^11 connected graphs.
  - #375 (Grimm's conjecture, also Guy UPINT B32): verified to 10^12 on 2026-08-26 (GitHub
    `thebrockchain/grimm-conjecture-verification`, "a 52.6x extension of the previous published bound" 1.9 x 10^10 of
    Laishram–Shorey 2006), https://github.com/thebrockchain/grimm-conjecture-verification (accessed 2026-09-26, search
    summary). REJECTED: the range is being pushed by others, and a counterexample is not expected.
  - #647: "A Kernel-Checked Exclusion Certificate for Erdős Problem 647", arXiv:2608.17880 (Aug 2026). Taken.
  - #617, #307, #488, #699 each show several users "currently working on" them (reaction panel on the problem page).
  - The 8 `decidable` problems (#19, #475, #506, #551, #556, #580, #742, #848) are all "true for sufficiently large n"
    results with ineffective or astronomically large thresholds (e.g. #475 Graham's rearrangement conjecture: proved
    for all large p by combining Kravitz, Bedert–Kravitz, Costa–Della Fiore, Pham–Sauermann, Bedert–Bucić–Kravitz–
    Montgomery–Müyesser, Müyesser–Pokrovskiy; #742 Murty–Simon via Füredi 1992; #580 via Zhao 2011). None is a
    practical finite computation. Not recommended.
- **FrontierMath: Open Problems (Epoch AI)**, https://epoch.ai/frontiermath/open-problems (accessed 2026-09-26): 49
  problems, "Unsolved (40)"; every problem has a programmatic verifier, which makes the list an explicit AI-lab
  target. Solved in 2026 (per the page): Apéry-style irrationality (human+AI), approval-committee core (human+AI),
  many rational points on a genus-2 curve (AI), **elliptic curves over Q of large rank (human+AI)**, **Hadamard matrix of
  order 668 (AI; marked solved 2026-08-12, a team of three humans and Claude)**, inverse Galois problem for M23
  (human+AI), genus-2 curve with rational torsion point (AI), short superpermutations over 8, 9, 10 (AI), presentation of
  the absolute Galois group of Q_2 (AI). Still listed unsolved: **"A Baillie–PSW Pseudoprime"** (slug `baillie-psw`) —
  this is repository P01 = T2-R01, so T2-R01 now sits on an AI-lab benchmark (flag for the T2-R01 audit). "Book Ramsey
  numbers" (constructions for R(B_{n-1}, B_n) = 4n-1): constructions found for all n <= 56 and many larger n, several
  infinite families found with AI assistance in 2026; the page "stopped updating with incremental results"
  (2026-09-22). "A Ramsey-style problem on hypergraphs": solved (AI, GPT-5.4 Pro) and removed 2026-07-31. "Deciding
  unknotting number one": removed 2026-07-31 (verifier fidelity). "Large integer solutions to a cubic Diophantine
  equation": partially solved (2 of 9 equations by GPT-5.4 Pro, one by the authors; status updated 2026-03-05). Cross-
  note for sibling scouts: `scout_geometry-designs-codes.md` lists "Hadamard matrix of order 668" among unchecked
  leads — it is SOLVED (above).
- **Consequence for take2.** A curated-list problem with a cheap finite check and a visible web page now has a
  half-life of weeks to months. Every candidate below was checked for 2026 activity, and the survivors are either
  (i) very recent entries (2026 lists not yet swept), (ii) problems where the certificate needs a non-obvious method
  (so hobbyist brute force does not work), or (iii) problems whose best angle is a structural reduction plus modest
  computation. None is risk-free.

