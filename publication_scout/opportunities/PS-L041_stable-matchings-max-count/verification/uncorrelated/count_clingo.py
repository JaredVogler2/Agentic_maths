"""Count stable matchings with clingo (ASP), encoding written directly from the definition."""
import sys, time, clingo
from sm_parse import parse, ranks

ENCODING = r"""
man(M) :- mrank(M,_,_).
woman(W) :- wrank(W,_,_).
% perfect matching
1 { match(M,W) : woman(W) } 1 :- man(M).
1 { match(M,W) : man(M) } 1 :- woman(W).
% m strictly prefers w to his current partner
mprefers(M,W) :- match(M,W2), mrank(M,W,R), mrank(M,W2,R2), R < R2.
% w strictly prefers m to her current partner
wprefers(W,M) :- match(M2,W), wrank(W,M,R), wrank(W,M2,R2), R < R2.
% no blocking pair
:- mprefers(M,W), wprefers(W,M).
#show match/2.
"""

def facts(n, mpref, wpref):
    mr, wr = ranks(mpref), ranks(wpref)
    out = []
    for m in range(n):
        for w in range(n):
            out.append(f"mrank({m+1},{w+1},{mr[m][w]+1}).")
            out.append(f"wrank({w+1},{m+1},{wr[w][m]+1}).")
    return "\n".join(out)

def count(n, mpref, wpref, collect=False):
    ctl = clingo.Control(["--models=0", "--parallel-mode=1"])
    ctl.add("base", [], ENCODING + facts(n, mpref, wpref))
    ctl.ground([("base", [])])
    sols = [] ; cnt = 0
    with ctl.solve(yield_=True) as h:
        for mdl in h:
            cnt += 1
            if collect:
                part = [0] * n
                for s in mdl.symbols(shown=True):
                    m, w = s.arguments[0].number, s.arguments[1].number
                    part[m - 1] = w
                sols.append(tuple(part))
    return cnt, sols

if __name__ == '__main__':
    for p in sys.argv[1:]:
        n, mp, wp = parse(p)
        t = time.time(); c, _ = count(n, mp, wp)
        print(f"{p}\tn={n}\tclingo_count={c}\ttime={time.time()-t:.2f}s", flush=True)
