#!/usr/bin/env python3
"""Direct sum of two instances (order a + b): every person ranks the own block first (in the original order), then
the other block (in the other block's index order). Cross pairs never block, so #stable = product. Used as annealing
seeds for n = 11, 13 (A5)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "verification"))
import smp

def dsum(A, B):
    (MA, WA), (MB, WB) = A, B
    a, b = len(MA), len(MB)
    MP = [list(L) + [a + j for j in range(b)] for L in MA] + [[a + x for x in L] + list(range(a)) for L in MB]
    WP = [list(L) + [a + j for j in range(b)] for L in WA] + [[a + x for x in L] + list(range(a)) for L in WB]
    return MP, WP

if __name__ == "__main__":
    I = lambda p: smp.read_instance(os.path.join(ROOT, p))
    src = {
        "n7_85": "findings/F03_order7-lower-bound/instance_n7_85.txt",
        "n9_388": "findings/F04_order9-lower-bound/instance_n9.txt",
        "n6_48": "reproduction/instances/latin_A351413_n6.txt",
        "n4_10": "reproduction/instances/latin_A351413_n4.txt",
        "n2_2": "reproduction/instances/latin_A351413_n2.txt",
        "n3_3": "reproduction/instances/latin_A351413_n3.txt",
    }
    combos = [("n7_85", "n4_10"), ("n9_388", "n2_2"), ("n7_85", "n6_48"), ("n9_388", "n4_10")]
    k = 0
    for x, y in combos:
        MP, WP = dsum(I(src[x]), I(src[y]))
        c = smp.count_lattice(MP, WP)
        fn = os.path.join(HERE, "seeds", f"sum_{x}+{y}.txt")
        smp.write_instance(fn, MP, WP, f"direct sum {x} + {y}; stable matchings = {c}")
        print(fn, len(MP), c); k += 1
    print(f"wrote {k} seeds")
