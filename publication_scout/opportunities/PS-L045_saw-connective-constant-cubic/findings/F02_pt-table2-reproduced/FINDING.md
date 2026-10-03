# F02 Pönitz–Tittmann Table 2 reproduced exactly (d = 2, k <= 22; d = 3, k <= 14)

Opportunity: PS-L045 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For all 16 entries of PT (2000) Table 2 for d = 2 (k = 4..22) and d = 3 (k = 4..14), the memory-k constant mu(d,k)
computed here rounds up (4th decimal) to the published value. In particular, with exact integer Collatz–Wielandt
certificates, 4.7386306999 <= mu(3,14) <= 4.7386308312, so PT's 4.7387 and Kim–Pinna's 4.73871 are valid
upper bounds produced by the k = 14 automaton. Computationally certified (upper and lower certificates for (3,14)).

## Evidence
`work/A1_pt_automaton/build.cpp`, `RESULTS_SUMMARY.txt`, `reproduction/REPRODUCTION.md`.
Certificates: `verification/check_cert.py` (rows 759,774 for (3,14): PASS, 3/3 negative controls rejected),
`verification/check_lower.py` (`check_lower_d3k14.out`: 759,774 rows, PASS, 2/2 negative controls rejected).

## Verification
Automaton counts equal OEIS A001412/A001411 for n <= min(k+1,16); independent Python window automaton agrees for small
k; separate C++ age-set implementation agrees for (3,12), (3,14). All agent-written.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (minor; supporting material only).

## Caveats and open questions
PT's own automaton had fewer states (Couronné: his k=22 had 13.7M states, "about 60% larger" than PT's); ours has
11.8M at k=22 — the value mu(d,k) is automaton-independent, so this does not matter.

## Provenance
claude/jolly-faraday-tnc5k0, 2026-10-03. Reproduce: `cd work/A1_pt_automaton && g++ -O2 -o build build.cpp && ./build 3 14 out/d3k14`.

## Promotion
Not promoted.
