import sys, json, random, subprocess, re
from fractions import Fraction as Fr
sys.path.insert(0,'/home/user/Agentic_maths/publication_scout/opportunities/PS-L071_kuramoto-n4-real-equilibria/verification')
import sympy as sp
from exact_count import certify
random.seed(20261003)
keys=["12","13","14","23","24","34"]
ok=0
for t in range(3):
    b={k:str(Fr(random.randint(-5000,5000),1000)) for k in keys}
    P=[str(Fr(random.randint(-500,500),1000)) for _ in range(3)]
    if t==0: P=["0","0","0"]
    json.dump({"b":b,"P":P},open(f"rand{t}.json","w"))
    subprocess.run(f"python3 mk.py rand{t}.json > rand{t}.ms && msolve -t 2 -f rand{t}.ms -o rand{t}.out",shell=True,check=True)
    s=open(f"rand{t}.out").read().strip().rstrip(':').strip()
    v=eval(re.sub(r'(-?\d+) / 2\^\(?(-?\d+)\)?', r'(\1)/2**(\2)', s))
    nm=len(v[1][1]) if v[0]==0 else None
    r=certify({(int(k[0]),int(k[1])):sp.Rational(x) for k,x in b.items()},[sp.Rational(x) for x in P],verbose=False)
    print(t,b,P,"msolve real:",nm,"exact_count:",r)
