# Author brief: PS-L055 (for Jared, one page, 2026-10-03)

**What it is.** Take the numbers 1 to n. Cover each of them exactly once using "every m-th number" patterns
(x ≡ a mod m), where every pattern uses a different step m and hits at least two numbers. Myerson, Poon and Simpson
(2007/2009) asked whether the *smallest* step in such a cover can be made as large as you like. The best example they
knew had smallest step 10. Emanuel's 2011 thesis reached 40 and 50 by hand, and said no general method was known.

**What we have.** An explicit recipe that works for infinitely many lengths. For every t ≥ 5 not divisible by 2 or 3,
it covers 1..45t using steps that are exactly the consecutive integers from (23t + 1)/2 to 31t + (t − 1)/2. So the
smallest step grows without limit: **the answer to their question is "yes"**. This is a *proposed new result pending
independent expert review and bibliographic confirmation*.

**How solid is it.**
* The proof is short and elementary (five lemmas plus a one-page table of about fifty inequalities, checkable by hand). It does not
  need a computer.
* Computer checks agree for every allowed t up to 4000 (and up to 10000 outside CI) and for several t above 100000.
  GitHub CI is green: run 37133112965 on commit 7b9dd28 (reachable only via the PR ref until you push the tag), and
  run 37134217129 on main commit 1c217edc, which has an identical tree.
* An independent rebuild by a fresh agent found no error. A hostile agent referee pass on the manuscript found no
  fatal or major error (verdict SURVIVES; 6 minor items, all applied), and a fidelity audit confirmed the statement
  matches the question; its citation fixes are applied.
* **Caveat:** almost every check so far was done by AI agents of the same model family (one audit and the F02
  extension by an OpenAI Codex agent). Their agreement is correlated, and
  **no human mathematician has read it**.

**What it is not.** It does not prove Emanuel's Conjecture 5.1 (length exactly 4M − 3). It does not show that every
number M can be a smallest step, and it covers only lengths that are multiples of 45. It does not address the other
half of their Problem (1) (odd steps), which Emanuel solved.

**Novelty.** Searches found no earlier answer. We could not read the published journal version of the paper, Google
Scholar or MathSciNet, so the status stays "proposed new result pending independent expert review and bibliographic
confirmation". Other people
(some AI-assisted) have been active on sister questions in the last three months, so the priority risk is moderate.

**Decisions only you can make.**
1. Create the snapshot tag (one command, packet §7), or let a session do it.
2. Open the published paper (doi:10.1016/j.disc.2009.02.002, about 5 minutes) and check §5 Problem (1).
3. Decide whether and when to contact an expert. The natural first reader is Gerry Myerson, who posed the question.
   A draft email is in `EXPERT_REVIEW_PACKET.md` §12. It has **not** been sent, and sending it is a disclosure.
4. Decide authorship and the AI-use disclosure. The agents did the construction, proof, code and text; your role was
   direction and selection. Venues' policies differ, so read them first.
5. Choose a venue (`VENUE_FIT.md`), and decide whether a preprint should come first (also a public disclosure).

**Time for a referee.** About 20–30 minutes for the core proof (manuscript §2–§6); the t = 5 example can be checked
in minutes.
