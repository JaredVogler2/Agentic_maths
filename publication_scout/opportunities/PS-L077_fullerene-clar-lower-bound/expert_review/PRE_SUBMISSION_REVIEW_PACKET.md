# PS-L077 pre-submission review packet

Status: proposed short correction note; not peer reviewed; priority not independently confirmed.

## Headline question for the reviewer

Under the exact wording of Carr–Wang–Ye 2014, do the certified fullerene Clar values in this package refute their conjectured (C(G)ge(v-20)/10) lower bound?

## Fastest decisive test

Check the icosahedral isolated-pentagon C80 case:
- repository identity: 80:31924;
- certified Clar number: 4;
- conjectured bound: 6.

If the 2014 conjecture applies to this graph as later sources say, this single example refutes the lower-bound statement under every ordinary rounding interpretation.

## Reviewer tasks

1. Read the original 2014 article body and transcribe the conjecture exactly, including any range/class qualifier.
2. Confirm that the graph/Clar definitions match the note.
3. Independently verify the C80 Clar number from the supplied graph/spiral or another trusted representation.
4. Spot-check or verify the other seven counterexamples.
5. Check whether Alrowaili 2017, Fowler et al. 2026, or another source already explicitly called these values counterexamples to the conjecture.
6. Assess whether a correction/literature note is worthwhile given that the numerical minima themselves were previously published.
7. Decide whether the equality-clause and v=82..112 data strengthen the note or distract from the clean correction.

## Recommended reading

1. `manuscript/CORRECTION_NOTE_DRAFT.md`
2. `literature/CWY_STATEMENT_RECHECK_2026-10-05.md`
3. `literature/FIDELITY_AND_K2_2026-10-03b.md`
4. `findings/F01_cwy-conjecture-counterexamples/FINDING.md`
5. `red_team/RED_TEAM_2026-10-03.md`
6. `verification/verify_violators.out`

## Requested verdict

Separate:
- statement fidelity;
- counterexample correctness;
- priority/literature status;
- publication value.

Use SURVIVES / SURVIVES_WITH_FIXES / PRIOR_ART_COLLISION / INVALID as appropriate.
