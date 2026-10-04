"""Neighbourhood types of Bui arXiv:2511.00461v2, transcribed from the TeX macros \\myC..\\myZ and Sec. 2 (L, M).
Grid rows top->bottom; 'x' forbidden, 'o' required cell, '.' unconstrained. All 'o' lie in one row.
Occurrence count N(n) = sum over n-cell fixed polyominoes P of the number of translates t with
t+o-cells subset of P and t+x-cells disjoint from P."""
GRIDS = {
 'C': ["x.x","xox","xxx"], 'D': ["x..","xox","xxx"], 'E': ["xox","xxx"], 'F': [".o.","xxx"],
 'G': ["xo.","xxx"], 'H': ["x..","xo.","xxx"], 'L': ["xo..","xxxx"], 'M': ["x...","xo..","xxxx"],
 'P': ["oo.","xxx"], 'Q': ["xoo","xxx"], 'R': ["x...","xoo.","xxxx"], 'S': ["x..","xoo","xxx"],
 'T': ["xoo.","xxxx"], 'U': [".oo.","xxxx"], 'V': ["xooo","xxxx"], 'W': ["x...","xooo","xxxx"],
 'X': ["xoox","xxxx"], 'Y': ["x...","xoox","xxxx"], 'Z': ["x..x","xoox","xxxx"],
}
def offsets(g):
    """(must, forbid) as sets of (dx,dy) relative to the leftmost 'o' (dy=+1 is the row above)."""
    rows=len(g); orow=[r for r in range(rows) if 'o' in g[r]]; assert len(orow)==1; r0=orow[0]
    c0=g[r0].index('o'); must=set(); forb=set()
    for r in range(rows):
        for c,ch in enumerate(g[r]):
            p=(c-c0, r0-r)
            if ch=='o': must.add(p)
            elif ch=='x': forb.add(p)
    return must,forb
def masks(g):
    must,forb=offsets(g); mm=fm=0
    for (dx,dy) in must:
        assert -1<=dx<=2 and -1<=dy<=1; mm|=1<<((dy+1)*4+dx+1)
    for (dx,dy) in forb:
        assert -1<=dx<=2 and -1<=dy<=1, (g,dx,dy); fm|=1<<((dy+1)*4+dx+1)
    return mm,fm
def load_hist(path):
    A={}; H={}
    for line in open(path):
        t=line.split()
        if t[0]=='H': H.setdefault(int(t[1]),{})[int(t[2])]=int(t[3])
        else: A[int(t[0])]=int(t[1])
    return A,H
def counts(path):
    A,H=load_hist(path); N=max(A); out={'A':[A[n] for n in range(1,N+1)]}
    for k,g in GRIDS.items():
        mm,fm=masks(g)
        out[k]=[sum(c for m,c in H[n].items() if (m&mm)==mm and (m&fm)==0) for n in range(1,N+1)]
    return out
