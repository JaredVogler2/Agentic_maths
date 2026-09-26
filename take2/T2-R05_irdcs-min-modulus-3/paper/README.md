# T2-R05 manuscript draft (`paper/`)

take2 ID: T2-R05 (= repository P05; MathOverflow 462981 Q2). Started 2026-09-26 by the take2 publication-workflow
agent (referee report `../REFEREE_2026-09-26.md` §11 items 3-4). **Status: draft in progress**; this file is completed
at the end of the session.

## Scope decision (recorded 2026-09-26)

Decided by the take2 workflow (the orchestrator's instruction). A human author may revise it.

* **Headline theorem = S11.** For n >= 1, an IRDCS of length n with every modulus >= 4 exists iff n >= 17.
  It is conditional on the finite hypothesis (H4) (459 certificate files, manifest `b714ca56...96eb`,
  `../MANIFEST_H4.md`).
* **Corollary.** For n >= 1, an IRDCS of length n with minimum modulus >= 3 exists iff n = 11 or n >= 17. This is the
  complete answer to MathOverflow Q2. The corollary also follows from the smaller hypothesis (H) (351 files), and the
  paper says so.
* **Companion theorem.** Every modulus divisible by 3, for 98 <= n <= 107 and every n >= 109 (269 files, manifest
  `a4a2362c...f9b664`). MPS 2007/2009 (n = 129) and Emanuel 2011 (n = 99) are credited prominently.
* **Open questions section.** It covers odd IRDCS for all large n, every modulus divisible by 4 / 2^k / k for all large
  n, and large minimum modulus for all large n. The n = 108 case of the divisible-by-3 question appears only as a
  question with an "uncertified solver runs" caveat.
* **Left out** (`../AUDIT.md` §5.6(6), §7), each for the stated reason:
  * the characterisation "divisible by 3 iff n >= 98, n != 108", because n = 108 is uncertified (G2);
  * the N3 existence set, because the non-existence side is uncertified (G3);
  * the 9, 6, 3 remark, because the thesis wording has not been confirmed (G4);
  * the O(log^2 n) size bound (minor);
  * the base-first repository construction (the paper presents only the fixed deterministic rule);
  * all agent-audit machinery;
  * the T2-R04 three-hits material, which is a separate human decision: see `PART_II_OUTLINE.md`.
