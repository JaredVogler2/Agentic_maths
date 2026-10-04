# Independent review guide — PS-L049 / P05

## Exact proposed result

For every integer n >= 17 there is an IRDCS of [1,n] with every modulus at least 3.

This is a proposed computer-assisted theorem pending independent human expert review and bibliographic confirmation.

## Fastest route

1. Read `review/P05_EXPERT_REVIEW_PACKET.md` sections 1-3 for the exact definition and proof skeleton.
2. Read `proof/P05_PROOF.md` sections 2-8 for the full argument.
3. Inspect `verification/P05_FINITE_LEMMA_SPEC.md` and the small worked certificate for n=17.
4. If desired, run the publication verifier and the Lean build.

## Core structure

The proof uses:
- a finite certificate hypothesis for direct P covers and the N3/M3 base ranges;
- lane lifting;
- a doubling closure for N3 covers;
- a three-lane mod-3 closure for M3 covers;
- strong induction;
- a Lean 4 formalization that kernel-checks the 351 headline certificates.

## Please try to falsify these points

1. Does the formal definition in `lean/P05/P05/Core.lean` exactly match the intended IRDCS definition and the source question?
2. Is the lane-lifting lemma correct on finite intervals, including residue and hit-count boundaries?
3. Does the 3-adic argument genuinely prevent all modulus collisions between the three groups?
4. Are the induction thresholds/base ranges sufficient with no hidden circularity?
5. Does the finite certificate specification check exactly the property used in the theorem?
6. Is there prior literature, folklore or an equivalent construction that invalidates the apparent-novelty assessment?

## Frozen evidence

- Source repository: `JaredVogler2/Agentic_maths`
- Validated theorem-artifact commit: `a2b0b34e0e4da4fc1e6237d85ee386ab6fec6cd5`
- Frozen review-package source snapshot: `9da8802e16cba46a141d63254a62b74eb0071f5b`
- Review package: `v0.1-review`
- Recorded publication gate: GitHub Actions run 36286192721
- Recorded Lean run: GitHub Actions run 36286198824
- Headline certificate count: 351
- Aggregate finite-hypothesis SHA-256 recorded in the source packet.

## Known limitations

The automated literature work did not fully cover specialist bibliographic databases such as MathSciNet. The result may also be known as folklore. The external review is specifically intended to test both mathematical correctness and this novelty risk.

## Feedback

Please identify the exact theorem step, definition, certificate/checker behavior or prior-art source that concerns you. Feedback will be tested against this frozen version; any material change produces a new review version rather than silently rewriting v0.1.
