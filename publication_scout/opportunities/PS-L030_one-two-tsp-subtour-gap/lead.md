# PS-L030 lead record

Source: `publication_scout/RAW_LEADS.md` row PS-L030 (scout `scout_reliability_combopt.jsonl` S3-03, tier A, promise
3/5). Title: "1,2-TSP subtour-LP 10/9 conjecture: re-verify n <= 12 with complete extreme-point lists and extend to
n = 13..16".

Verification of the lead's facts (2026-10-03):
* Conjecture and the n <= 12 computation: confirmed in Qian-Schalekamp-Williamson-van Zuylen (arXiv:1107.1630v3, §5,
  §6; full text). Detail the lead omits: for n <= 10 they enumerated all biconnected cost-1 graphs (independent of
  vertex lists); only n = 11, 12 used Boyd's vertex lists.
* "Then-available lists incomplete at n = 11, 12": confirmed (Cook-Hougardy-Petrich, arXiv:2603.12995v5: 1 vertex
  missing at n = 11, 22 at n = 12). The lead's "up to n = 14" is outdated: v5 and bonndata v3.0 have all vertices up to
  n = 16 (6,165,914,700 classes at n = 16).
* "Mnich-Mömke structured bounds": confirmed (arXiv:1312.2502 abstract).
* Compute estimate in the lead (n = 13 "days on 4 CPUs"): too pessimistic for n = 12 (2.4 CPU-min with the branch
  and bound in `work/gap12.c`), probably about right in order of magnitude only for n = 14.
* New fact not in the lead: Williamson's 9k-node family (quoted in S1) gives gap exactly 10/9 at every n divisible by
  9, and the per-n maxima found are (n+1)/n for n = 9..12. Small-n checks for n = 13..17 therefore test a regime where
  the conjectured bound is not tight; n = 18 (the next tight case) is beyond all existing vertex lists.
