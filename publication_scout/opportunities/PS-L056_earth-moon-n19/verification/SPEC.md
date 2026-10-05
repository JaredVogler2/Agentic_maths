# PS-L056 publication verification specification

## Scope

This gate verifies the **frozen evidence chain** for the proposed theorem

> Every finite simple biplanar graph on 19 vertices is 9-colourable.

It deliberately distinguishes three evidence classes:

1. **Definition-level arithmetic / branch coverage**, recomputed here from the formulas.
2. **Finite search evidence already committed to this repository**, checked for completeness, agreement, uniqueness and negative controls by a short standard-library program.
3. **External mathematical inputs**, pinned by immutable identifiers and audited separately. The local gate does not transform a cited theorem into a new formal proof.

Passing the gate means the package is internally self-consistent and reproducible at the level stated below. It does not mean peer review, independent human verification, or an unconditional Lean formalization.

## Frozen theorem tree

Starting with a non-9-colourable biplanar graph on 19 vertices:

1. the through-18 theorem forces a minimal counterexample to be 10-critical on all 19 vertices;
2. if alpha <= 2, Szeider 2026 excludes it;
3. if alpha >= 3, choose an independent triple and a 9-critical core Q in its deletion;
4. the core order t is in 11..16;
5. the exact lower-bound formula leaves only t = 11, 12, 15, 16;
6. those four leaves are respectively excluded by:
   - t=11: frozen exact SAT + verified-DRAT record + independent CEGAR;
   - t=12: diamond proof;
   - t=15: repaired hand proof plus independent finite checks;
   - t=16: frozen exhaustive base/attachment computation plus independent reconstruction/referee checks.

## Definition-level arithmetic

For k=9 and 11 <= t <= 16,
[
f_9(t)=inom t2-(t-9)^2-1
]
and, with |W|=16-t,
[
L(t)=27+f_9(t)+6|W|-inom{|W|}{2}.
]
The checker requires
[
(L(11),ldots,L(16))=(97,101,103,103,101,97)
]
and derives the surviving set {11,12,15,16} from L(t) <= 102.

## Leaf 11 frozen evidence

Required properties:

- primary result log has exactly cases 0..298 once each and every `sat` value is false;
- DRAT verification record has exactly cases 0..298 once each, `cadical_exit=20`, and `drat_verified=true`;
- the union of the three CEGAR logs covers exactly cases 0..298, every result is `unsat=true`, and duplicate records, if any, agree;
- `cases.txt` and the independent orbit checker remain committed;
- negative-control record remains committed.

The gate validates the records, not the absent multi-gigabyte transient DRAT proof corpus. The expert packet says this explicitly.

## Leaf 16 frozen evidence

Required properties:

- `bases_alpha2.g6` has exactly 1,522 nonempty records;
- the keyed alpha=2 attachment log has exactly 1,522 unique graph6 records, each marked `ok` and each reporting zero extensions;
- `bases_alpha3.g6` has exactly 42 records;
- the keyed alpha=3 attachment log has exactly 42 unique graph6 records, each marked `ok` and zero extensions;
- the independent geng+C core log has four shards whose retained counts sum to exactly 500,000;
- the two final-base sets contain no duplicate graph6 strings.

The expensive generation is not rerun in ordinary CI. Its exact committed artifacts are frozen by `manifest.sha256`; the publication packet records the independent SMS/geng agreement and referee reconstruction.

## t=12/t=15 proof checks

CI reruns the lightweight referee programs:

- `arith.py`: critical-edge arithmetic and branch tables;
- `diamond.py`: all trimmed list assignments for the diamond lemma;
- `dg.py`: DG(7) criticality/colouring/rainbow facts;
- `w2.py`: exhaustive W2 triple check;
- `g4_check.py`: explicit repaired W2-k3 matching construction.

The manuscript's proof remains the primary mathematical argument. These scripts are redundant falsification checks.

## Negative controls

`chain_check.py` performs in-memory mutations and requires its validator to reject:

- one leaf-11 primary case changed to SAT;
- one DRAT record changed to unverified;
- one CEGAR case removed;
- one leaf-16 extension count changed from zero to one;
- one branch lower bound changed so a forbidden t would incorrectly survive.

The gate fails if a negative control is not detected.

## External dependencies

### Through 18

Repository and commit:
`EpsilonPhoenix/earth_moon_small_order@47c8a9b928835365ae28e082f37263451a734805`.

The full publication workflow clones that public repository at this exact commit and attempts its clean verification command. If the external toolchain cannot be installed, the gate fails rather than silently skipping.

Trust boundary: its Lean theorem is conditional on explicit graph-reduction and finite-case inputs; its human proof plus finite checkers discharge those inputs outside Lean.

### alpha <= 2

Stefan Szeider, arXiv:2609.28102 (2026-09-23); Zenodo 22913639 v1; archive MD5
`1f3d3ffbe47c007970571323a3daaee6`.

The 2.2 GB supplement is not redownloaded in every private CI run. It is an external cited theorem whose formal computational supplement is independently versioned and archived.

## Pass semantics

`verify_publication.sh` writes `verification/PASS.txt` only after every mandatory local stage succeeds. GitHub Actions uploads the log and PASS file. A passing workflow is evidence for package level 9; the remaining terminal gate is expert-review packaging and an explicit correlated-verification caveat.
