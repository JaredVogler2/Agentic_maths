"""Independent recount (different algorithm from work/A2_enum/redel_hist.c): generate all fixed polyominoes of
size n by growing size-(n-1) polyominoes by one cell and normalising (set of frozensets), then count pattern
occurrences directly from the grid definitions (no bitmask window).  Compares with the histogram counts."""
import sys
sys.path.insert(0,'../work/A2_enum')
from patterns import GRIDS, offsets, counts
NMAX=int(sys.argv[1]); hist=sys.argv[2]
def norm(cells):
    mx=min(x for x,y in cells); my=min(y for x,y in cells)
    return frozenset((x-mx,y-my) for x,y in cells)
level={norm({(0,0)})}; mine={k:[] for k in list(GRIDS)+['A']}
pats={k:offsets(g) for k,g in GRIDS.items()}
checked=0
for n in range(1,NMAX+1):
    if n>1:
        new=set()
        for P in level:
            for (x,y) in P:
                for d in ((1,0),(-1,0),(0,1),(0,-1)):
                    c=(x+d[0],y+d[1])
                    if c not in P: new.add(norm(P|{c}))
        level=new
    mine['A'].append(len(level))
    for k,(must,forb) in pats.items():
        tot=0
        for P in level:
            for (x,y) in P:   # anchor = leftmost required cell placed at an occupied cell
                if all((x+dx,y+dy) in P for dx,dy in must) and not any((x+dx,y+dy) in P for dx,dy in forb):
                    tot+=1
            checked+=1
        mine[k].append(tot)
ref=counts(hist)
bad=0
for k in mine:
    if mine[k]!=ref[k][:NMAX]: bad+=1; print("MISMATCH",k,mine[k],ref[k][:NMAX])
print("independent recount n<=%d: %d sequences compared, %d mismatches, %d (polyomino,pattern) pairs scanned, A=%s"%(NMAX,len(mine),bad,checked,mine['A']))
assert bad==0 and checked>0
