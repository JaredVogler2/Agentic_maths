# PS-L045 status

Track(s): P · Ladder level: 3 · Label: `CANDIDATE_CONSTRUCTION` · Status: active · Role: secondary · Lead class
(brief §5.1): certified numeric record (exact certificate)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Lead: "Improve the rigorous upper bound mu(Z^3) <= 4.73871
(Pönitz–Tittmann 2000) for the SAW connective constant on the simple cubic lattice". Source S1 (Pönitz–Tittmann,
EJC 7 (2000) #R21), Table 2: "Upper bounds for the connective constants mu(d,k) for walks with finite memory. The
values shown are true upper bounds." — d = 3, k = 14: 4.7387. Kim–Pinna (arXiv:2509.04568, 2025): "4.57213 <= mu <=
4.73871 for the cubic lattice". Target: a rigorous lambda < 4.7387 with mu(Z^3) <= lambda and an exact certificate.

**Why an agent can win here (§5):** engineering + compute + exact certificates; see `lead.md`.

**Strongest prior art (with inspection level):** Pönitz–Tittmann 2000 (full text); Couronné 2022, arXiv:2211.16146
(full text, Z^2 only, 2.662342426); Kim–Pinna 2025 (full text, relevant passages); He 2025 (summary); Alm 1993 (snippet,
4.756); Noonan 1998 (via S1, 4.7476). `literature/sources.md`.

**Attack strategies:** A1 PT memory-k automaton with symmetry quotient + exact CW certificate: done to k = 16 in Z^3
(F03), k = 22 in Z^2; A2 Couronné small-bridge simplification / multiple children in Z^3: not started; A3 memory-lean
(open addressing, on-disk CSR) builder for k = 18: not started; A4 Alm's method in Z^3: not started.
Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** K1 a published/posted rigorous Z^3 bound <= 4.7319 is found -> KILL as
PRIOR_ART_COLLISION (rediscovery). K2 red team finds a flaw in the superset argument (F03 §Argument) or the certificate
-> FALSIFIED. K3 after 2 more runs neither k = 18 nor a simplification beats 4.73191 and the owner sees no venue for a
k = 16 note -> PARK.

**High-ceiling budget and milestones:** n/a (significance 2).

**High-value signal (brief §9.6):** High-value signal: 2026-10-03, F03 (certified mu(Z^3) <= 79388253/2^24 =
4.7319086194, below the published 4.7387), next milestone: red team + algorithm-level independent re-derivation
(level 4-5), then k = 18.

**Evidence so far:** `work/A1_pt_automaton/` (build.cpp, repair.cpp, lowcert.cpp, RESULTS_SUMMARY.txt, out/ small
files); `verification/check_cert.py` + `check_cert_d3k14.out`, `check_cert_d3k16.out`, `check_cert_d2k22.out`;
`verification/check_lower.py` + `check_lower_d3k14.out`, `check_lower_d3k16.out`, `check_lower_d2k22.out`;
`verification/independent_window.py/.out`; `verification/indep_ageset.cpp/.out`; `verification/manifest_bin.sha256`
(large binaries kept outside the repo, deterministic rebuild). All agent-written: correlated verification.

**Next gate:** red team of F03 (argument + certificate), an algorithm-level independent check (e.g. transfer-matrix
on a different state space, or Alm's method at comparable size), Madras–Slade and Guttmann (2009) tables read.

**Human-only items:** none now. FYI for the owner: F04 is a 9th-digit correction to a 2000 abstract.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | novelty/competition gate written before compute (`deep_dive.md` §2, F01) |
| 2026-10-03 | 1 → 2 | PT Table 2 reproduced exactly, 16/16 entries, with certificates for (3,14) (F02) |
| 2026-10-03 | 2 → 3 | certified mu(Z^3) <= 4.7319086194 < 4.7387 (F03) |
