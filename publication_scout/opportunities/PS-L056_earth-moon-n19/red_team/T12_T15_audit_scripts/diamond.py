import itertools
P=range(10); L1=(0,1,2); fails=0; n=0
for L2 in itertools.combinations(P,3):
  for A in itertools.combinations(P,2):
    for B in itertools.combinations(P,2):
      n+=1
      ok=any(a!=c1 and a!=c2 and b!=c1 and b!=c2 and c1!=c2 for c1 in L1 for c2 in L2 for a in A for b in B)
      fails+= not ok
print("list assignments (|L(c1)|=3 fixed,{0,1,2}, palette 10):",n,"failures:",fails)
