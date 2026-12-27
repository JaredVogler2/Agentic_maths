# Clar covers through 130 vertices

[Problem](README.md) · [Earlier census and certificate format](COVERS.md) · [Driver](scripts/wide.sh) · [128 log](results/wide128.txt) · [130 log](results/wide130.txt)

**27 December 2026 · Computational evidence.** For each generated fullerene at 128 and 130 vertices we exhibit 11 disjoint hexagonal faces and a perfect matching on the remaining vertices. The target is C ≥ ⌈(v−20)/10⌉. The required number of hexagons is the same at these two orders, with no rounding slack at 130.

| Vertices | Records checked | Hexagons per witness | Residual matching edges |
|---:|---:|---:|---:|
| 128 | 3,114,236 | 11 | 31 |
| 130 | 3,580,637 | 11 | 32 |

Together these add 6,694,873 checked records to the earlier 16,949,099. The combined 23,643,972 covers span all even orders 82–130 in the buckygen census. Replicated records from the independent 114-vertex census are excluded. This is a lower bound on the Clar number for each record. The search stops at the first witness. Counts match the pinned generator guide, but completeness still depends on the generator at both new orders. A second census comparison, extension to 132 where the target increases to 12, and a general theorem remain open.

## Crossing the word boundary

[The adapter](scripts/wide.py) works on temporary copies. At 128 the initial mask is all ones, avoiding a shift by the bit width. Vertex indices 0–127 fit in the existing unsigned 128-bit masks. At 130 the [extended mask](scripts/extra_bits.hpp) represents vertices 128 and 129 in an extra word. Subtraction by one borrows when the low part is zero. Thus clearing the lowest set bit still works. The initial mask is obtained by subtracting one from the bit at position 130. The graph arrays, byte buffer and path storage also grow.

The independent witness checker uses byte labels and face walks in the opposite rotation. It uses no mask arithmetic. Only array sizes and the allowed order change in that program. The two saved SHA-256 digests per order identify the entire input graph stream and the entire witness stream.

[Boundary tests](scripts/boundary.py) compile both variants with undefined-behavior sanitization. Both emitted byte-identical covers on the same 110 records of order 128. The wide variant also checked 2,450 records at order 130. Overwriting the last label of the last record with an out-of-range value failed an assertion in every build and order tested. [Test output](results/boundary.txt)

## Reproduction

Use Bash, GNU coreutils, Python 3, GCC and G++ 14 with assertions enabled. Allow 2.5 GB of temporary disk. Run from this problem folder in a full checkout. The driver verifies the pinned sources of [buckygen 1.1](../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1/buckygen.c), including the [guide](../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1/buckygen-guide.txt), and the original three C++ files. It reuses the temporary filenames at each order. To retain both raw streams, run separately with 128 or 130 after the source directory.

```bash
set -eo pipefail
src=../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1
bash scripts/wide.sh "$src" | diff -u <(cat results/wide128.txt results/wide130.txt) -
d=$(mktemp -d)
gcc -O3 "$src/buckygen.c" -o "$d/gen"
python3 scripts/boundary.py "$d/gen" | diff -u results/boundary.txt -
```
