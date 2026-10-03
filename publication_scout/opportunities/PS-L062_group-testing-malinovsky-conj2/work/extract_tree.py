"""Extract an optimal nested procedure from implementation A (exact Fractions) as an explicit decision tree (JSON).
Node: {"test": [unit indices], "neg": node|null, "pos": node|null}. null = procedure stops on that branch.
Usage: python3 extract_tree.py p1 p2 ... (rationals like 3/10) -> writes tree_<tag>.json"""
import json, sys
from fractions import Fraction as F
from nested_dp import make_solver


def build_tree(q):
    N = len(q)
    V, full = make_solver(q, one=F(1))
    Q = {}
    def Qm(m):
        r = F(1)
        for i in range(N):
            if m >> i & 1:
                r *= q[i]
        return r
    pc = lambda m: bin(m).count("1")
    def sub(m):
        s = m
        while s:
            yield s
            s = (s - 1) & m
    def node(B, D):
        if B == 0 and D == 0:
            return None
        target = V(B, D)
        if D == 0:
            for Bp in sub(B):
                rest = B ^ Bp; qn = Qm(Bp)
                vpos = V(rest, 0) if pc(Bp) == 1 else V(rest, Bp)
                if 1 + qn * V(rest, 0) + (1 - qn) * vpos == target:
                    return {"test": [i for i in range(N) if Bp >> i & 1],
                            "neg": node(rest, 0),
                            "pos": node(rest, 0) if pc(Bp) == 1 else node(rest, Bp)}
        else:
            den = 1 - Qm(D)
            for Dp in sub(D):
                if Dp == D:
                    continue
                rest = D ^ Dp; pp = (1 - Qm(Dp)) / den
                vpos = V(B | rest, 0) if pc(Dp) == 1 else V(B | rest, Dp)
                vneg = V(B, 0) if pc(rest) == 1 else V(B, rest)
                if 1 + pp * vpos + (1 - pp) * vneg == target:
                    return {"test": [i for i in range(N) if Dp >> i & 1],
                            "pos": node(B | rest, 0) if pc(Dp) == 1 else node(B | rest, Dp),
                            "neg": node(B, 0) if pc(rest) == 1 else node(B, rest)}
        raise RuntimeError("no optimal action found")
    return V(full, 0), node(full, 0)


if __name__ == "__main__":
    p = [F(x) for x in sys.argv[1:]]
    q = [1 - x for x in p]
    val, tree = build_tree(q)
    tag = "_".join(str(x).replace("/", "o") for x in p)
    json.dump({"p": [str(x) for x in p], "claimed_value": str(val), "tree": tree}, open(f"tree_{tag}.json", "w"))
    print("value", val, float(val), "->", f"tree_{tag}.json")
