# Cross-checking the C₁₁₄ fullerene census

[Problem](README.md) · [Driver](scripts/census114.sh) · [Canonicalization](scripts/canonical114.cpp) · [Recorded output](results/census114.txt)

**27 December 2026.** Two generators produced exactly the same 1,008,444 embedded cubic maps at 114 vertices, up to vertex relabelling, local rotation and simultaneous reflection. Each stream was duplicate-free under this equivalence. We compared all 344,887,848 bytes of the sorted canonical codes with `cmp`. The recorded SHA-256 digests are for replay.

## Sources and scope

- Gunnar Brinkmann's **fullgen**, distributed with [plantri 5.5](https://users.cecs.anu.edu.au/~bdm/plantri/plantri55.tar.gz), generated 34,194,065 candidate maps and reduced them to 1,008,444 representatives. The supplied guide documents a corrected historical omission first affecting unrestricted fullerenes at 136 vertices. Fullgen used all three cases, without the isolated-pentagon restriction.
- [buckygen 1.1](https://github.com/JaredVogler2/Agentic_maths/tree/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1) generated the dual triangulations with 59 vertices, outputting their cubic duals. The driver pins both source distributions by digest.

The original fullgen source emitted a GCC warning about a variable-length copy into a five-entry array in `put_in_liste`. The driver adds an abort if the copy length would exceed this limit or be negative. The guarded rerun completed and matched all 460,858,923 bytes of the normalized original stream. Fullgen's one-byte records have an explicit little-endian header. We normalize only the header and leave all record bytes untouched.

## How the exact comparison works

Check cubic adjacency, reciprocal edges, face lengths and the count of twelve pentagons. For each of the 60 directed edges bordering a pentagon in the specified orientation, also consider its reverse in the reflected orientation. The five lengths of faces across the pentagon's successive edges form a local key. Retain all roots with the smallest key, so ties never depend on the input numbering.

At each retained root, label vertices in order of breadth-first discovery. Start the root's neighbor list at the chosen edge and every other vertex's list at the edge to its discoverer. Read neighbors in the chosen cyclic direction throughout. The least resulting 342-byte adjacency list is the canonical code. The candidate roots and traversals are carried into each other by every map isomorphism including a global reflection. Conversely equal full lists exhibit the same labelled map. For simple 3-connected planar graphs, Whitney's unique embedding theorem identifies these map classes with abstract isomorphism classes up to reflection.

This cross-check reduces dependence on a particular generator at C₁₁₄. Agreement cannot exclude omissions shared by both. It supplies no proof for arbitrary orders or exact maximum Clar numbers.

## Replay

Use Bash, Python 3, GNU utilities, GCC and G++ with assertions enabled. Allow about 2 GB of working disk space. A local tarball and buckygen source directory can be supplied as arguments two and three. The optional test exercises 1,024 maps from each stream with a permutation of the vertex labels, random starting positions in neighbor lists, and both orientations.

```bash
set -euo pipefail
d=$(mktemp -d)
bash scripts/census114.sh "$d/streams" > "$d/observed.txt"
diff -u results/census114.txt "$d/observed.txt"
g++ -O3 -std=c++17 scripts/test_canonical114.cpp -o "$d/test"
"$d/test" < "$d/streams/full114.pc"
"$d/test" < "$d/streams/bucky114.pc"
```

Both tests passed in this run. All records were used in the set comparison.
