#!/usr/bin/env python3
"""Run msolve on a params json; report real-solution count (isolating boxes) and the degree of the
rational parametrization (= number of complex solutions when the ideal is radical in shape position;
msolve's -P output: [dim, [char, nvars, deg, vars, linear form, [elim poly, ...]]])."""
import sys, subprocess, re, json, os
from fractions import Fraction as F
here=os.path.dirname(os.path.abspath(__file__))
def run(params, tag):
    subprocess.run([sys.executable, f'{here}/gen.py', params, f'{here}/{tag}'], check=True)
    subprocess.run(['msolve','-t','1','-f',f'{here}/{tag}.ms','-o',f'{here}/{tag}.msolve.out'],check=True)
    subprocess.run(['msolve','-t','1','-P','1','-f',f'{here}/{tag}.ms','-o',f'{here}/{tag}.msolveP.out'],check=True)
    txt=open(f'{here}/{tag}.msolve.out').read().replace('\n','')
    if txt.startswith('[1,') or txt.startswith('[-1'):
        return {'tag':tag,'msolve_raw':txt[:80]}
    # each box: 6 intervals [a,b]; parse all intervals
    num=r'-?\d+(?: / 2\^\d+)?'
    ivs=re.findall(r'\[('+num+r'), ('+num+r')\]', txt)
    def val(s):
        s=s.replace(' ','')
        if '/' in s:
            a,b=s.split('/'); return F(int(a), 2**int(b.split('^')[1]))
        return F(int(s))
    ivs=[(val(a),val(b)) for a,b in ivs]
    assert len(ivs)%6==0
    boxes=[ivs[6*j:6*j+6] for j in range(len(ivs)//6)]
    # sanity: each box must contain a point with c^2+s^2=1 (interval check) and boxes pairwise disjoint
    def ivsq(a,b):
        lo=0 if a<=0<=b else min(a*a,b*b); return lo,max(a*a,b*b)
    ok_circle=all(all(ivsq(*bx[2*i])[0]+ivsq(*bx[2*i+1])[0]<=1<=ivsq(*bx[2*i])[1]+ivsq(*bx[2*i+1])[1] for i in range(3)) for bx in boxes)
    def disjoint(A,B): return any(a[1]<b[0] or b[1]<a[0] for a,b in zip(A,B))
    pair_disjoint=all(disjoint(boxes[i],boxes[j]) for i in range(len(boxes)) for j in range(i))
    Ptxt=open(f'{here}/{tag}.msolveP.out').read().replace('\n','')
    m=re.match(r'\[0, \[0,\s*(\d+),\s*(\d+),',Ptxt)
    deg=int(m.group(2)) if m else None
    # trivial solutions: all c in {+-1}
    ntriv=sum(1 for bx in boxes if all(abs(abs((bx[2*i][0]+bx[2*i][1])/2)-1)<F(1,10**20) for i in range(3)))
    return {'tag':tag,'n_real_boxes':len(boxes),'boxes_pairwise_disjoint':pair_disjoint,'boxes_meet_circle':ok_circle,
            'param_degree_complex':deg,'n_trivial_0_pi':ntriv}
if __name__=='__main__':
    print(json.dumps(run(sys.argv[1],sys.argv[2])))
