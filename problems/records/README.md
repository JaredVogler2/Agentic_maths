# Evidence for review · 27 December 2026

[All problems](../README.md) · [Related work](RELATED_WORK.md) · [File manifest](manifest.json) · [Pinned evidence](https://github.com/JaredVogler2/Agentic_maths/tree/c45c2b2f0209893a0c4fda82f883babe9fac70e4/problems)

These four studies are ready for technical review. The calculations and arguments were produced with AI assistance. Checks below use alternative calculations or implementations within the same research effort. They can share assumptions and errors. No independent group has confirmed the results for this record.

## Claims and decisive tests

### [08 · Can six-state characters identify every tree from 19 leaves onward?](../08-six-state-phylogenies/README.md)

**Proposed paper.** A computer-assisted proof of the six-state threshold n₆ = 19. [An 18-leaf example](../08-six-state-phylogenies/LOWER.md) recovers the known obstruction. [The upper bound](../08-six-state-phylogenies/ARGUMENT.md) combines a finite census and induction. [The five-color construction](../08-six-state-phylogenies/FIVE.md) would cut the required census from 11,542,983 to 206,993 shapes.

**Evidence and risk.** An [independent split argument](../08-six-state-phylogenies/CLOSURE.md) checked every shape at 19–28 leaves using the same input witnesses as the insertion check. One 23-leaf witness needed the full set of state pairs. The lower-bound program found a competing tree for all 480 eligible colorings. Have a phylogeneticist try to break the reconstruction or lift on an unresolved competitor, especially the five-vertex cluster case. If the shorter reduction fails, the full census remains available. The general r-state conjecture remains open in this work.

### [11 · How far above the crystal minimum is any distinct arrangement?](../11-crystal-grid/README.md)

**Proposed methods paper.** For the fixed periodic SrTiO₃ grid model, [residue counting](../11-crystal-grid/GAP.md) and [local packing](../11-crystal-grid/AUDIT.md) raise the certified 8³ separation from over 0.0009 to over 0.35902 eV per cell. A search algorithm can use this reference to test how often it finds a true minimum up to translation.

**Evidence and risk.** Twelve direct reference-energy calculations agree. A second interval calculation at 160 bits checks the certificates using different summation parameters. Both proofs share the energy model, Fourier positivity and Arb. Rebuild the potential from the original conventions and test the packing inequality on boundary-crossing neighborhoods. At 12³ and 16³ a possible improvement is bounded by 1.797 and 8.866 eV respectively. Neither larger minimum is certified. The claim excludes continuous coordinates and other potentials.

### [09 · Are the four unresolved five-stage designs optimal?](../09-five-stage-designs/README.md)

**Proposed benchmark and algorithm.** [Enumeration and exact ranking](../09-five-stage-designs/ENUMERATION.md) give four candidate optima under the transcribed error limits. The 69-person minimax tie-break improves from 47.819991 to 47.737572 expected observations under the null. The [normalization proof](../09-five-stage-designs/NORMALIZATION.md) covers arbitrary deterministic futility cutoffs on fixed schedules with up to five looks.

**Evidence and risk.** A separate [terminal argument](../09-five-stage-designs/FRONTIER.md) forces the two minimax horizons and last cutoffs. A [schedule-first search and truncation proof](../09-five-stage-designs/EN0.md) supports both free-horizon minima. The cutoff transform passed 678,144 small path comparisons. Matching the original supplement, checking all pruning bounds independently and validating the calendar reduction are priorities. Adaptive look times and early efficacy decisions are outside scope. These are mathematical benchmarks with no clinical recommendation.

### [12 · When is the proposed fullerene lower bound valid?](../12-fullerene-clar-bound/README.md)

**Proposed data and theory note.** [Individual covers](../12-fullerene-clar-bound/COVERS.md) witness C ≥ ⌈(v−20)/10⌉ on all 16,949,099 generated records at even orders 82–126. [A constructive proof](../12-fullerene-clar-bound/FLIPS.md) gives C ≥ ⌈(v−6k)/9⌉ for the specified leapfrogs with k diagonal flips and distinct pentagon pairs. Every such graph with v ≥ 180 meets the target.

**Evidence and risk.** [Two generators](../12-fullerene-clar-bound/CENSUS114.md) agreed on the complete set of 1,008,444 canonical codes at 114 vertices. Other orders rely on the generator's coverage. A witness bounds C from below. The numerical target has smaller exceptions, and its precise attribution needs checking. Repeat the generator comparison at another order and look for a counterexample outside the construction before generalizing.

## Reproduce the checks

Use a checkout containing this record and the listed problem files. Run from the repository root. The first command needs only Python 3. The offline replay was tested on Linux with Bash, GNU diff, Python 3.12.14, python-flint 0.9.0, G++ 14.2.0 with C++17, and assertions enabled.

```bash
python3 problems/records/verify.py
bash problems/records/review.sh
python3 problems/records/verify.py --bundle research-2026-12-27.zip
```

- [verify.py](verify.py) checks the sizes and SHA-256 hashes of the 115 files against the manifest. The optional ZIP includes those bytes and this guide, related work, manifest and two utilities. It requires a new output path. The five supporting files are outside the manifest. Extra files in the checkout are ignored.
- [review.sh](review.sh) compares actual output with saved logs. It runs the tree lemmas and the entire 23-leaf case, verifies all three grid certificates, reruns the four-row sweep and bounds, and checks 18 modified leapfrog examples. Success prints four pass messages. This is a subset of the full computations.
- For full checks use the linked proof pages from a full checkout. The tree census is regenerated from [these commands](../08-six-state-phylogenies/ARGUMENT.md#reproduce). The separate schedule search requires GMP. The fullerene drivers use pinned generator sources and regenerate large streams. Raw streams and the parent projects are outside the ZIP.
- If the working folders change, keep this record intact. Run `python3 problems/records/verify.py --problems /path/to/pinned-checkout/problems` with the [pinned revision](https://github.com/JaredVogler2/Agentic_maths/tree/c45c2b2f0209893a0c4fda82f883babe9fac70e4). To run the replay there, copy this records directory alongside those four folders.

**Replay log · 2026-12-27.** Two independent archive builds were byte-identical. The four checks passed from a newly extracted copy. The verifier rejected both a same-length edit and a missing file in that copy. These tests check packaging and reproducibility. Review of mathematical completeness remains separate.

## Public history and attribution

The research brief was to advance the four problems in order, challenge the proofs and preserve reproducible work for publication or future development. The requester chose public release after a warning about possible patent implications. AI agents drafted arguments, wrote programs, ran computations and cross-checked results. Human technical contributions, authorship, inventorship, affiliations, rights clearance and external reviewers have yet to be documented. Record these with the people involved before submission. No particular model variant is asserted.

| UTC on 2026-12-27 | Public commit | Scope |
|---|---|---|
| 18:33:57 | [8057705d](https://github.com/JaredVogler2/Agentic_maths/commit/8057705dfdd44ae3d65aaa7d2cc482516821b944) | 08 · Threshold audit |
| 18:46:26 | [3b0be15f](https://github.com/JaredVogler2/Agentic_maths/commit/3b0be15f61a87b76e11a929d13cc5fca2f71f081) | 11 · Separation and larger grids |
| 18:47:56 | [347d8cc8](https://github.com/JaredVogler2/Agentic_maths/commit/347d8cc85bde4df037f0c3b5b66bafc0c3ccfda3) | 09 · Enumeration and tail proof |
| 18:51:00 | [b2b91f97](https://github.com/JaredVogler2/Agentic_maths/commit/b2b91f972e7afccf23bdf0a7a23fa3ad9c6979d6) | 12 · Census and construction |
| 18:51:48 | [c45c2b2f](https://github.com/JaredVogler2/Agentic_maths/commit/c45c2b2f0209893a0c4fda82f883babe9fac70e4) | 09 · Cutoff extension and snapshot boundary |

These are Git commit times. [Earlier public work](https://github.com/JaredVogler2/Agentic_maths/tree/175db55a3773f851d6aed6456ffde5c480c78370/problems) predates this audit. First disclosure dates and legal priority are unverified. Public disclosure may affect patent rights. No novelty ruling, patent filing or journal submission is represented by this record. Before future releases, log earlier disclosures, consult qualified counsel where appropriate and keep confidential material outside the public repository.

## Record the next advance

Use the [problem template](../TEMPLATE.md) for a dated change. Preserve the exact previous revision, source versions, proof assumptions, implementation, run outputs, failures and unresolved objections. For a new review snapshot give the manifest its own revision and retain this one. An external replication should identify the reviewer, date, environment, method, shared dependencies and discrepancies with consent to publish those details.
