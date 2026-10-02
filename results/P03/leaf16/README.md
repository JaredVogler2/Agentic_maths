# P03 n = 19, leaf 16: artifacts (2026-10-02)

Write-up: `research/P03_LEAF16_ALPHA3_2026-10-02.md`. Code: `src/p03/leaf16/`.

| file | content |
|---|---|
| `bases_alpha2.g6` | The 1,522 bases F with α(F) = 2 (canonical graph6, `labelg`): geng `-t -D7 15 45:50` on F̄, filtered by `bases_alpha2_filter.py`. |
| `bases_alpha3.g6` | The 42 bases F with α(F) = 3 (canonical graph6), obtained from all 500,000 cores R by `attach_R.py` (3,834 labelled outputs, 42 classes). |
| `cores_R_canonical_complements.g6.gz` | The 500,000 cores R (Lemma C), as sorted canonical graph6 strings of R̄; SMS enumeration. |
| `attach_R_all_cores.log.gz` | `attach_R.py` on all 500,000 cores: `index e(R̄) #F` per line. The total is 3,834 F, all from the 724 cores with α(R) = 2. |
| `attach_T_alpha2_sms_order.log` | `attach_T.py` on the α = 2 bases: 1,487 bases in the SMS order (`index e(F) status #partitions #J`), followed by the 35 geng bases not among them. #J = 0 everywhere. |
| `attach_T_alpha3.log` | `attach_T.py` on the 42 α = 3 bases: #J = 0 everywhere. |
| `attach_T_alpha2_by_graph6.log`, `attach_T_alpha3_by_graph6.log` | Re-run of `attach_T.py` directly on the stored canonical bases. Format: `index e(F) status #partitions #J graph6`. All 1,522 + 42 keys match the base files, and #J = 0 everywhere. |
| `geng_crosscheck_R.log` | Independent re-enumeration of the cores: `nauty-geng -k -D7 12 27:42 r/4` piped into `rbar_filter`. 5,423,736,135 graphs, 500,000 kept (= the SMS set). |

Outcome: no 18-vertex graph J satisfies the leaf-16 conditions, so leaf 16 contains no counterexample (conditional on
the reduction chain; see the write-up).
