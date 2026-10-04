"""Integrator check (2026-10-04, after RT01): the RT01 N=20 certificate's counts agree with the discovery N=18 counts
for n<=18 (17 types x 18) and satisfy the five splitting identities for n<=20."""
import json
c=json.load(open('rt01/rt_cert_N20_B4.4922_forDisc.json')); d=json.load(open('../work/A1_initial_terms/cert_N18_B4.4980.json'))
cn=c['exact_counts']; n=0; bad=0
for k in cn:
    for i in range(18):
        n+=1; bad+= cn[k][i]!=d['exact_counts'][k][i]
print("n<=18 agreement with discovery counts:",n,"compared,",bad,"diffs")
m=0;b=0
for a,(x,y) in {'F':('G','P'),'G':('E','Q'),'H':('D','S'),'T':('X','V'),'R':('Y','W')}.items():
    for i in range(20):
        m+=1; b+= cn[a][i]!=cn[x][i]+cn[y][i]
print("splitting identities n<=20:",m,"checked,",b,"failures")
assert n==306 and bad==0 and m==100 and b==0
print("OK")
