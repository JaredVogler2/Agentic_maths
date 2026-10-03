# Red-team independent counter (L041-defects, v8tfe7): enumerate ALL stable matchings
# of an instance with a SAT solver (pysat Cadical / Glucose) + blocking clauses.
# Method is unrelated to lattice/rotation/DFS counters. Also re-checks each model
# with a direct O(n^2) blocking-pair test and compares to the listed matchings file.
import sys, itertools
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

def read_inst(path):
    nums=[]
    for line in open(path):
        line=line.split('#')[0].strip()
        if line: nums.append([int(t) for t in line.split()])
    n=nums[0][0]; assert len(nums[0])==1
    rows=nums[1:]
    assert len(rows)==2*n, (len(rows),n)
    for r in rows: assert sorted(r)==list(range(1,n+1)), r
    men=[[w-1 for w in r] for r in rows[:n]]
    wom=[[m-1 for m in r] for r in rows[n:]]
    return n,men,wom

def stable(n,men,wom,match):  # match[m]=w
    mr=[{w:i for i,w in enumerate(l)} for l in men]
    wr=[{m:i for i,m in enumerate(l)} for l in wom]
    wp=[None]*n
    for m,w in enumerate(match): wp[w]=m
    assert sorted(match)==list(range(n))
    for m in range(n):
        for w in range(n):
            if mr[m][w]<mr[m][match[m]] and wr[w][m]<wr[w][wp[w]]: return False
    return True

def count(path, solver_name):
    n,men,wom=read_inst(path)
    v=lambda m,w: m*n+w+1
    mr=[{w:i for i,w in enumerate(l)} for l in men]
    wr=[{m:i for i,m in enumerate(l)} for l in wom]
    cls=[]; top=n*n
    for m in range(n):
        e=CardEnc.equals([v(m,w) for w in range(n)],1,top_id=top,encoding=EncType.pairwise); cls+=e.clauses
    for w in range(n):
        e=CardEnc.equals([v(m,w) for m in range(n)],1,top_id=top,encoding=EncType.pairwise); cls+=e.clauses
    for m in range(n):
        for w in range(n):
            c=[v(m,w)]+[v(m,w2) for w2 in men[m][:mr[m][w]]]+[v(m2,w) for m2 in wom[w][:wr[w][m]]]
            cls.append(c)
    sols=set()
    with Solver(name=solver_name,bootstrap_with=cls) as s:
        while s.solve():
            mod=s.get_model()
            match=[None]*n
            for m in range(n):
                for w in range(n):
                    if mod[v(m,w)-1]>0: match[m]=w
            assert stable(n,men,wom,match)
            t=tuple(match); assert t not in sols
            sols.add(t)
            s.add_clause([-v(m,match[m]) for m in range(n)])
    return n,sols

if __name__=="__main__":
    for path in sys.argv[1:]:
        res={}
        for sn in ("cadical153","glucose4"):
            n,sols=count(path,sn); res[sn]=sols
        assert res["cadical153"]==res["glucose4"]
        sols=res["cadical153"]
        lst=path.replace('.txt','_stable_matchings.txt')
        listed=set()
        try:
            for line in open(lst):
                if line.strip() and not line.startswith('#'):
                    listed.add(tuple(int(t)-1 for t in line.split()))
        except FileNotFoundError: listed=None
        same = (listed==sols) if listed is not None else 'n/a'
        print(f"{path.split('/')[-1]} n={n} sat_count={len(sols)} (cadical153==glucose4) listed_file_equal={same} models_rechecked={len(sols)}",flush=True)
