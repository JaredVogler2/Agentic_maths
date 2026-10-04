# F01 Openness gate: open problem 10 is open for m = 4; best known lower bound on sup C*/β* at m = 4 is 4/3

Opportunity: PS-L005 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
(a) Woeginger's Open problem 10 ("Prove that any instance of Om‖Cmax satisfies Cmax* ≤ 3β*/2", STACS 2018, p. 4:8;
identical as Open problem 11.5 in Elements of Scheduling Ch. 11) is open for m = 4 as far as a full-text reading of
both statements plus a snippet-level search of 2019–2026 work can tell (2026-10-04).
(b) The best lower bound on ρ(4) = sup C*/β* over O4 instances that is implied by the sources read is **4/3**, from
Woeginger's instance W(3) (three jobs p_jj = 2, one job (1,1,1); β* = 3, C* = 4) plus an empty fourth machine.
Woeginger's W(4) gives only 5/4. No source read or found states a better m = 4 lower bound or any m = 4 upper bound
below 2. (c) The lead record's phrase "lower-bound instances approach 3/2 as m grows" is correct
(ratio (⌈m/2⌉ + m − 1)/m); at m = 4 the family member itself is 5/4, not 4/3.
Status: literature observation (reading), not a theorem.

## Evidence
`literature/SOURCES.md` (S1, S2 full text with sha256; S3 abstract + snippet; searches 1–10). Reproduction of the
family values: F02.

## Verification
One agent's reading. The quotes were extracted with pdftotext and compared with the scout's 2026-09-27 hashes (same
files). Not independently re-read.

## Novelty
Novelty class (§10): literature identification of the status (no new result). Gaps: forward citations of S1/S4
(OpenAlex/S2 rate-limited), the EJOR 2021 survey (S6) and the J. Sched. dense-schedule paper (S5) were not read
(owner tasks O1–O3). A snippet attributes to Sevastyanov–Tchernykh 1998 the conjecture ρ(m) = 3/2 − 1/(2m) for odd m
(UNVERIFIED, snippet only).

## Caveats and open questions
An unpublished or Russian-language computation by the Novosibirsk group for m = 4 cannot be excluded.

## Provenance
Agent run 2026-10-04, branch claude/jolly-faraday-7vsbpx. Reproduce: download S1 and grep "Open problem 10".

## Promotion
Not promoted.
