# PS-L033 status

Track(s): P · Ladder level: 1 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Status: parked · Role: none · Lead class
(brief §5.1): published conjecture with small-case exact check (class 4, "unreproduced / fragile published claims")
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not used; no track-I angle)

**Frozen statement (quote the source's wording):** Wang & Cheng (2022), p.2: "A vector v = (v1, v2, ..., vn) with
v1 = 1 is called a basic l-vector if there exists an integer p, 1 <= p <= n, such that, for i <= p, vi is 1 or 0 while
for i > p, vi is -1 or 0, and the number of 1's is no less than that of -1's. [...] A vector is called an l-vector if
it is a positive linear combination of basic l-vectors. For two vectors a and b, we say a is l-larger than b [...] if
b - a is an l-vector." Conjecture, eq. (2), p.3: (lam_1,...,lam_n) >=_l (mu_1,...,mu_n) => T(lam) >=_lr T(mu), with
lam_1 <= ... <= lam_n, mu_1 <= ... <= mu_n, T = max of independent exponentials, X >=_lr Y iff f_X/f_Y increasing.
Proved for n <= 5 (Theorem 2.1).

**Why an agent can win here (§5):** a counterexample would be certified exactly in seconds (integer Wronskian
polynomial on (0,1)); the conjecture is exactly equivalent to an infinitesimal statement with an exact worst-direction
rule, which supports adversarial search far beyond the authors' "simulations" (see `lead.md`).

**Strongest prior art (with inspection level):** the source itself (full text, author-posted PDF, read 2026-10-03):
proof for n <= 5, unpublished simulations "for n <= 10". No citing work (Google Scholar, OpenAlex, Crossref: 0
citations, 2026-10-03).

**Attack strategies:** A1 infinitesimal reformulation + adversarial Nelder–Mead search (n = 2..10; continuation A1-wide with gaps in [1e-7, e^8]): see F02;
A2 finite-step random pair screen (n = 6..8): see F02/SEARCH_LEDGER; A3 (not started) computer-assisted proof for
n = 6 via interval branch-and-bound on D_v Phi <= 0 over the sorted orthant plus asymptotic analysis of the
boundary regions. Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03, before the n >= 6 search results were read):**
1. A published or preprinted resolution (proof for general n or counterexample) is found → PRIOR_ART_COLLISION, KILL.
2. The adversarial search in the region of F02 finds no Omega > 0 for n = 6..10 → no counterexample route at modest
   cost; PARK unless an owner wants the n = 6 computer-assisted proof (A3).
3. A candidate with Omega > 0 that fails exact certification by `verification/verify_lr_pair.py` is treated as a
   float artefact and recorded as such; never reported as a result.
4. If A3 is started: kill it if the interval branch-and-bound cannot close the compact core region (gaps and t in a
   bounded box) for n = 6 within 4 CPU-hours.

**High-value signal (brief §9.6):** none.

**Kill-criteria outcome (2026-10-03):** criterion 1 not triggered (no resolution found, `deep_dive.md` §2);
criterion 2 triggered (no Omega > 0 surviving ball arithmetic for n = 6..10 in the F02 region) → PARK; criterion 3
applied to four float positives, all disposed of by `verification/arb_certify_candidates.py`; criterion 4 not
applicable (A3 not started).

**Deep-dive decision:** PARK (`deep_dive.md` §5): comparative-advantage gate fails (criterion 3 = 2).

**Evidence so far:** `literature/SOURCES.md`; `verification/verify_lr_pair.py` (11/11 published and negative-control
cases as expected, re-run 2026-10-03); `verification/arb_certify_candidates.py` + `arb_certify_run.log` (27 points,
3 pairs x 2 grids, 5/5 controls); `work/SEARCH_LEDGER.md`; findings F01 (`PROOF_DRAFT`), F02 (`OBSERVED_PATTERN`).

**Next gate:** owner decision whether a computer-assisted proof for n = 6 (A3) is worth a work block; otherwise stays
parked. Reopen if a citing paper appears.

**Human-only items:** none required. Optional: an expert's view on whether a certified n = 6 (or n = 6, 7) proof
alone would be publishable (short note) given the authors' own simulation claim up to n = 10.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | definition and conjecture pinned from the full text; 0 citing works in Google Scholar / OpenAlex / Crossref; web searches found no resolution (`deep_dive.md` §2) |
| 2026-10-03 | 1 → 1 (continuation) | novelty gate completed (GS cited-by page empty, 2023–2026 web/arXiv searches), definition re-confirmed from the rendered pages; widened search and arb disposal of float positives (F02); level 2 not claimed: only individual published instances were reproduced, not the n <= 5 theorem; status parked |
