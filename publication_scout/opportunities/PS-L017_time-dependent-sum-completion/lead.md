# PS-L017 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L017 (scout S1-07, file scout_scheduling.jsonl), copied
2026-10-04. Selected by randomized draw 2026-10-04T00:21Z, seed 6bd19ff748313cd5 (claude/jolly-faraday-q88f9i).

- **Title:** Open complexity of 1|p_j(t) = 1 + alpha_j t|sum C_j (linearly deteriorating jobs, unit basic times):
  structure of optimal V-shaped schedules.
- **Field:** scheduling and sequencing; time-dependent scheduling. Tier A in the scout file.
- **Question (scout wording):** "Is problem (P) = 1|p_j(t) = 1 + alpha_j t|sum C_j polynomially solvable or NP-hard?
  Open since Mosheiov (1991). Computationally tractable sub-questions: which V-shaped sequences are optimal for families
  such as the 'regular' instances a = (n+1, n, ..., 2); do published greedy/signature algorithms or cyclic-shift local
  search always find optima for small n; can a stronger necessary condition be discovered from exhaustive data?"
- **Strongest known result (scout):** Properties 1-3 (Mosheiov 1991); search space O(2^(n-1)), reduced further by the
  Gawiejnowicz-Kurc 2020 necessary condition; FPTAS for rates bounded below (Ocetkiewicz 2010); polynomial special case
  (Kubale-Ocetkiewicz 2009); branch-and-bound (Ocetkiewicz 2013).
- **Why maybe unresolved (scout):** S1 (2020) says "the time complexity of problem (P) is still unknown"; the 2025 EJOR
  survey cites S1; OpenAlex showed no citing paper resolving it.
- **Minimal publishable improvement (scout):** a certified optimum table for structured families plus either a new
  provable necessary condition / polynomial special case or a counterexample to a published structural or
  heuristic-optimality claim.
- **Reasons to reject quickly (scout):** the main question is a proof question; computation alone may only yield
  observations; values grow fast, so floating point cannot be trusted.
- **Scout confidence open:** high; scout promise 3; competition 2024-2026 low.

Sources listed by the scout are re-recorded with inspection levels in `literature/SOURCES.md`.

## Comparative-advantage paragraph (§5)

The main question (P vs NP-hard) is a proof question, and an agent's compute gives no direct lever on it: a hardness
reduction or a polynomial algorithm needs an idea, not enumeration. The levers that do apply are §5 lever 4 (exact
re-checks of published claims: S1 prints five worked examples, a table of averages, and a theorem with explicit
bounds, all checkable in exact integer arithmetic in seconds) and lever 2/3 (exhaustive exact enumeration of the
2^(n-1) V-shapes beyond S1's n = 16, which took S1 283 s per instance in Octave, to look for a new necessary condition
or a pattern that suggests a polynomial special case). These produce at best a correction note, a certified table, or a
conjectured structural property; the expected ceiling without a proof idea is a short note (significance 2-3). The
pilot below tests whether the data show a structure strong enough to raise that ceiling.
