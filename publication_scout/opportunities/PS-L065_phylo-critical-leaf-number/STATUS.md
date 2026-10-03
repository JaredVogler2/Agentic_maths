# PS-L065 status

Track(s): P · Ladder level: 3 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Status: active · Role: exploratory · Lead class
(brief §5.1): finite combinatorics with computer-checkable base cases
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** Li & Long, arXiv:2606.06905v1 (5 Jun 2026), Sec. 1: "d_r(n) = max_{T:|X|=n}
min{|C| : C is a collection of r-state characters defining T}", "n_r = min{N : d_r(n) = ceil((n-3)/(r-1)) for every
n >= N}"; "An r-state character is a character using at most r states"; Conjecture 7.1: "For every r >= 4, n_r = 3r+1."
Question here: n_6, n_7 (conjecturally 19, 22). Lower bounds n_6 >= 19, n_7 >= 22 are published (S1 Prop. 6.1).

**Why an agent can win here (§5):** cheap sound certificates (quartet closure) + exact SAT converse; base cases are the
stated bottleneck (S2 Sec. 6).

**Strongest prior art (with inspection level):** S1 Li-Long 2026 (full text); S2 Long-Wang 2025 (full text);
S3 Huber-Linz-Moulton-Semple 2024 (full text); Bordewich-Semple 2015 (abstract only). See literature/SOURCES.md.

**Attack strategies:** A1 exhaustive certificate search over shapes, n = 19..23 for r = 6: n = 19, 20 done (F02),
n = 21-23 open; A2 adversarial/sampled search for counterexamples at tight n = 4r-1: nothing found (F04);
A3 inductive step generalizing Long-Wang Thm 7 (5-leaf deletion + special trees): not started; A4 Li-Long Problem 7.2/7.3
(bounded-conflict certificates): not started.

**Kill criteria (pre-registered 2026-10-03):** (i) a paper/preprint settling n_6 appears (PRIOR_ART_COLLISION);
(ii) the inductive step cannot be generalized and no alternative finite reduction exists after 2 runs (then PARK with
the finite data as an observation); (iii) a SAT-certified non-definable tree at n >= 19 for r = 6 would not kill the
project but convert it to a counterexample to Conjecture 7.1 (high-value signal).

**High-value signal (brief §9.6):** none.

**Evidence so far:** work/results/ (per-shape certificates; large files gzipped), work/results/table_all_runs.txt,
verification/independent_and_n23.log (independent checks: 549 certificates confirmed, 549 negative controls rejected,
3 non-definability witnesses re-derived). Tree pickles are not stored (regenerate: `cd work && python3 count_shapes.py 21`,
compare work/pickle_hashes.sha256); gunzip results before running `verification/verify_independent.py cert`.

**Next gate:** exhaustive r = 6, n = 21..23 (~3 CPU-hours, shardable by shape index); done when all shapes certified or
a witness found.

**Human-only items:** expert check of the inductive-step generalization; contact/priority considerations with the
Long group (active competitor) are an owner decision — nothing public has been done.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness audit, S1 Conj. 7.1 open (deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | baselines n_3, n_4, n_5 reproduced (F01) |
| 2026-10-03 | 2 → 3 | new certified data for r = 6, n = 19, 20 (F02) |
