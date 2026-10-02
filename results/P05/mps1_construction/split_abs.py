import sys
from ortools.sat.python import cp_model
from gadgets import chain_pieces, h_of
def sets(t):
    lo,mid,hi=chain_pieces(t)
    B=sorted([y for y in range(t) if y not in lo]+[y+t for y in hi])
    Tp=sorted(list(lo)+[y+t for y in range(t) if y not in hi])
    assert sorted(B+Tp)==list(range(2*t))
    return B,Tp
def solve(t, tl=60, obj=None):
    h=h_of(t); B,Tp=sets(t); Bs,Ts=set(B),set(Tp)
    m=cp_model.CpModel(); v={}
    for x in range(2*t):
        for d in range(-h,h+1):
            y=x+d
            if y in Bs: v[x,d,'B']=m.NewBoolVar('')
            if y in Ts: v[x,d,'T']=m.NewBoolVar('')
    for x in range(2*t): m.AddExactlyOne([v[k] for k in v if k[0]==x])
    for d in range(-h,h+1):
        for p in 'BT': m.AddExactlyOne([v[k] for k in v if k[1]==d and k[2]==p])
    for y in range(2*t):
        p='B' if y in Bs else 'T'
        m.AddExactlyOne([v[(x,y-x,p)] for x in range(2*t) if (x,y-x,p) in v])
    if obj=='dev':
        # prefer x in [0,t) -> B
        m.Maximize(sum(v[k] for k in v if (k[0]<t)==(k[2]=='B')))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    r=s.Solve(m)
    sol=None
    if r in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        sol=sorted((k[0],k[0]+k[1],k[2]) for k in v if s.Value(v[k]))
    return s.StatusName(r),sol
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):
        st,sol=solve(t,obj='dev'); print(t,st)
        if sol and t<=25:
            print(' cross:',[(x,y,p) for x,y,p in sol if (x<t)!=(p=='B')])
