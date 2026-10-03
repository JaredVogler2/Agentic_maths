"""Definition-level validation independent of the generator's check function."""
import json, pathlib, math, collections, hashlib
from explicit_general import construct
from explicit_k45 import construct as original

def verify(classes,n):
    moduli=[]; memberships=collections.Counter()
    for points in classes:
        pts=sorted(points)
        if len(pts)<2: raise ValueError('singleton')
        d=pts[1]-pts[0]
        if d<2: raise ValueError('modulus')
        residue=pts[0]%d
        actual=list(range(residue or d,n+1,d))
        if pts!=actual: raise ValueError('not a full class')
        moduli.append(d);memberships.update(actual)
    if len(set(moduli))!=len(moduli): raise ValueError('duplicate modulus')
    if memberships!=collections.Counter(range(1,n+1)): raise ValueError('not a partition')
    return min(moduli),max(moduli)

if __name__=='__main__':
    outcomes=[]
    for path in sorted(pathlib.Path(__file__).parent.glob('extension_K*.json')):
        rec=json.loads(path.read_text())
        if rec['status']!='FEAS':continue
        K=rec['K']; tested=[]
        for t in list(range(5,302))+[1001,2003]:
            if math.gcd(t,6)!=1:continue
            cl=construct(K,rec['plan'],t)
            mn,mx=verify(cl,K*t)
            if mn!=rec['minc']*t-(t-1)//2:raise ValueError('minimum')
            tested.append(t)
        sample=construct(K,rec['plan'],5)
        bad=[sample[:-1],sample+[sample[0]],[[p+1 for p in c] for c in sample],[[c[0]] if i==0 else c for i,c in enumerate(sample)]]
        for b in bad:
            try:verify(b,K*5)
            except ValueError:pass
            else:raise AssertionError('negative control accepted')
        outcomes.append(dict(K=K,parameters=tested,negative_controls_rejected=4))
    ts=[t for t in range(5,302) if math.gcd(t,6)==1]
    for t in ts:verify(original(t)[0],45*t)
    print(json.dumps(dict(plans=outcomes,original_theorem_M_parameters=ts),indent=2))
