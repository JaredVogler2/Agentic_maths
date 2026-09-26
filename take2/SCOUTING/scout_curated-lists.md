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

