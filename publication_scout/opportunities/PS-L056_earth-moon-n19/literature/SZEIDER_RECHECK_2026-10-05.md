# PS-L056 Szeider input recheck — 2026-10-05

Source: Stefan Szeider, *Biplanar graphs with independence number two are 9-colorable*, arXiv:2609.28102, posted 2026-09-23.

Public abstract checked 2026-10-05:
https://arxiv.org/abs/2609.28102

## Exact input needed by PS-L056

The public abstract states that **every biplanar graph with independence number at most 2 is 9-colorable**.

That statement is exactly sufficient for the `alpha(G) <= 2` branch of the order-19 reduction. The manuscript does not need a stronger interpretation.

The abstract further states that the proof uses a finite SAT-modulo-symmetries enumeration and that the computational proof, enumeration completeness, and refutations are checked in Lean 4, modulo three classical planar-graph facts.

## What this recheck does and does not establish

It establishes statement fidelity of the external theorem at the abstract level: the theorem needed by PS-L056 is literally the theorem advertised by the current preprint.

It does **not** replace:
- reading the full proof / Lean statement;
- checking the exact hypotheses of the formalized theorem;
- an independent specialist assessment of whether the result should be cited as preprint-only or in a later version.

The source remains an external dependency, but the risk that PS-L056 is using the wrong theorem statement is now low.
