# PS-L079 search ledger

## Literature searches (2026-10-03)
| query | engine | result |
|---|---|---|
| exhaustive search all radial configurations 33-bus distribution network reconfiguration 50751 | WebSearch | Thapar thesis, BEEI 6206 (exhaustive 33-bus, 139.6 kW); arXiv 2409.09460 (not read) |
| distribution network reconfiguration global optimality exact AC power flow 33-bus 139.55 kW certified | WebSearch | arXiv:1711.03517 (S1, read in full): Morton & Mareels 2000 enumerated all 50751 trees |
| "Reconfiguration of electric power distribution systems: Comprehensive review and classification" | WebSearch | S4 (snippet) |
| Morton Mareels "efficient brute-force..." 69-bus spanning trees | WebSearch | arXiv:2008.07908 (S3, read), Scientia Iranica snippet |
| 69-bus reconfiguration exhaustive enumeration ... 14 57 61 69 70 | WebSearch | S3: conflicting 69-bus values for near-identical configurations |
| 69-bus tie lines data "11-43" ... | WebSearch | no open source of the tie-line data found (blocker for 69-bus) |
| Jabr Singh Pal 2012 MISOCP 33/69-bus results | WebSearch | bibliographic only (S5); results not accessible |

Not done (next gate): Jabr 2012 and Taylor-Hover 2012 result tables; citing-work list of S1/S2 (Semantic Scholar); "benchmark inconsistency reconfiguration" search; theses.

## Attack strategies
- A1 (`work/A1_enum33/`): full enumeration of the 50,751 spanning trees of case33bw, two float load flows (BFS and NR polar), then rigorous certificate (`verification/certify.py`). DONE, certified.
- A2 (`work/A2_count69/`): 69-bus matrix-tree count with UNVERIFIED tie end points: 407,924 trees (enumerable). Blocked on verified tie-line data.

## Dead approaches
- Brouwer/BFS-map existence box (radius 1e-9) fails for near-collapse trees (Vmin ~ 0.46); irrelevant for optimality because the Part-L lower bound excludes them, but existence enclosures are not available for every tree.
