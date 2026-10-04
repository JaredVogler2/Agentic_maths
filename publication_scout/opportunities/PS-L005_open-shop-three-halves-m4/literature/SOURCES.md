# PS-L005 sources

Accessed 2026-10-04 unless stated. Inspection level in brackets. PDFs were downloaded to the session scratchpad
(not committed, third-party copyright); sha256 recorded so a reviewer can confirm the same file.

| # | source | inspection | what it says (quotes are verbatim from the extracted text) |
|---|---|---|---|
| S1 | G. J. Woeginger, "The Open Shop Scheduling Problem", STACS 2018, LIPIcs 96, 4:1–4:12, doi 10.4230/LIPIcs.STACS.2018.4. PDF https://drops.dagstuhl.de/storage/00lipics/lipics-vol096-stacs2018/LIPIcs.STACS.2018.4/LIPIcs.STACS.2018.4.pdf, sha256 e5bfe40de60c8762bf41054dbada178c5a85094a312e6e50d8c4538636a0bd07 | full text (pdftotext; read pp. 4:8–4:9 closely) | "Sevastianov & Tchernykh [19] have proved Cmax* ≤ 4β*/3 for problem O3‖Cmax. Their proof is based on heavy case analysis and on case enumeration with the help of a computer program. As the computer program described in [19] takes more than 200 hours of computation time, this approach does not seem to be applicable to m ≥ 4 machines." / "Open problem 10. Prove that any instance of Om‖Cmax satisfies Cmax* ≤ 3β*/2." / lower-bound family: m machines, m+1 jobs, p_jj = m−1, job J_{m+1} all ones; "Then β* = m and Cmax* = ⌈m/2⌉ + m − 1. As m becomes large, the ratio between Cmax* and β* tends to 3/2." β* is defined in (1) as max(Lmax, pmax) (machine load, job length). |
| S2 | G. J. Woeginger, "Chapter 11: Open shops", Elements of Scheduling (Lenstra, Shmoys et al., eds.), https://elementsofscheduling.nl/PDF/Ch11.pdf, sha256 f8753c08c239a56b5990af751a130779634380de19953ef01c4cf7843717509e (same hash as the scout's 2026-09-27 copy) | full text (pdftotext, §on β and Open problem 11.5) | "Open problem 11.5. Prove that any instance of Om‖Cmax satisfies Cmax ≤ 3β/2." Same family and same "200 hours … does not seem to be applicable to m ≥ 4 machines" remark. Undated chapter (book in preparation; arXiv 2001.06005 is the book's front matter — metadata only. Red-team correction 2026-10-04: the arXiv PDF (dated 15 Jan 2020) contains the full chapter as Ch. 12, where the same text is "Open problem 12.5" (p. 254), with the same W(m) family and the same 200-hour remark). |
| S3 | I. Chernykh, O. Krivonogova, "On the optima localization for the three-machine routing open shop", MOTOR 2020, LNCS, doi 10.1007/978-3-030-49988-4_19 | abstract (NSU pure page) + search snippet | Abstract: tight optima localization interval for O3 established by Sevastyanov and Chernykh in 1998, "optimal makespan does not exceed 4/3 times the standard lower bound", ~200 h computer enumeration. Snippet (not re-read in the full text): the approach could not be used for "the four machine open shop for which the optima localization interval is still unknown". |
| S4 | Sevastianov S. V., Tchernykh I. D., "Computer-aided way to prove theorems in scheduling", ESA 1998, LNCS 1461, 502–513 | metadata / snippets only | m = 3 bound 4/3 (tight); 5/3-approximation as a by-product. Conjecture attributed to them in a search snippet (source page not opened; it appears to be the J. Sched. paper S5 or a summary page): for odd m, Cmax ∈ [LB, (3/2 − 1/(2m)) LB], tight. UNVERIFIED (snippet only). |
| S5 | "Open-shop dense schedules: properties and worst-case performance ratio", J. Scheduling (2009/2012), doi 10.1007/s10951-009-0128-6 | metadata only (Springer redirect to login; ResearchGate 403) | about dense schedules (ratio of any dense schedule), not optimal schedules; possibly the origin of the S4 conjecture snippet. Owner task. |
| S6 | M. M. Ahmadian, M. Khatami, A. Salehipour, T. C. E. Cheng, "Four decades of research on the open-shop scheduling problem to minimize the makespan", EJOR 295 (2021) 399–426 | metadata only (UTS repository PDF link 404) | 2021 survey; would state the status in 2021. Owner task. |
| S7 | A. Gordeev, A. Kononov, P. Kononova, "Optima localization in scheduling multi-processor jobs", CEUR-WS Vol-1623 (DOOR 2016) papersc6, sha256 02886c7a…22d5 | full text skimmed (pdftotext + grep) | applies the Sevastyanov–Chernykh computer-aided method to multiprocessor tasks with dedicated processors (3–5 processors); not about Om‖Cmax. |
| S8 | K. Jurcik, "Open Shop Scheduling to Minimize Makespan", Lakehead Univ. project (pdf on ms.mcmaster.ca) | full text grep | does not mention Sevastyanov–Tchernykh or the 3/2 question; irrelevant. |
| S9 | Sevastyanov 2019, "Some positive news on the proportionate open shop problem", SEMR 16 | read in full by PS-L004 (scout 2026-09-27), not re-read today | proportionate open shop; normality thresholds; not the β-ratio question. |

