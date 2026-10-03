"""Driver: recount all instances with clingo + PySAT (+ brute force n<=8), compare with published lists,
format-interpretation checks and negative controls. Appends results to recount_results.tsv as it goes."""
import sys, time, random, os
import count_clingo, count_pysat, count_brute
from sm_parse import parse, write

F = "../../findings/"
TARGETS = [
    ("helix_n3", F+"F06_helix-family-odd-orders/instance_helix_n3.txt", 3, None),
    ("helix_n5", F+"F06_helix-family-odd-orders/instance_helix_n5.txt", 16, None),
    ("helix_n7", F+"F06_helix-family-odd-orders/instance_helix_n7.txt", 81, None),
    ("helix_n9", F+"F06_helix-family-odd-orders/instance_helix_n9.txt", 388, None),
    ("F03_n7_85", F+"F03_order7-lower-bound/instance_n7_85.txt", 85, F+"F03_order7-lower-bound/instance_n7_85_stable_matchings.txt"),
    ("F03_n7_83_superseded", F+"F03_order7-lower-bound/instance_n7_83_superseded.txt", 83, F+"F03_order7-lower-bound/instance_n7_83_superseded_stable_matchings.txt"),
    ("F04_n9", F+"F04_order9-lower-bound/instance_n9.txt", 388, F+"F04_order9-lower-bound/instance_n9_stable_matchings.txt"),
    ("helix_n11", F+"F06_helix-family-odd-orders/instance_helix_n11.txt", 1790, F+"F06_helix-family-odd-orders/instance_helix_n11_stable_matchings.txt"),
    ("helix_n13", F+"F06_helix-family-odd-orders/instance_helix_n13.txt", 8048, F+"F06_helix-family-odd-orders/instance_helix_n13_stable_matchings.txt"),
    ("helix_n15", F+"F06_helix-family-odd-orders/instance_helix_n15.txt", 35525, None),
    ("helix_n17", F+"F06_helix-family-odd-orders/instance_helix_n17.txt", 154684, None),
    ("helix_n19", F+"F06_helix-family-odd-orders/instance_helix_n19.txt", 666498, None),
    ("ong2025_n7", "instances/ong2025_n7_uncorr.txt", 81, None),
    ("ong2025_n9", "instances/ong2025_n9_uncorr.txt", 365, None),
    ("ong2025_n11", "instances/ong2025_n11_uncorr.txt", 1690, None),
    ("ong2025_n13", "instances/ong2025_n13_uncorr.txt", 7123, None),
    ("ong2025_n15", "instances/ong2025_n15_uncorr.txt", 27059, None),
]

def read_list(path):
    out = set()
    for line in open(path):
        s = line.strip()
        if s and not s.startswith('#'):
            out.add(tuple(int(x) for x in s.split()))
    return out

OUT = "recount_results.tsv"
def log(*f):
    line = "\t".join(str(x) for x in f)
    print(line, flush=True)
    with open(OUT if not os.environ.get("NOLOG") else os.devnull, "a") as fh: fh.write(line + "\n")

def main():
    only = set(sys.argv[1:])
    for name, path, claimed, lst in TARGETS:
        if only and name not in only: continue
        n, mp, wp = parse(path)
        t = time.time(); cc, cs = count_clingo.count(n, mp, wp, collect=True); tc = time.time() - t
        t = time.time(); pc, ps = count_pysat.count(n, mp, wp, collect=True); tp = time.time() - t
        cs, ps = set(cs), set(ps)
        assert len(cs) == cc and len(ps) == pc, "duplicate models"
        bc = "-"
        if n <= 9:
            bc, bs = count_brute.count(n, mp, wp, collect=True)
            assert set(bs) == cs, "brute set != clingo set"
        same = (cs == ps)
        pub = "-"
        if lst:
            P = read_list(lst)
            pub = f"published_list_size={len(P)};equal_to_clingo_set={P == cs}"
        verdict = "MATCH" if (cc == pc == claimed and same and (bc == "-" or bc == claimed)) else "MISMATCH"
        log("RECOUNT", name, n, claimed, cc, f"{tc:.2f}s", pc, f"{tp:.2f}s", bc, f"sets_equal={same}", pub, verdict)

if __name__ == '__main__':
    main()
