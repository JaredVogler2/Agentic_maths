# Calibrate rt_sat_count on the published Ong et al. 2025 pair tables (expected 81,365,1690,7123,27059).
import re,sys
sys.path.insert(0,'.')
import rt_sat_count as R
txt=open('../../literature/oeis_a357271_1_ong2025.txt').read()
blocks=re.findall(r'/\*\s*order (\d+) example with (\d+) SM\s*\n(.*?)\*/',txt,re.S)
for n,exp,body in blocks:
    n=int(n); rows=[r for r in body.strip().split('\n') if r.strip()][:n]
    pairs=[re.findall(r'(\d+)\s*,\s*(\d+)',r) for r in rows]
    men=[[None]*n for _ in range(n)]; wom=[[None]*n for _ in range(n)]
    for m in range(n):
        for w,(a,b) in enumerate(pairs[m]):
            men[m][int(a)-1]=w+1; wom[w][int(b)-1]=m+1
    fn=f'ong_n{n}.txt'
    with open(fn,'w') as f:
        f.write(f'{n}\n'); [f.write(' '.join(map(str,r))+'\n') for r in men+wom]
    nn,sols=R.count(fn,'cadical153')
    print(f'Ong n={n} expected={exp} sat_count={len(sols)} {"OK" if len(sols)==int(exp) else "MISMATCH"}',flush=True)
