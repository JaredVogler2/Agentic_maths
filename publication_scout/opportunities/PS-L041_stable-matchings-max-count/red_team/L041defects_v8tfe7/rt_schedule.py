# Red-team: independent re-implementation of the F09 schedule -> canonical realisation rule;
# checks (i) no couple formed twice, (ii) rotation/man-move counts, (iii) realisation == instance file.
import sys
F='../../findings/F09_swap-schedule-search/'
def inst(path):
    rows=[[int(t) for t in l.split()] for l in open(path) if l.strip() and not l.startswith('#')]
    n=rows[0][0]; return n,rows[1:n+1],rows[n+1:2*n+1]
for n,c in [(9,420),(11,1855),(13,9936),(15,37622)]:
    L=[l.split() for l in open(F+f'schedule_n{n}_{c}.txt') if l.strip() and not l.startswith('#')]
    nn,R=map(int,L[0]); rots=[tuple(map(int,r)) for r in L[1:]]; assert nn==n and len(rots)==R
    out=[]
    for direction in (0,1):
        p=list(range(n)); hist=[[i] for i in range(n)]; whist=[[i] for i in range(n)]; ok=True
        for r in rots:
            ms=[x for x in r if x>=0]
            if len(ms)==2: a,b=ms; p[a],p[b]=p[b],p[a]
            else:
                a,b,cc=ms
                if direction==0: p[a],p[b],p[cc]=p[b],p[cc],p[a]
                else: p[a],p[b],p[cc]=p[cc],p[a],p[b]
            for m in ms:
                if p[m] in hist[m]: ok=False
                hist[m].append(p[m]); whist[p[m]].append(m)
        men=[[w+1 for w in h]+[w+1 for w in range(n) if w not in h] for h in hist]
        wom=[[m+1 for m in reversed(h)]+[m+1 for m in range(n) if m not in h] for h in whist]
        _,IM,IW=inst(F+f'instance_n{n}_{c}.txt')
        moves=sum(len(h)-1 for h in hist)
        sizes=[len([x for x in r if x>=0]) for r in rots]
        out.append(f'dir{direction}: no_repeat_couple={ok} realisation==file={(men==IM and wom==IW)}')
    print(f'n={n} rotations={R} (size3={sizes.count(3)}) man_moves={moves}/{n*(n-1)} '+' ; '.join(out))
