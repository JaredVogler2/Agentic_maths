# PS-L048 status

Track(s): P · Ladder level: 3 · Label: `PROOF_DRAFT` · Status: active · Role: secondary (recommended; GO) · Lead class
(brief §5.1): rank 1, certified bound with an exactly checkable certificate
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (AI-core)

**Frozen statement (quote the source's wording):** Bui, arXiv:2511.00461v2: "Using a small system of
convolution-type recurrences, we obtain λ ≤ 4.5238." Target: rigorous λ ≤ B < 4.5238 with an exact certificate.

**Why an agent can win here (§5):** exact enumeration at scale + exact certificates; see `lead.md`.

**Strongest prior art (with inspection level):** Bui 2511.00461v2 (full text + TeX, 4.5238); Bui 2412.20143 (full
text, 2+2√2); Barequet–Shalah 1906.11447 (full text Sec. 4.1/App. A, 4.5252); Barequet–Rote–Shalah polyiamonds
(full text Sec. 1-2; counts inside a dominating recurrence). `literature/sources.md`.

**Attack strategies:** A1 exact initial terms in Bui's 17-type system: done to N = 18, certified λ ≤ 4.4980 (F04);
A2 transfer-matrix counting of marked-pattern occurrences to N ~ 25-30: not started; A3 exact initial terms on a
larger neighbourhood system (new hand-derived types, e.g. Bui-style 3-cell rows / farther forbidden cells): not
started. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):**
K1 a posted/published rigorous bound ≤ 4.4980, or the exact-initial-terms device applied to polyomino convolution
systems, is found (e.g. Bui v3) -> PRIOR_ART_COLLISION, PARK/KILL.
K2 red team finds a flaw in the F04 argument (steps 1-4) or a wrong exact count -> FALSIFIED.
K3 Bui's Lemma 'full' is found false (any n) -> FALSIFIED (dependency).
K4 after 3 more runs the method cannot certify ≤ 4.48 -> PARK (thin note only; owner decision).

**High-ceiling budget and milestones:** n/a.

**High-value signal (brief §9.6):** 2026-10-04, F04 (certified λ ≤ 4.4980 below published 4.5238, conditional on
Bui's Lemma 'full'). Next milestone: red team of F04 (argument + counts) and an algorithm-level independent count
for n = 13..18, then push N.

**Evidence so far:** `work/A0_reproduce/`, `work/A1_initial_terms/` (systems.py, threshold.py, explore_N.py,
make_cert.py, cert_*.json), `work/A2_enum/` (redel_hist.c, patterns.py, check_lemmas.py, hist14/18.txt);
`verification/check_cert.py` (+ outputs), `negative_controls.py` (+ outputs), `indep_counts.py` (+ outputs),
`A001168_bfile.txt`, `manifest.sha256`. All agent-written in one session: correlated verification.

**Next gate:** red team F04; independent count n = 13..18 (different algorithm, e.g. column transfer matrix or
C set-growth); then N = 20-24 counts -> certificate ≤ 4.49 (falsifiable: float threshold at N = 20 must be < 4.4925).

**Human-only items:** whether/when to contact Bui (§3.4: no contact without owner approval).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness confirmed (F01) |
| 2026-10-04 | 1 → 2 | Bui's bounds and A001168 reproduced (F02, F03) |
| 2026-10-04 | 2 → 3 | certified new signal λ ≤ 4.4980 (F04) |
