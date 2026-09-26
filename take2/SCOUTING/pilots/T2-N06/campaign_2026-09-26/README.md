# T2-N06 background annealing lottery (2026-09-26)

Started by the take2 orchestrator at 18:02 UTC. The job searches for a word of length 82 over {1..10} that contains
every permutation of [10] as a subsequence; such a word would show A062714 a(10) <= 82. It runs 4 runs × 2700 s on
one core, alternating random starts with starts from Radomirović's length-83 word. The annealer is `../ssq_sa3`
(source `../ssq_sa3.c`); the script is `run.sh`.

The live log `campaign.log` is not tracked while the job runs, because it changes every few minutes. When the job
ends, the orchestrator commits it as `campaign_final.log`. Any word it reports as `UNIVERSAL L=82` must be re-checked
with `../ssq_check` and `../ssq_brute` before any claim.
