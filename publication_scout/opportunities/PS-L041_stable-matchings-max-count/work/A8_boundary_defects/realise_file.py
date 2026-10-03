import sys
from sched import *
def load(fn):
    L = [l.split() for l in open(fn) if not l.startswith("#")]
    n = int(L[0][0]); return n, [tuple(int(x) for x in l if int(x) >= 0) for l in L[1:]]
if __name__ == "__main__":
    for fn in sys.argv[1:]:
        n, S = load(fn); MP, WP = realise(n, S)
        print(fn, "n", n, "L", len(S), "abstract", ideals(n, S), "rp (R, poset, mdfs)", rp_count(MP, WP))
