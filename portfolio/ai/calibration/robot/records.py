"""Compress exact review rosters, with no human outcomes used to order positions."""
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
import csv,io
from bounds import read,bound,dot,groups,HERE
from frontier import frontier,evaluate
from fixed import pure_curve
from tickets import rebalance,value


def number(rows):
    # Positions within a cell of equal predictions are arbitrary and fixed
    # before labels. Their human outcomes play no role.
    order=defaultdict(list)
    for i,s in enumerate(rows):
        task,run,a,pa,b,pb,n,f=s
        if a:
            order[task,b].extend((i,x) for x in range(n))
    labels={}
    for g,d in order.items():
        for j,ix in enumerate(d):
            labels[ix]=g+(j+1,)
    return labels,order


def task_rosters(rows,m):
    key='task'
    reports=pure_curve(rows,key)
    D=[reports[j][0] for j in range(len(reports))]
    opt,w=value(D,39,m)
    code,cells=number(rows)
    raw=[]
    for t in w:
        s=set()
        for (task,),(i,j) in reports[t][1]:
            for v,count in [(1,i),(0,j)]:
                s.update(cells[task,v][:count])
        assert len(s)==t
        raw.append(s)
    filled=rebalance(raw,39)
    amounts=Counter(x for s in filled for x in s)
    # Expand by distinct selection multiplicity only. The arbitrary placement
    # of failures within a cell is used as a feasible network start.
    expanded=[]
    weights=[]
    for i,r in enumerate(rows):
        n,h=r[-2:]
        for x in range(n):
            expanded.append((*r[:-2],1,int(x<h)))
            weights.append(F(amounts[i,x],m))
    lo,assignment=bound(expanded,key,weights)
    assert lo==opt
    buff=io.StringIO()
    put=csv.writer(buff,lineterminator='\n').writerow
    put(['ticket','task','B_verdict','position'])
    for t,L in enumerate(filled,1):
        for x in sorted(L):
            put([t,*code[x]])
    return opt,buff.getvalue()


def expose(raw,level,include=False):
    rows,lists,flows=frontier(raw,level)
    sizes=sorted(lists)
    # For each segment store a least favorable fractional assignment.
    # Also include the pure list attaining its left endpoint. All sizes and
    # objective values are integers. An empty field means no adjacent segment.
    stream=io.StringIO()
    put=csv.writer(stream,lineterminator='\n').writerow
    put('left value right nextvalue row selected failures'.split())
    for i,x in enumerate(sizes):
        if i+1<len(sizes):
            y=sizes[i+1]
            series=flows[x,y]
        else:
            y=['','']
            series=['']*len(rows)
        for j,(d,fn) in enumerate(zip(lists[x],series,strict=True)):
            if d or fn:
                put([*x,*y,j,d,fn])
    target,_,_,q=evaluate(rows,lists,flows,39)
    if include:
        assert all(w in (0,1) for w in q)
        h=dot(q,[x[-1] for x in rows])
        high,_=bound(rows,level,q,-1)
        roster=io.StringIO()
        write=csv.writer(roster,lineterminator='\n').writerow
        write(['task','p_a','B_verdict','p_b','attempts'])
        for r,w in zip(rows,q):
            if w:
                t,run,a,pa,b,pb,n,f=r
                assert a
                write([t,pa,b,pb,n])
        return stream.getvalue(),(target,h,high),roster.getvalue()
    return stream.getvalue()


def files(raw):
    out={}
    for n in [1,2,11,12]:
        opt,s=task_rosters(raw,n)
        print(n,'equal lists, worst-case mean',opt,flush=True)
        out[f'task_{n}.csv']=s
    for a in ['verdict','task','score','run']:
        x=expose(raw,a,a=='score')
        if a=='score':
            x,stats,s=x
            print('Exact score roster, min/observed/max',*stats,flush=True)
            out['score_39.csv']=s
        out[a+'_certificate.csv']=x
    return out


if __name__=='__main__':
    out=files(read())
    for name,s in out.items():
        assert (HERE/'plans'/name).read_text()==s
