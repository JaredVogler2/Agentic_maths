# PS-L030 work: 1,2-TSP subtour-LP gap over complete vertex lists

## Method
For a vertex x of the subtour polytope S^n and a set E1 of cost-1 edges (all other edges cost 2),
OPT(E1) = 2n - F(E1), where F(E1) = n if E1 contains a Hamiltonian cycle and otherwise the maximum size of a linear
forest in E1, and c.x = 2n - x(E1). Then

    gap_n = max over vertex classes x of S^n, and E1 within supp(x), of (2n - F(E1)) / (2n - x(E1)).

(Every 1,2 cost function has an optimal LP vertex, so gap_n is at least the max; conversely c.x >= LP(c). Edges
outside supp(x) can be taken to cost 2 without loss, since making them cost 1 only lowers OPT.)

`gap12.c`, two independent algorithms in one file:
* mode Z: all 2^m subsets of supp(x) (m <= 19 used); F by a subset-max transform over linear forests and Hamiltonian
  cycles. Exact per-vertex maxima.
* mode B p q: branch and bound (include/exclude edges by decreasing x; greedy linear forest as a lower bound on F;
  survivors resolved by an exact path-cover DP). Lists every vertex class having some E1 with ratio >= p/q.

Build: `gcc -O2 -o gap12 gap12.c`. Runs: `./gap12 Z n data/vertices<n>.txt`, `./gap12 B n p q file [shard nshards]`.

## Data (CC BY 4.0; Cook, Hougardy, Petrich, "Vertices of the Subtour Polytope", bonndata doi:10.60507/FK2/JK95PC, v3.0)
`data/vertices6..11.txt` are unmodified copies. n = 12 (18 MB) and n = 13 (7z) were used from scratch and are not
committed; download with `curl -L -o vertices12.txt https://bonndata.uni-bonn.de/api/access/datafile/16121` (file id
54718 for vertices13.7z).

| file | sha256 |
|---|---|
| vertices6.txt | 63b480d51ab220600050a4c3a4b564dc5080216691b20292802c2edf4fecd27c |
| vertices7.txt | 887971d6ae19751168da9f62daf653991be2bf0f7b717b311d1c6d01d741c605 |
| vertices8.txt | a15740257d58751cd59c700f81408cec770ce51496e6ef80261f32fdd7e358d6 |
| vertices9.txt | a3a19f62870837af1cec459e6e916788695571d6b0e068557f8f065958f102ac |
| vertices10.txt | f89fa15db7d089c5620e674e160abd501ba66f55347554c9aa872412bc77cf31 |
| vertices11.txt | f4501d69d8308630177510fa85859260f557644a13e1ae7f3f563e2db622dec9 |
| vertices12.txt (not committed) | 92541216c2a10d23711cd7fd3513e59e18d798a1184c9231358c977eebccef05 |
| vertices13.7z (not committed) | 3a987b0f32f1840355c6859b45d5f09a972ab21f9fc352f535dce1d2d369876a |

## Runs (`runs/`)
See `../findings/F01_gap-le-10-9-complete-lists-n12/FINDING.md` for the results table and CPU times.
