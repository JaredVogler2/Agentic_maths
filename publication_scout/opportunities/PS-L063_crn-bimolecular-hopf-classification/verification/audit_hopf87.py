"""Exact structural audit for Banaji-Boros Hopf_86_plus_1.csv."""
import csv,itertools,sys
def det3(M):
 return M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0])
def rank3(cols):
 return any(det3([[cols[j][i] for j in js] for i in range(3)])!=0 for js in itertools.combinations(range(4),3))
rows=list(csv.reader(open(sys.argv[1],newline=""))); assert len(rows)==87
bm=br=bt=0
for raw in rows:
 r=list(map(int,raw)); assert len(r)==24; cols=[]
 for j in range(4):
  s=r[6*j:6*j+3]; t=r[6*j+3:6*j+6]
  bm+=int(sum(s)>2 or sum(t)>2); bt+=int(s==t); cols.append([t[i]-s[i] for i in range(3)])
 br+=int(not rank3(cols))
out={"rows":len(rows),"bad_molecularity":bm,"bad_trivial_reactions":bt,"bad_rank_rows":br}
print(out); assert out=={"rows":87,"bad_molecularity":0,"bad_trivial_reactions":0,"bad_rank_rows":0}
