# Checking individual Clar covers without the search code

[Progress log](README.md#progress-log) · [Verifier](scripts/check_cover.cpp) · [Counts and digests](results/covers.txt) · [Independent C₁₁₄ census](CENSUS114.md)

**27 December 2026.** All 16,949,099 buckygen records at every even order 82–126 passed the separate cover check for C ≥ ⌈(v−20)/10⌉. Of these, 11,179,359 are at the six orders added after 114. The independent fullgen replay at order 114 repeats the same set and is excluded from the total.

| Order | Required hexagons | Verified records |
|---:|---:|---:|
| 82–114 | 7–10 | 5,769,740 |
| 116 | 10 | 1,207,119 |
| 118 | 10 | 1,408,553 |
| 120 | 10 | 1,674,171 |
| 122 | 11 | 1,942,929 |
| 124 | 11 | 2,295,721 |
| 126 | 11 | 2,650,866 |

## What the witness proves

The [emitter](scripts/emit.cpp) reuses the earlier exact-cover search. Each record contains one byte per vertex. A common label means a proposed matching edge or a proposed six-vertex face. The [standalone checker](scripts/check_cover.cpp) reads the one-byte planar_code stream, validates simple reciprocal cubic adjacency and checks record and file lengths. Each two-vertex group must be an edge. Each six-vertex group must form one complete six-step face walk, with distinct vertices and the correct closing turn. The checker follows the reverse cyclic rotation and has no dependency on the search's face list. There must be exactly the required number of such groups. One label per vertex enforces disjointness and complete coverage.

Choosing three alternate edges of each selected face gives a perfect matching together with the remaining edge groups. Thus every accepted certificate proves the requested lower bound for its record. Search speed and completeness of the search heuristic do not enter this positive assertion. This leaves the separate assumption that the generators supply exactly the intended class. Every count agreed with the buckygen guide. [Fullgen and buckygen](CENSUS114.md) also produced identical sets at 114. Shared omissions and omitted records at other sizes remain possible.

## Reproduce

Use Bash, Python 3, GNU utilities, GCC and G++ 14 with assertions enabled. From this problem folder in a full checkout, run the following. The source hashes are checked before compilation. The driver reuses its temporary output filenames for each successive order. The archived digests identify the large regenerated files. To run selected orders only, append them as arguments after the source directory.

```bash
set -euo pipefail
src=../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1
d=$(mktemp -d)
bash scripts/verify_census.sh "$src" > "$d/covers.txt"
diff -u results/covers.txt "$d/covers.txt"
```

The run was partitioned into three descending groups from 82 through 122 and two individual runs at 124 and 126. The log is sorted by order. The hashes apply to the generator's original vertex numbering.

To replay the [second stream](results/fullgen_covers.txt), use the same shell and temporary directory as in [the C₁₁₄ comparison](CENSUS114.md#replay). The extra restart positions help with fullgen's numbering. They can change the chosen covers. Both restart settings passed this checker. For the recorded digests use the extra positions.

```bash
g++ -O3 -std=c++17 scripts/emit.cpp -o "$d/emit"
g++ -O3 -std=c++17 scripts/check_cover.cpp -o "$d/check"
"$d/emit" 114 extra < "$d/streams/full114.pc" > "$d/streams/fullproof.bin"
"$d/check" 114 1008444 "$d/streams/full114.pc" "$d/streams/fullproof.bin" > "$d/check.txt"
(cd "$d/streams" && sha256sum full114.pc fullproof.bin) >> "$d/check.txt"
diff -u results/fullgen_covers.txt "$d/check.txt"
python3 scripts/negative.py "$d/check" "$d/streams/full114.pc" "$d/streams/fullproof.bin" | diff -u results/negative.txt -
```

The [negative controls](scripts/negative.py) check a valid record and four deliberate faults including a swap that preserves all group sizes but assigns two nonneighbors as a matching edge. See [results](results/negative.txt). The current emitter uses 128-bit masks and supports orders below 128. Widen the representation and rerun the boundary tests before extending the range.
