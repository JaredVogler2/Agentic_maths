# PS-L025 author-readiness brief (plain language, one page)

For Jared Vogler, 2026-10-03. Everything here was produced by AI agents of one model family; no human has checked it.
If you put your name on this work, you take responsibility for it, so read this first and then write-up §2–§8.

**The setting.** A bucket brigade is a way to share work on a line: each worker carries an item forward; when the last
worker finishes, everyone walks back instantly and takes over the item of the worker behind, and the first worker
starts a new item. Workers cannot pass each other; a faster worker who catches up must slow down (blocking). Recording
where the workers stand just after each hand-off gives a map from positions to positions; "asymptotic behaviour" means
what that map does in the long run.

**The question.** In April 2026, Alghouass, Driouch, Lagmah and Meunier (arXiv:2604.17127) classified three workers whose
speeds do not increase along the line (v3 ≤ v2 < v1), and wrote that four or more workers is "a challenging open problem".

**The claim (what you could say in one sentence).** For four workers whose speeds decrease along the line
(v1 > v2 > v3 > v4), every starting position eventually, after finitely many hand-offs, lands exactly on one of five
repeating patterns: the "standard" one, where the three faster workers end up stuck behind the slowest one, or one of
four special patterns (a balanced fixed point, two 4-step cycles, one 2-step cycle), each of which exists for every
such choice of speeds. Nothing else can happen. It also holds when v2 = v3 or v3 = v4 (with three special patterns when
v3 = v4), but it is false when v2 = v3 = v4.

**Why it is true (the idea you should be able to explain).**
1. *Stuck pairs stay stuck.* If a faster worker has caught up with a slower one at a hand-off, they stay together
   (shifted by one position) at the next hand-off. So the number of "zero gaps" can only go up, and since it is at most
   3 it eventually stops changing.
2. *If it reaches 3*, everyone is bunched and the line is in the standard cycle.
3. *If it stops below 3*, the map acts every few hand-offs as the same fixed linear map on a flat piece of the state
   space. We computed those maps (four cases) and showed that each one stretches every direction (all eigenvalues have
   size > 1). A stretching map has only one orbit that stays bounded: its fixed point. The positions are always between
   0 and 1, so the orbit must already be at that fixed point. That is why orbits land *exactly*, not just approach.
4. *Existence:* explicit formulas for the four special patterns, with all gaps provably positive.

**How it was checked.** Exact (not floating-point) symbolic algebra for every identity, three separately written
checkers, 10 deliberately broken inputs that the checkers reject, a one-command gate that passed on GitHub Actions
(run 37140337785, commit fb14b7b), a "blind" agent that re-proved it without seeing the proof, and two hostile AI
referees who found no fatal or major gap (one asked for 10 fixes, all applied; the other raised six minor points,
m1–m6, whose proposed dispositions are in `HANDOFF_CHECKLIST.md`).

**Weak points you must be able to admit.**
* **Only AI has checked it, all of one model family.** The agreement is not independent. A human expert must read it.
* **Narrow scope.** Four workers, one of the 24 speed orderings (plus ties), nothing about five or more workers.
* **No "how often" or "how fast".** It does not prove the special patterns attract almost no starting positions (plausible,
  not proved), and gives no bound on how long landing takes (when v2 or v1 is close to v4, some test runs
  needed more than 20,000 hand-offs).
* **The typical outcome is folklore.** Bartholdi and Eisenstein wrote informally in 1998 that faster workers end up
  blocked by the slowest one. The contribution is the proof, the complete list of exceptions and exact landing.
* **Bibliography incomplete.** MathSciNet, Google Scholar and some paywalled papers (Bratcu–Dolgui, Mînzu–Bratcu,
  Hirotani) were not checked.
* **Competition.** The ADLM group is the natural group to do n = 4 next.

**Questions you should expect, and short honest answers.**
* "Is this new?" — Apparently; we found no prior proof, but a specialist bibliographic check is still needed.
* "Did you check the proof yourself?" — Answer truthfully. Today the answer is no; an expert reading is planned.
* "What did the AI do?" — Everything: problem choice, proofs, code, text (see the AI-use disclosure in MANUSCRIPT.md §9).

**Decisions that are yours:** whether to send it to an expert (draft email in the packet, not sent); authorship and
AI disclosure; venue (`VENUE_FIT.md`); whether to post a preprint (a public disclosure); creating the git tag.