## Searches run (2026-10-04, WebSearch, snippet level unless opened)
1. open shop "3/2" optimal makespan lower bound four machines Sevastyanov Tchernykh 4/3 conjecture (extended)
2. "open shop" "optima localization" four machines Chernykh Pyatkin
3. "open shop" conjecture "3/2" "odd number of machines" optimal makespan standard lower bound tight interval (extended)
4. open shop O4||Cmax worst-case ratio optimum to lower bound four machines computer-aided 2023 OR 2024 OR 2025
5. "Sevastianov" "Tchernykh" "Computer-aided way to prove theorems in scheduling" cited open shop four machines
6. arXiv open shop makespan "standard lower bound" "3/2" conjecture four machines counterexample search
7. four-machine open shop instance optimal makespan exceeds lower bound ratio "4/3" OR "7/5" OR "3/2" Sevastyanov Chernykh Kononov open problem (extended)
8. "Four decades of research on the open-shop scheduling problem to minimize the makespan" pdf
9. "four machine open shop" "optima localization interval is still unknown"
10. arxiv 2024 2025 2026 open shop scheduling "Om||Cmax" … 3/2 "open problem" (extended)

No 2019–2026 paper was found that settles m = 4, gives an m = 4 instance with ratio above 4/3, or reports a
computational attack on m = 4. OpenAlex and Semantic Scholar APIs were rate-limited (forward-citation check of S1 and
S4 not done: owner task). mathnet.ru returned 504 (Sevastyanov's SEMR/DAIO pages not opened).

## Blocked sources (owner tasks, each <= 10 min)
- O1: forward citations of S1 (Woeginger 2018) and S4 (ESA 1998) on Google Scholar / OpenAlex with a key: any paper
  on Om‖Cmax ≤ 3β/2 for m ≥ 4, or on C*/β for O4.
- O2: obtain S5 (J. Sched. dense schedules) and check the exact wording/attribution of the odd-m conjecture
  (3/2 − 1/(2m)) and whether it says anything about even m / m = 4.
- O3: obtain S6 (EJOR 2021 survey) and read its section on bounds relative to the standard lower bound.
- O4: open mathnet.ru pages semr1065 and da428 (504 today).

## Red-team searches (2026-10-04, different terms; see red_team/RED_TEAM_2026-10-04.md)
No collision found. Semantic Scholar forward citations of S1 (8 papers) and of arXiv 2001.06005 (17 papers): none relevant to the β-ratio question. mathnet semr1065 opened: Sevastyanov 2019, proportionate open shop (not relevant). OpenAlex budget exhausted again; S4 citations still not obtained (O1 stays open).

_Note (orchestrator, 2026-10-04): full-text extracts downloaded during this run were not committed (redistribution licences not verified, brief §12); re-fetch from the links above._
