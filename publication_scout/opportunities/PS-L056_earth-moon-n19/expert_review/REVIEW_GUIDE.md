# Independent review guide — PS-L056

## Proposed result

**Every finite simple biplanar graph on 19 vertices is 9-colourable; equivalently, N10 >= 20.**

Status: proposed computer-assisted result pending independent human review and specialist bibliographic confirmation.

## Why this may matter

This advances the finite-order frontier of the Earth–Moon problem by one vertex beyond the current through-18 computer-assisted result. It also joins the 2026 alpha<=2 theorem with a complete alpha>=3 order-19 exclusion.

## Fastest review path

1. Read `MANUSCRIPT.md`, especially Sections 3–8.
2. Read `audit/ORDER19_CHAIN_AUDIT.md`.
3. Scrutinize `proof/T12_T15_PROOF_v2.md` §2.6 (W2).
4. Read the two finite-leaf evidence notes.
5. Inspect `verification/SPEC.md` and `chain_check.py`; run the one-command publication gate if desired.

## What we want you to attack

- Is the through-18 external theorem strong enough exactly where used?
- Does the alpha<=2 theorem interface correctly with the alpha>=3 split?
- Is any core order t omitted by the edge-count reduction?
- Is the t=15 Gallai/blocking/W2 argument sound under the stated criticality convention?
- Do the t=11/t=16 encodings certify exactly the mathematical statements used?
- Is the all-order-19 conclusion already in the literature?

## Evidence status

Frozen scientific source commit: `0cd567d7436bb31eacf0520ce93a6c3acb6ae28d`.
CI/reproduction status: GitHub Actions infrastructure was failing before job startup on 2026-10-05; a green run is required before the package is sendable.
Formal status: not end-to-end formalized in Lean.
Novelty status: apparently new; specialist bibliographic confirmation required.

## If you find a problem

Please identify the exact statement, proof step, file or computational specification if possible. The frozen package will not be silently edited; a correction will create a new package version.
