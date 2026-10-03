import sys,re
s=open(sys.argv[1]).read().strip().rstrip(':').strip()
s2=re.sub(r'(-?\d+) / 2\^\(?(-?\d+)\)?', r'(\1)/2**(\2)', s)
from fractions import Fraction
v=eval(s2)
print("status",v[0]); sols=v[1][1]; print("real solutions isolated:",len(sols))
# check distinct & on circle loosely
for s_ in sols:
    m=[(a+b)/2 for a,b in s_]
    print(" ".join(f"{t:+.6f}" for t in m), f"res {m[0]**2+m[3]**2-1:+.1e}")
