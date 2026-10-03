# PS-L062 owner brief (one page, 2026-10-03)

**In one sentence.** We have an exact, machine-checked example with 7 blood samples in which the "pair them up"
testing rule conjectured to be optimal by Malinovsky (2020, Conjecture 2) is beaten by a smarter pooling strategy.
That would make it a counterexample to a published conjecture, but only under the literal reading of the conjecture,
and no human expert has checked it yet.

**The problem.** You have N samples. Each is positive with its own known probability, and you can test pools. The
conjecture says the following: when every probability lies between about 29% and 38%, the best strategy is to line
the samples up once, in some well-chosen fixed order, and test them two at a time with a simple follow-up rule
(GPTA). A 2025 paper by Malinovsky and Skorniakov (IEEE Trans. Inf. Theory 2026) proved a weaker version and wrote
that this one "remains open".

**What we found.**
* **The counterexample.** Take 7 samples: four with probability 3/10 and three with probability 3/8. The best
  possible strategy needs 33126821/5120000 ≈ 6.47008 tests on average. GPTA, in the best of all 5040 orders, needs
  33135893/5120000 ≈ 6.47185. The difference is small but exact: 567/320000. The winning strategy is a full decision
  tree, published as a data file, and a short program checks it on all 128 possible outcomes in about 3 seconds.
* **Why GPTA loses.** The better strategy chooses who to pair next depending on what happened so far. A fixed order
  cannot do that.
* **A whole family, not one point.** For every pair of probabilities a < b in the range (four samples at a, three at
  b), GPTA loses by at least a²·b·(1−a)·(b−a). This part is computer-assisted, proved by two independent exact
  programs (both AI-written).
* **Small cases.** With 6 or fewer samples, no failure appeared in about 175 million exact test cases. That is
  evidence, not a proof.

**How sure are we?** The computations are exact, with no rounding. Four separately written programs in three
languages agree, one of them written "blind" from the problem statement only. All of them, however, were written by
AI agents of the same family, so this is less independent than it sounds. **The biggest risk is interpretation, not
arithmetic.** If the author meant "the pairing may adapt as you go", the conjecture survives, and our data actually
support that version. If he meant a comparison with a narrower class of strategies, there is also no
counterexample. The written definitions say "fixed initial order", which is why we call the literal reading the
natural one. Separately, the 2018 first version of the paper claimed the conjecture was "empirically verified for
N ≤ 10"; that sentence was later removed. The note discloses this.

**What has been written.**
* `manuscript/note.md` is a draft short correction note. It is worded as a "proposed new result pending independent
  expert review and bibliographic confirmation", and each claim is labelled proved, computationally certified,
  computer-assisted or observed.
* `HARVEST.md` lists the contributions.

**What only you can do (about 10-30 minutes, before anything else).**
1. Open the published IEEE TIT 2026 paper (pp. 1142-1148) and the ASMBI 2020 paper; agents were blocked by the
   publishers. Check that Conjecture 2 and the GPTA definition read as quoted in the note (Section 1), and that the
   2026 text still calls Conjecture 2 open.
2. Do a quick MathSciNet / zbMATH / Google Scholar "cited by" check for any later resolution.
3. Decide whether to ask a group-testing expert which reading was intended. Contacting the authors is not
   authorised yet and is your call.
4. Decide authorship, the AI-use disclosure wording (draft in the note, Section 10) and the venue. Candidates include
   Statistics & Probability Letters, Sequential Analysis, MCAP, or a comment to the original journals.

**If the expert says "adaptive was meant":** the note becomes a clarifying example plus a reformulated conjecture
(the optimum is always an adaptive pairwise procedure). That is still useful, but a smaller result.
