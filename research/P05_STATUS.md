# P05 status (claimed)

**Claimed by:** session on branch `claude/optimistic-euler-em45dv`, 2026-09-23 ~21:45 UTC.
**Do not duplicate:** another session (branch `claude/optimistic-babbage-asvdof`) works on P04 only; this session works on P05.

**Target (from `research/P04_SOURCE_DOSSIER.md`, Q2):** for every n >= 17, is there an exact cover of [1,n] by
congruence classes with distinct moduli, each class hitting [1,n] at least twice, with minimum modulus >= 3?
Openness: `OPEN_CONFIRMED_FROM_CURRENT_MATHOVERFLOW_AS_OF_2026-09-23` (dossier). This session runs offline;
a web-enabled novelty/prior-art re-check is still REQUIRED before any public claim.

**Current line of attack:** a recursive lane-lifting construction that separates moduli by their 3-adic valuation.
Every modulus in the cover is a multiple of 3. The recursion needs only finitely many computed base covers. Status: in progress.
