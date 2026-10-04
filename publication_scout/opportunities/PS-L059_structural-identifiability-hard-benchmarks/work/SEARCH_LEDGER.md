# PS-L059 search ledger (explored regions, dead approaches)

## 2026-10-03 (block 1)
Literature / novelty (before compute > 1 CPU-h; total compute at the time the gate was written: < 5 CPU-min):
- Europe PMC full text of S1 (PMC page itself returned a reCAPTCHA page; Europe PMC REST fullTextXML worked).
- Semantic Scholar citations of DOI 10.1093/bioinformatics/btad065: 59 records screened by title (second API call hit 429).
- arXiv full texts: 2602.10878 (Demin-Pogudin), 2605.18910 (Alsammani). grep for jak|nfkb|arabid|thaliana|bachmann|lipniacki|competition|pharm.
- raw.githubusercontent: SI.jl benchmarking/benchmarks.jl @ v0.5.18. git clone: Benchmarking_files, Local-Global-Models.
- WebSearch: "structural identifiability benchmark JAK-STAT Bachmann NFkB Lipniacki StructuralIdentifiability.jl global 2024 2025";
  "Benchmarking tools for a priori identifiability analysis cited JAK-STAT Arabidopsis identifiable functions";
  "locally but not globally identifiable parameters Rey Barreiro Villaverde IEEE Access 2023 NFKB1 PK2 table".
- NOT done (gaps): IEEE Access 2023 SLING paper full text; S1 supplementary; ODEbase census papers; SIAN-Julia repo examples;
  Villaverde-group 2025 tool-assessment paper (title only); Google Scholar.

Compute approaches:
- A1 StructuralIdentifiability.jl 0.5.34 (Julia 1.11.7, official tarball; pkg.julialang.org works once
  JULIA_SSL_CA_ROOTS_PATH=/root/.ccr/ca-bundle.crt is set): assess_local / assess_identifiability / find_identifiable_functions,
  prob 0.99, 1 thread per model, 20/15 min wall limits. Script `work/A1_SIjl_global/run_si.jl`, batches `batch.sh`, `batch2.sh`.
- A2 own modular Taylor-series / dual-number Jacobian rank test (`work/A2_modp_local/local_id_modp.py`), 2 primes < 2^25,
  2 seeds, N = n + l + 2 coefficients. Negative/positive controls in `work/A2_modp_local/controls/`.
- A3 exact sympy diff of JAK-STAT 2 transcriptions (`work/A3_transcription_audit/diff_models.py`).
- Dead / not attempted: A. thaliana with symbolic Hill exponent cannot be fed to rational tools; only a rational lift
  (w = x6^a, extra free w(0)) was analysed, which gives sufficient conditions only.
