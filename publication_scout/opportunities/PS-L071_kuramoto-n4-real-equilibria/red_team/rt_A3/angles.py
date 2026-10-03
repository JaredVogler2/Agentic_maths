import re,json,sys
from fractions import Fraction
import mpmath as mp
mp.mp.dps=40
t=open(sys.argv[1]).read(); d=json.load(open(sys.argv[2]))
b={k:mp.mpf(Fraction(v).numerator)/Fraction(v).denominator for k,v in d['b'].items()}
P=[mp.mpf(Fraction(p).numerator)/Fraction(p).denominator for p in d['P']]
nums=re.findall(r'(-?\d+)\s*/\s*2\^(\d+)|(-?\d+)(?=[,\]])',t)
vals=[]
for a,e,c in nums:
    vals.append(mp.mpf(int(a))/mp.mpf(2)**int(e) if a else mp.mpf(int(c)))
vals=vals[2:]  # drop leading 0 and 1
assert len(vals)%12==0; n=len(vals)//12
sols=[]; worst=0; maxw=0
for i in range(n):
    v=vals[12*i:12*i+12]; mid=[(v[2*j]+v[2*j+1])/2 for j in range(6)]; maxw=max(maxw,max(abs(v[2*j+1]-v[2*j]) for j in range(6)))
    s3,c3,s2,c2,s1,c1=mid
    th=[mp.atan2(s1,c1),mp.atan2(s2,c2),mp.atan2(s3,c3),mp.mpf(0)]
    B=lambda i,k: b[f"{min(i,k)+1}{max(i,k)+1}"]
    for a in range(3):
        r=sum(B(a,k)*mp.sin(th[a]-th[k]) for k in range(4) if k!=a)-P[a]; worst=max(worst,abs(r))
    sols.append(tuple(float(x) for x in th[:3]))
mind=min(max(abs(mp.mpf(a[j])-b_[j]) for j in range(3)) for i,a in enumerate(sols) for b_ in sols[i+1:])
print(f"solutions checked: {n}; max trig residual at box midpoints: {mp.nstr(worst,3)}; max box width {mp.nstr(maxw,3)}; min pairwise angle sep {mp.nstr(mind,3)}")
