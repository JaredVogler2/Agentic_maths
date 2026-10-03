#!/usr/bin/env python3
"""Negative controls + boundary probes for reconstruct_check.py (PS-L055 C8, 2026-10-03)."""
import random
from reconstruct_check import build, check, plan_inequalities, K, Z_PAIRS, W_PAIRS, TRIPLES

random.seed(20261003)
res = []
def rec(name, expect_fail, ok, why):
    status = 'as expected' if (ok != expect_fail) else 'UNEXPECTED'
    res.append(status)
    print(f'{name}: checker {"PASS" if ok else "FAIL"} ({why}) -> {status}')

for t in (5, 7, 11, 25, 49, 97):
    objs, lo, hi = build(t)
    ok, why = check(t, objs); rec(f'baseline t={t}', False, ok, why)
    # drop each of a sample of classes (every class for t<=7)
    idxs = range(len(objs)) if t <= 7 else random.sample(range(len(objs)), 25)
    nd = 0
    for i in idxs:
        ok, _ = check(t, objs[:i] + objs[i+1:])
        if ok: rec(f'drop class {i} t={t}', True, ok, 'still passes'); break
        nd += 1
    print(f'  drop-one control t={t}: {nd}/{len(idxs)} drops correctly rejected')
    # perturb a residue: shift one point of one class by +1 / shift whole class by +1
    for _ in range(10):
        i = random.randrange(len(objs)); tag, cs, pts = objs[i]
        q = [p + 1 for p in pts]
        ok, why = check(t, objs[:i] + [(tag, cs, q)] + objs[i+1:])
        if ok: rec(f'shift class t={t}', True, ok, why)
    print(f'  shift-residue control t={t}: 10 perturbations tested')
    # swap residues of two classes with different moduli
    i, j = random.sample(range(len(objs)), 2)
    a, b = objs[i], objs[j]
    m_a = sorted(a[2])[1]-sorted(a[2])[0]; m_b = sorted(b[2])[1]-sorted(b[2])[0]
    na = (a[0], a[1], [min(b[2]) + k*m_a for k in range(len(a[2]))])
    ok, why = check(t, objs[:i] + [na] + objs[i+1:]); rec(f'residue swap t={t}', True, ok, why)

# t not coprime to 6, and below threshold
for t in (1, 3, 9, 15, 21, 27, 4, 6, 8, 10, 12):
    try:
        objs, lo, hi = build(t)
        ok, why = check(t, objs)
    except Exception as ex:
        ok, why = False, f'exception {type(ex).__name__}: {ex}'
    expect_fail = not (t % 2 and t % 3 and t >= 5)
    if t == 1:
        print(f'boundary probe t=1 (outside claim): checker {"PASS" if ok else "FAIL"} ({why})')
        continue
    rec(f'non-admissible t={t}', expect_fail, ok, why)

# plan perturbation: treat W-block (9,27) as Z-type (violates 2Y-X>=K+1 by one) -> must fail
import reconstruct_check as rc
bad, _ = plan_inequalities(Z=Z_PAIRS + W_PAIRS, W=[])
print('plan with (9,27) as Z-type, inequality failures:', bad)
for t in (5, 7, 11, 13):
    objs, _, _ = build(t, Z=Z_PAIRS + W_PAIRS, W=[])
    ok, why = check(t, objs); rec(f'(9,27) as Z-type t={t}', True, ok, why)
# plan perturbation: absorber at X=15 would need blocks 15,16 (16 used) -> overlap
for t in (5, 7):
    objs, _, _ = build(t, X=13)
    ok, why = check(t, objs); rec(f'absorber X=13 t={t}', True, ok, why)
print('summary:', res.count('as expected'), 'as expected,', res.count('UNEXPECTED'), 'unexpected')
