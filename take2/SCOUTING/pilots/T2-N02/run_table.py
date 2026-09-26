#!/usr/bin/env python3
"""T2-N02 pilot: |O_{P^k}| for every primitive necklace P (Lyndon word, least rotation with W<B) with
PMIN <= |P| <= PMAX and k = 1, 2, ... while the predicted orbit size stays under BUDGET nodes.
Appends rows to data/orbit_sizes.csv (header written if new). Hard timeout per call; global wall-clock cap.
usage: run_table.py PMIN PMAX BUDGET GLOBAL_SECONDS [KMAX]"""
import subprocess, sys, time, re, os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, 'data', 'orbit_sizes.csv')
PMIN, PMAX, BUDGET, GSEC = int(sys.argv[1]), int(sys.argv[2]), int(float(sys.argv[3])), float(sys.argv[4])
KMAX = int(sys.argv[5]) if len(sys.argv) > 5 else 12
def lyndon(p):
    out = []
    for bits in itertools.product('WB', repeat=p):
        w = ''.join(bits)
        rots = [w[i:] + w[:i] for i in range(p)]
        if w == min(rots) and rots.count(w) == 1: out.append(w)
    return out
new = not os.path.exists(CSV)
f = open(CSV, 'a')
if new:
    f.write('P,p,b,k,m,r,n,size,period,maxlevel,minlen,maxlen,secs,status\n')
t0 = time.time()
for p in range(PMIN, PMAX + 1):
    for P in lyndon(p):
        sizes = {}
        for k in range(1, KMAX + 1):
            if time.time() - t0 > GSEC:
                print('global time cap reached'); sys.exit(0)
            if k >= 3:
                pred = sizes[k - 1] ** 2 / sizes[k - 2]
                if pred > BUDGET:
                    break
            N = P * k
            try:
                out = subprocess.run(['./bsorb', 'neck', N, str(BUDGET)], capture_output=True, text=True,
                                     timeout=120, cwd=HERE).stdout
            except subprocess.TimeoutExpired:
                f.write(f'{P},{p},{P.count("B")},{k},,,,,,,,,,TIMEOUT\n'); f.flush(); break
            g = dict(re.findall(r'(\w+)=([\w.]+)', out))
            status = 'ABORTED_BUDGET' if g['aborted'] == '1' else 'OK'
            f.write(f"{P},{p},{P.count('B')},{k},{g['m']},{g['r']},{g['n']},{g['size'] if status == 'OK' else ''},"
                    f"{g['period']},{g['maxlevel']},{g['minlen']},{g['maxlen']},{g['secs']},{status}\n")
            f.flush()
            if status != 'OK':
                break
            sizes[k] = int(g['size'])
        print(P, sizes, f'{time.time() - t0:.1f}s', flush=True)
print(f'done {time.time() - t0:.1f}s')
