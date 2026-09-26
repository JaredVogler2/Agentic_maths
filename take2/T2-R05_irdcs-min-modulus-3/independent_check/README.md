# T2-R05: independent check of S11 (every modulus >= 4 for every n >= 17)

**Checker:** the take2 orchestrator session, 2026-09-26, about 07:10–07:20 UTC, at repository commit `f97d275`.
The wave A audit agent proposed S11 in `../AUDIT.md` (row S11) and added 8 certificates in `../cert_m4/`. This folder
re-checks S11 with a verifier written from the definition. It imports no repository verifier.

## Claim checked
**S11.** For n >= 1, an IRDCS of length n with every modulus >= 4 exists if and only if n >= 17.

The construction for large n (Lemma E in `../AUDIT.md`) works as follows:
* split [1, n] into the odd lane (length ceil(n/2)) and the even lane (length floor(n/2));
* lift an N3 cover (no modulus divisible by 3) onto one lane and an M3 cover (every modulus divisible by 3) onto the
  other, as defined in `src/p05/construct.py`;
* lifted moduli are 2d with d >= 2, so they are >= 4. Moduli from the two lanes cannot coincide, because 3 divides
  every modulus from the M3 lane and none from the N3 lane. There is no single class of modulus 2.

For n >= 217 the lanes have lengths >= 108 and >= 109. Put the M3 cover on a lane of length >= 109 and the N3 cover
on the other lane (length >= 108 >= 41). Both covers exist by the repository's inductive theorems, which are
conditional on the certificate hypothesis (H) of `research/P05_PROOF.md`.

## What was run
| script | what it does | result |
|---|---|---|
| `s11_check.py 17 3000` (log `s11_check_17_3000.log`) | builds E(n) for every n in [17, 3000] using the repository's N3/M3 construction, and verifies each cover with its own exact partition checker at minimum modulus 4; checks that every n in [17, 217] has a stored certificate (`results/P05/base/*`, `../cert_m4/`) accepted at minimum modulus 4; runs 80 mutation tests | E(n) valid wherever it is defined; it is undefined only at n <= 194 and n = 216, and those lengths are covered by stored certificates; 0 failures; every n in [17, 217] has an accepted certificate; 80/80 mutants rejected |
| ad hoc (same code) | E(n) for every n in [217, 20000] and at n = 100001 | all valid (19,784 lengths, 18 s) |
| `small_enum.py 24` (log `small_enum_24.log`) | its own exhaustive enumeration of **all** IRDCS of length n <= 24 | no IRDCS for n <= 10 and 12 <= n <= 16; n = 11 has exactly 2 covers, both with minimum modulus 3; n = 17 has 4 covers, all with minimum modulus 4 |

The enumeration also reproduces audit A5's counts with least modulus >= 3 (24, 80, 86, 46 for n = 21..24). The total
IRDCS counts for n = 1..24 are 0 (x10), 2, 0 (x5), 4, 6, 18, 14, 26, 84, 88, 46.

## Verdict
The computational parts of S11 are confirmed by an independent verifier. The logic of Lemma E is short and was
re-derived here: lane partition, lifting preserves the hit counts, 3-adic separation of the moduli, and d >= 2.
**Label: `PROOF_DRAFT`**, conditional on (H) exactly as the repository's Main Theorem is.
Novelty: `NOVELTY_REQUIRES_EXPERT_REVIEW` (see `../AUDIT.md` §6).

Remaining caveats:
* The N3/M3 covers for large lengths come from the repository's `Construction`, not from an independent
  implementation of the recursions. Their correctness is checked cover by cover, but an independent recursion
  implementation would remove the dependence on that code for the *proof* (not for the certificates).
* "Only if" for n <= 16 rests on two exhaustive enumerations: the repository's and this one.

## Follow-up leads (for the wave B portfolio)
* **Odd IRDCS for every large length.** Emanuel (Integers 12, 2012) proves that odd IRDCS (every modulus odd) exist
  for 83 <= n <= 101, and asks about larger lengths.
  * With a single class (r, 2) plus a lifted odd cover, an odd family for all large lengths would give a family with
    every modulus exactly divisible by 2.
  * Lane lifting with 2-adic separation would then give, for all large n, IRDCS with every modulus divisible by 4,
    by 8, and so on.
  * This bears on MPS 2009 Open Problem (3) (every modulus divisible by k) and on MathOverflow Q3.
  * Proposed as a new take2 candidate. Its openness must be checked first.
* **Minimum modulus >= M for all large n**, for fixed M >= 5. This is MPS's question on large least modulus in its
  all-lengths form. The two-lane lifting stops at 4, since lifting two separated families by 2 gives moduli >= 4.
