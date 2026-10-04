# PS-L045 status

Track(s): P · Ladder level: 2 · Label: `PRIOR_ART_COLLISION` · Status: parked · Role: none · Lead class
(brief §5.1): certified numeric record (exact certificate)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Lead: "Improve the rigorous upper bound mu(Z^3) <= 4.73871
(Pönitz–Tittmann 2000) for the SAW connective constant on the simple cubic lattice". Source S1 (Pönitz–Tittmann,
EJC 7 (2000) #R21), Table 2: "Upper bounds for the connective constants mu(d,k) for walks with finite memory. The
values shown are true upper bounds." — d = 3, k = 14: 4.7387. Kim–Pinna (arXiv:2509.04568, 2025): "4.57213 <= mu <=
4.73871 for the cubic lattice". Target: a rigorous lambda < 4.7387 with mu(Z^3) <= lambda and an exact certificate.

**PRIOR ART (red team 2026-10-03c): D. MacDonald, S. Joseph, D. L. Hunter, L. L. Moseley, N. Jan, A. J. Guttmann,
"Self-avoiding walks on the simple cubic lattice", J. Phys. A 33 (2000) 5973-5983, doi:10.1088/0305-4470/33/34/303,
abstract (via Crossref/OpenAlex): "A new, improved rigorous upper bound for the connective constant µ<4.7114 is
obtained." 4.7114 < 4.7319 (F03), so pre-registered K1 is met -> PRIOR_ART_COLLISION, PARK. F03 remains a correct,
independently re-derived certificate for mu(3,16), but it is not an improvement of the published state of the art
(novelty class: rediscovery-level / stronger verification only). Full text of MacDonald et al. (method, rigour) not
read (paywalled). Former high-value signal withdrawn.**

**Why an agent can win here (§5):** engineering + compute + exact certificates; see `lead.md`.

**Strongest prior art (with inspection level):** MacDonald et al. 2000, J. Phys. A 33, 5973 (abstract only; mu < 4.7114, rigorous per abstract); Pönitz–Tittmann 2000 (full text); Couronné 2022, arXiv:2211.16146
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

**High-value signal (brief §9.6):** WITHDRAWN 2026-10-04 by red team (K1, MacDonald et al. 2000, 4.7114). Former signal: 2026-10-03, F03 (certified mu(Z^3) <= 79388253/2^24 =
4.7319086194, below the published 4.7387), next milestone: red team + algorithm-level independent re-derivation
(level 4-5), then k = 18.

**Evidence so far:** `work/A1_pt_automaton/` (build.cpp, repair.cpp, lowcert.cpp, RESULTS_SUMMARY.txt, out/ small
files); `verification/check_cert.py` + `check_cert_d3k14.out`, `check_cert_d3k16.out`, `check_cert_d2k22.out`;
`verification/check_lower.py` + `check_lower_d3k14.out`, `check_lower_d3k16.out`, `check_lower_d2k22.out`;
`verification/independent_window.py/.out`; `verification/indep_ageset.cpp/.out`; `verification/manifest_bin.sha256`
(large binaries kept outside the repo, deterministic rebuild). All agent-written: correlated verification.

**Next gate:** owner decision (parked). Reframe only if MacDonald et al. 2000 is read and a Z^3 route below 4.7114 is plausible (e.g. memory-k combined with Alm-type or Couronné-type refinements). Superseded: red team of F03 (argument + certificate), an algorithm-level independent check (e.g. transfer-matrix
on a different state space, or Alm's method at comparable size), Madras–Slade and Guttmann (2009) tables read.

**Human-only items:** none now. FYI for the owner: F04 is a 9th-digit correction to a 2000 abstract.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | novelty/competition gate written before compute (`deep_dive.md` §2, F01) |
| 2026-10-03 | 1 → 2 | PT Table 2 reproduced exactly, 16/16 entries, with certificates for (3,14) (F02) |
| 2026-10-03 | 2 → 3 | certified mu(Z^3) <= 4.7319086194 < 4.7387 (F03) |
| 2026-10-04 | 3 → 2 | red team 2026-10-03c: openness (level 1) refuted by MacDonald et al. 2000 (rigorous mu(Z^3) < 4.7114); the level-3 signal is not new; baseline reproduction (level 2) stands (`red_team/REDTEAM_2026-10-03c_cubic-k16.md`) |
