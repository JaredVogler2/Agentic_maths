# PS-L071 priority / openness recheck — 2026-10-05

Purpose: re-check the exact open question answered by F05: whether the general four-oscillator / K4 Kuramoto-power-flow system can attain all 20 real equilibria, with emphasis on avoiding confusion with the rank-one/uniform-coupling problem.

## Public-source evidence

A numerical algebraic geometry source discussing the general arbitrary-coupling system states:
- four oscillators have 20 complex equilibria in the generic complete-graph formulation;
- earlier work produced 16 real equilibria;
- Lindberg et al. improved this to 18;
- **it remained unknown whether all 20 complex equilibria can be real**.

A related Numerical Algebraic Geometry problem-session document explicitly gives an n=4 arbitrary-coupling example with 18 real solutions and asks as an open problem whether all 20 can be real.

Sources checked 2026-10-05:
https://academicweb.nd.edu/~jhauenst/preprints/bbchlsNumNonAlg.pdf
https://www3.nd.edu/~jhauenst/Leipzig2018/ProblemSessionNAG.pdf

The SIAM literature on counting/locating Kuramoto equilibria also distinguishes:
- the general arbitrary coupling matrix problem, whose complex count reaches the Baillieul–Byrnes bound;
- the rank-one / standard Kuramoto problem, where the small-n real maximum is a different and more restrictive question.

## Fresh search

Searches for:
- "all 20" + Kuramoto + equilibria;
- "20 real solutions" + positive/arbitrary coupling;
- K4 Kuramoto 20 real equilibria;
- Baillieul–Byrnes bound 20 real

found the older open-problem statements and unrelated uses of the number 20, but no indexed 2024–2026 paper claiming an all-20-real K4 arbitrary-coupling construction.

This is a bounded web search, not a complete priority certificate.

## Statement-fidelity consequence

The repository's distinction remains essential:

- **F05** targets the general K4/arbitrary symmetric-coupling problem and claims a certified 20-real instance, with all couplings positive and nonzero injections.
- It does **not** settle the rank-one/uniform-coupling maximum.
- It does **not** answer Lindberg's zero-injection question as worded; the project's P=0 analysis currently reaches 18.

## Updated verdict

**NO CURRENT PUBLIC COLLISION FOUND; OPENNESS EVIDENCE STRENGTHENED.**

Because PS-L071 already has a green publication CI run and a definition-level standard-library checker, the main remaining barrier is bibliographic/priority confirmation and an independent expert proof/certificate review, not additional search compute.

## Remaining level-8 gate

1. inspect Baillieul–Byrnes 1982 Question 5.1 / surrounding statement directly;
2. inspect the published Lindberg et al. IEEE TPWRS 2023 body and relevant thesis/material for any later 20-real construction;
3. MathSciNet/zbMATH / forward-citation search of the key Kuramoto counting papers;
4. independent expert verification of the finite 20-real certificate and the exact relationship between the polynomial root count and physical equilibria.

No ladder promotion is made by this file.
