# Independent Verification Protocol

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

Every serious branch must satisfy this protocol.

## Verifier-first
Before optimizing search, implement a minimal exact verifier directly from the mathematical definition. Keep it independent of the search implementation.

## Two implementations
For a claimed result, require at least two independent verification paths where feasible:
- different language/library or algorithm;
- exact arithmetic;
- no shared parsing assumptions beyond the documented certificate format.

## Tests
Include:
- known positive examples;
- known negative examples;
- boundary/degenerate examples;
- randomized property tests;
- mutation tests: perturb a valid certificate and ensure rejection.

## Reproducibility
Record:
- source commit;
- runtime and hardware;
- dependency versions;
- deterministic random seeds;
- command line;
- SHA-256 of certificate;
- wall-clock time;
- searched range / parameter domain.

## Proof claims
A finite exhaustive search may prove a finite statement only if completeness of enumeration is justified. A natural-language argument is not a proof merely because an LLM generated it. Formalize in Lean or provide a conventional proof suitable for expert review when feasible.

## Result labels
Use only:
- `EXPERIMENTAL_SIGNAL`
- `VERIFIED_FINITE_RESULT`
- `CANDIDATE_COUNTEREXAMPLE`
- `CANDIDATE_CONSTRUCTION`
- `PROOF_DRAFT`
- `INDEPENDENTLY_VERIFIED_CANDIDATE`

Reserve `SOLVED` for a result that survives independent mathematical review and current prior-art checking.
