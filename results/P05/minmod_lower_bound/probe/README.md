# LP-probing non-existence proofs (2026-10-02)

Exact, independently checkable proofs of "no IRDCS of [1, n] has every modulus ≥ M" at the integrality gaps of the
least-length table. They are a second certification, by a different method, of the parity certificates in
`../parity_*.json` (`research/P05_PARITY_CUT_2026-10-02.md`); they do not use the parity lemma. Method, soundness and cross-validation: `research/P05_MINMOD_LOWER_BOUND_2026-09-27.md` §B
("LP-probing proofs").

| file | claim | eliminations | Python checker | C + GMP checker |
|---|---|---|---|---|
| `proofs/probe_N064_M017.json.gz` | no cover, n = 64, M = 17 (also proved by `bb_exact.py`) | 738 of 888 | VALID | VALID |
| `proofs/probe_N122_M032.json.gz` | no cover, n = 122, M = 32 (with the cover of length 123: L(32) = 123) | 2,406 of 3,225 | VALID | VALID |
| `proofs/probe_N153_M040.json.gz` | no cover, n = 153, M = 40 (with the cover of length 154: L(40) = 154) | 4,957 of 5,072 | VALID | VALID |

Reproduce:

    python3 probe_cert.py 122 32 --out /tmp/p.json          # find a proof (about 3 min; needs ortools)
    python3 probe_check.py proofs/probe_N122_M032.json.gz    # exact check, Python
    gcc -std=c99 -O2 -o pcc probe_check_c.c -lgmp && zcat proofs/probe_N122_M032.json.gz > /tmp/p.json && ./pcc /tmp/p.json

`probe_check.py` and `probe_check_c.c` import no repository code; the C checker was written by a separate agent from
the format specification alone.
