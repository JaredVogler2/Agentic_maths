#!/usr/bin/env python3
"""Compare fibration output (fib_validate.txt) with complete direct searches (fib_validate_direct.txt)."""
import re
def trip(line): return [tuple(map(int,t)) for t in re.findall(r'\[(-?\d+), (-?\d+), (-?\d+)\]', line)]
fib={l.split(' : ')[0]:l for l in open('fib_validate.txt').read().strip().split('\n')}
dirc={l.split(' : ')[0]:l for l in open('fib_validate_direct.txt').read().strip().split('\n')}
ok=True
for c0 in (1,3):
    key=f'yz c0={c0}'
    f=lambda x: x**3+x*x+3*x+c0
    # fibration line: entries [c, rlo, rhi, rk, #pts, max|x|, [sols]]; keep only 3-integer solution triples with right residual
    F={s for s in trip(fib[key]) if s[1]**2*s[2]+s[1]*s[2]**2==f(s[0])}
    Fn={(x,)+tuple(sorted((y,z))) for (x,y,z) in F}
    D={(x,)+tuple(sorted((y,z))) for (x,y,z) in trip(dirc[key])}
    S=set(range(-6,7))-{0}
    Dfib={t for t in D if t[1] in S or t[2] in S or -(t[1]+t[2]) in S}
    miss=Dfib-Fn; extra={t for t in Fn if abs(t[0])>10**4}
    print(key,': direct solutions in fibres (|x|<=1e4):',len(Dfib),' recovered by fibration:',len(Dfib&Fn),' missed:',sorted(miss)[:5],
          ' fibration-only solutions with |x|>1e4:',sorted(extra, key=lambda t:abs(t[0]))[-3:])
    ok&=not miss
key='e2 a0=2'
F={s for s in trip(fib[key]) if 2*s[0]**3+3*s[0]*s[1]**2+s[2]**3+s[2]**2+2==0}
Fn={(x,abs(y),z) for (x,y,z) in F}
D={(x,abs(y),z) for (x,y,z) in trip(dirc[key])}
sing={int(c) for c in re.findall(r'\[(-?\d+), "singular"\]', fib[key])}
print('singular fibres x =',sorted(sing),'(genus 0: excluded from the comparison)')
Dfib={t for t in D if 1<=abs(t[0])<=15 and t[0] not in sing}
miss=Dfib-Fn; extra={t for t in Fn if abs(t[2])>2*10**4}
print(key,': direct solutions with |x|<=15 (|z|<=2e4):',len(Dfib),' recovered:',len(Dfib&Fn),' missed:',sorted(miss)[:5],' fibration-only with |z|>2e4:',sorted(extra)[:3])
ok&=not miss
print('FIBRATION VALIDATION', 'OK' if ok else 'INCOMPLETE')
