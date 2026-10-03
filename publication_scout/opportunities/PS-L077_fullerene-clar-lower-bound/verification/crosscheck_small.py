"""Cross-check method A (work/A1_cpsat/out/clar_v.txt) against method B (brute force) for all isomers, v<=VMAX."""
import sys, subprocess, time
from clar_bruteforce import parse_planar_code, clar_bruteforce
BG = '../work/buckygen/buckygen-1.1/buckygen'
vmax = int(sys.argv[1])
tot = 0
for v in range(20, vmax + 1, 2):
    if v == 22: continue
    graphs = parse_planar_code(subprocess.run([BG, '-d', f'{v}d'], capture_output=True).stdout)
    A = [int(x) for x in open(f'../work/A1_cpsat/out/clar_{v}.txt').read().split()]
    assert len(A) == len(graphs)
    t = time.time()
    B = [clar_bruteforce(g)[0] for g in graphs]
    mism = [i for i in range(len(A)) if A[i] != B[i]]
    tot += len(graphs)
    print(f'v={v} isomers={len(graphs)} mismatches={len(mism)} minB={min(B)} sec={time.time()-t:.1f}', flush=True)
    assert not mism, mism
print(f'TOTAL graphs cross-checked: {tot}, all agree')
