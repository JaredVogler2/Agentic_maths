# P10 — Diophantine Construction Miner

## Mission
Find low-attention open Diophantine construction problems whose positive answers are small exact certificates, then attack them with arithmetic structure rather than blind integer search.

## Target selection
Search current open-problem collections, recent papers/surveys, OEIS, and authors' maintained problem lists for:
- integer/rational solutions to polynomial systems;
- record-breaking rational/integer points;
- simultaneous square conditions;
- equal-sum/equal-product constructions;
- rational-distance configurations;
- elliptic/hyperelliptic curve rational-point construction questions.

Require a precise exact verifier and credible open-status evidence.

## Attack toolkit
- modular sieves over many primes;
- CRT assembly;
- local solubility filters;
- lattice reduction (LLL);
- meet-in-the-middle;
- rational parameterization;
- elliptic curve descent/rank computations;
- Mordell-Weil sieves;
- p-adic constraints;
- Gröbner bases/resultants;
- SAT/SMT for bounded bit-vectors only when mathematically faithful;
- GPU search for embarrassingly parallel residual spaces.

## Agent roles
The constructor seeks objects. The arithmetic analyst derives necessary conditions. The search engineer optimizes enumeration. The verifier independently checks exact equations. The literature agent attacks novelty.

## Output
For every target, store equation system, normalization/symmetry, modular exclusions, searched height/range, code, and certificates. Negative searches must state exactly what bounded domain was exhausted.
