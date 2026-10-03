# Reproducibility — PS-A01 manuscript

All numbers in the manuscript are produced by deterministic exact computations in
`publication_scout/ACTIVE_PROJECTS/PS-A01_birnbaum_234/` and `publication_scout/DEEP_DIVES/pilots/birnbaum/`.

| manuscript item | command | runtime (1 CPU) |
|---|---|---|
| Table 1, certificates | `python3 verify/find_first.py 3 40` | ~15 s |
| verification (3 languages) | `python3 verify/certify.py certificates/first_counterexamples.json`; `gp -q -f verify/certify.gp < /dev/null`; `node verify/certify.mjs certificates/first_counterexamples.json` | < 3 s each |
| certified signs of e(tk), lemma checks | `python3 verify/lemma_checks.py 60 40` | ~40 s |
| k = 2 check, k = 3 persistence | `python3 notes/k2_and_extension_probe.py` | ~1 min |
| other conjectures (exact) | `cd ../../DEEP_DIVES/pilots/birnbaum; python3 test_conjectures.py 3 8 10; python3 test_conjectures.py 9 20 10; python3 test_conjectures.py 3 12 30 400` | ~1 min, ~1 min, ~9 min |
| strictness of all failures | `python3 verify_fail_strict.py conj_k3-12_f30.jsonl` | ~1 s |

Software: Python 3.11.15 (fractions; python-flint 0.9.0 for polynomial/Arb parts), PARI/GP 2.15.4, Node v22.22.2.
Hardware used: 4 vCPU Intel Xeon @ 2.10 GHz, 15 GB RAM.
