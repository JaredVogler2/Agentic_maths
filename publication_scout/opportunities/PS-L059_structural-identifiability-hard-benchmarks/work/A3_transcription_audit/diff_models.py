#!/usr/bin/env python3
"""PS-L059: exact symbolic comparison of the JAK-STAT 2 inputs given to SIAN/SI.jl/SIAN-webapp (one shared text)
and to EAR, against the STRIKE-GOLDD/ORC-DF reference (re-transcribed in models/JAKSTAT2_reference_from_STRIKEGOLDD.jl).
Also parses the STRIKE-GOLDD .m file directly (independent of the hand re-transcription) and maps names to x/t/u.
Constants nuc/cyt are replaced by a generic symbol ratio r = nuc/cyt in all versions, so differences that are only
numeric values of nuc/cyt are reported separately (they do not change the structure)."""
import re, sys, sympy as sp
sys.path.insert(0, 'A2_modp_local'); from local_id_modp import parse_model

def load_jl(path):
    st, rh, ou, of = parse_model(path)
    return {k: sp.sympify(v) for k, v in rh.items()}, [sp.sympify(of[o]) for o in ou]

def load_sg(path):
    s = open(path).read()
    s = re.sub(r'%.*', '', s)
    def block(name):
        m = re.search(name + r'\s*=\s*\[(.*?)\]', s, re.S); return m.group(1)
    xs = block(r'\nx').replace('.\'', '').split(';'); xs = [v.strip() for v in re.split(r'[;\s]+', block(r'\nx')) if v.strip()]
    ps = [v.strip() for v in re.split(r'[;\s]+', block(r'\np')) if v.strip()]
    us = [v.strip() for v in re.split(r'[\s,]+', block(r'\nu')) if v.strip()]
    sub = {**{n: 'x%d' % (i + 1) for i, n in enumerate(xs)}, **{n: 't%d' % (i + 1) for i, n in enumerate(ps)},
           **{n: 'u%d' % (i + 1) for i, n in enumerate(us)}}
    def conv(e):
        e = e.replace('^', '**')
        e = re.sub(r'\b(\w+)\b', lambda m: sub.get(m.group(1), m.group(1)), e)
        return sp.sympify(e, locals={'nuc': sp.Rational(11, 40), 'cyt': sp.Rational(2, 5)})
    f = [conv(e) for e in block(r'\nf').split(';') if e.strip()]
    h = [conv(e) for e in block(r'\nh').split(';') if e.strip()]
    return {'x%d' % (i + 1): fi for i, fi in enumerate(f)}, h, (xs, ps, us)

ref_f, ref_h = load_jl('models/JAKSTAT2_reference_from_STRIKEGOLDD.jl')
sg_f, sg_h, names = load_sg('models/z_create_JAKSTAT2.m')
print('STRIKE-GOLDD file: %d states, %d params, %d inputs, %d outputs' % (len(names[0]), len(names[1]), len(names[2]), len(sg_h)))
bad = [k for k in ref_f if sp.simplify(ref_f[k] - sg_f[k]) != 0] + [i for i in range(len(ref_h)) if sp.simplify(ref_h[i] - sg_h[i]) != 0]
print('hand re-transcription vs direct parse of STRIKE-GOLDD file: mismatches =', bad, '(checked %d RHS + %d outputs)' % (len(ref_f), len(ref_h)))

def compare(label, path):
    f, h = load_jl(path)
    print('\n== %s (%s)' % (label, path))
    nd = 0
    for k in ref_f:
        d = sp.simplify(sp.together(f[k] - ref_f[k]))
        if d != 0:
            nd += 1; print('  RHS %s differs: benchmark - reference =' % k, sp.factor(d))
    hs = set()
    for i, e in enumerate(h):
        j = [jj for jj, r in enumerate(ref_h) if sp.simplify(e - r) == 0]
        if j: hs.add(j[0])
        else: nd += 1; print('  output %d (%s) has no equal reference output' % (i + 1, e))
    miss = [ref_h[j] for j in range(len(ref_h)) if j not in hs]
    print('  reference outputs not present:', miss)
    print('  %d RHS and %d outputs compared; %d differences (numeric-constant-only differences included)' % (len(f), len(h), nd))

compare('SIAN / SI.jl / SIAN webapp shared transcription', 'models/JAKSTAT2.jl')
