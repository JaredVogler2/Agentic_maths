# PS-L015 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L015 (scout S1-05, tier A, file scout_scheduling.jsonl).
Question (verbatim): "Prove optimality for the remaining open SALBP-1 instances (mainly Otto-1000, also the Kramer et
al. 2017 n = 250/500/750 extensions) and SALBP-2 instances of the Otto sets (reported ~34% of very large SALBP-2
instances unsolved by the 2024 BBR)."
Scout promise 2; confidence open: high; flagged by the scout as an active race ("PrecPack, Sept 2026").
Minimal publishable improvement (scout): "Closure of a batch of open SALBP-2 Otto instances (or SALBP-1 Otto-1000)
with a new lower-bounding idea; pure closure without a method is unlikely to be publishable given PrecPack."

## Comparative advantage (§5)
Weak. The instances are open because 1000-task BBR searches exhaust memory and time, and the bottleneck is the lower
bound (S1 §5). An agent has no structural advantage here: the competition consists of specialised OR groups with
mature C++ BBR/BCP codes (PrecPack, R-BBR23, BCP22, Li et al.), and PrecPack (Sept 2026, MIT) already integrates
fixed-point-safe column-generation bounds, conflict-aware BINLB and one-machine bounds. What an agent could add is
(a) certified lower bounds (exact-arithmetic LP duals, proof logs) and (b) brute compute on many instances over days,
but 4 CPUs is far below what closing ~175 Otto-1000 instances needs (BBR14 already used 3600 s each and stalled on
memory), and certification of bounds is already part of PrecPack's design. The one niche (the Kramer n=250/500/750
SALBP-1 sets, attacked exactly only by CPLEX 300 s and PrecPack 75 s) is the natural next target of the PrecPack group
itself, who own the per-instance results.
