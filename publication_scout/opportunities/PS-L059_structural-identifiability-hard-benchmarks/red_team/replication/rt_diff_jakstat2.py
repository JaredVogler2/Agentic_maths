#!/usr/bin/env python3
"""Red-team independent replication of F02 (written without reading work/A3_transcription_audit/diff_models.py).

Parses StrikeGoldd/z_create_JAKSTAT2.m and StructuralIdentifiability/JAKSTAT2.jl directly from a fresh clone of
Benchmarking_files (path given as argv[1]), maps the STRIKE-GOLDD names to x1..x25 / t1..t27 / u1..u5 by vector
position, and compares each RHS and output exactly (sympy, rationals). nuc and cyt are kept as symbols in the
STRIKE-GOLDD text, and the SI.jl literals (1/4) and (2/5) are mapped to nuc and cyt, so a numeric constant
difference does not show up as a structural difference. Also checks internal flux consistency of each text.
"""
import re, sys
import sympy as sp

root = sys.argv[1]
m = open(f"{root}/StrikeGoldd/z_create_JAKSTAT2.m").read()
jl = open(f"{root}/StructuralIdentifiability/JAKSTAT2.jl").read()

def strip_m_comments(s):
    return "\n".join(l.split('%')[0] for l in s.splitlines())
ms = strip_m_comments(m)

def bracket(name):
    i = ms.index(name + " = [") if name + " = [" in ms else ms.index(name + "    = [")
    j = ms.index("[", i); depth = 0
    for k in range(j, len(ms)):
        if ms[k] == '[': depth += 1
        elif ms[k] == ']':
            depth -= 1
            if depth == 0: return ms[j+1:k]
xs = re.findall(r"[A-Za-z_0-9]+", bracket("x"))
ps = re.findall(r"[A-Za-z_0-9]+", bracket("p"))
us = re.findall(r"[A-Za-z_0-9]+", bracket("u"))
assert len(xs) == 25 and len(ps) == 27 and len(us) == 5, (len(xs), len(ps), len(us))
nuc, cyt = sp.symbols('nuc cyt')
loc = {n: sp.Symbol(f"x{i+1}") for i, n in enumerate(xs)}
loc.update({n: sp.Symbol(f"t{i+1}") for i, n in enumerate(ps)})
loc.update({n: sp.Symbol(f"u{i+1}") for i, n in enumerate(us)})
loc.update({'nuc': nuc, 'cyt': cyt})

def m_rows(name):
    body = bracket(name)
    rows = [r.strip() for r in re.split(r";\s*\n", body) if r.strip()]
    out = []
    for r in rows:
        r = r.rstrip(';').strip().replace('^', '**')
        out.append(sp.sympify(r, locals=loc, rational=True))
    return out
fM = m_rows("f"); hM = m_rows("h")
assert len(fM) == 25 and len(hM) == 14, (len(fM), len(hM))

# SI.jl
body = jl[jl.index("@ODEmodel(") + len("@ODEmodel("): jl.rindex(")\n\n@time")]
lines = [l.strip().rstrip(',') for l in body.splitlines() if l.strip()]
fS = {}; hS = {}
for l in lines:
    lhs, rhs = l.split('=', 1)
    lhs = lhs.strip(); rhs = rhs.strip()
    rhs = re.sub(r"\b([xu]\d+)\(t\)", r"\1", rhs)
    rhs = rhs.replace('(1/4)', 'nuc').replace('(2/5)', 'cyt').replace('^', '**')
    e = sp.sympify(rhs, locals={'nuc': nuc, 'cyt': cyt}, rational=True)
    mm = re.match(r"x(\d+)'\(t\)", lhs)
    if mm: fS[int(mm.group(1))] = e
    else: hS[int(re.match(r"y(\d+)\(t\)", lhs).group(1))] = e
assert len(fS) == 25 and len(hS) == 14
n_checked = 0
print("== state equations (STRIKE-GOLDD vs SI.jl), nuc/cyt symbolic ==")
nstruct = 0
for i in range(25):
    d = sp.simplify(sp.together(fM[i] - fS[i+1])); n_checked += 1
    if d != 0:
        d14 = sp.simplify(d.subs(nuc, sp.Rational(1, 4)))
        kind = "numeric-constant only?" if d14 == 0 else "STRUCTURAL"
        if d14 != 0: nstruct += 1
        print(f"x{i+1}': differs [{kind}] diff = {sp.factor(d)}")
print("== outputs: match each SI.jl output to STRIKE-GOLDD outputs (any order) ==")
matched = set(); unmatched = []
for j in range(1, 15):
    hit = [k for k in range(14) if sp.simplify(hS[j] - hM[k]) == 0]
    n_checked += 1
    if hit: matched.update(hit); print(f"y{j}: equals h{hit[0]+1}")
    else: unmatched.append(j); print(f"y{j}: NO MATCH: {hS[j]}")
print("STRIKE-GOLDD outputs with no SI.jl counterpart:", [f"h{k+1}: {hM[k]}" for k in range(14) if k not in matched])
print(f"structural RHS differences: {nstruct}; unmatched SI.jl outputs: {len(unmatched)}")
# internal flux consistency: transfer terms x9 <-> x10 must cancel up to the export/import terms
for name, f9, f10 in (("STRIKE-GOLDD", fM[8], fM[9]), ("SI.jl", fS[9], fS[10])):
    s = sp.simplify(f9 + f10 - (f9 + f10).subs({sp.Symbol('t21'): 0, sp.Symbol('t22'): 0}))
    print(f"{name}: x9'+x10' activation terms cancel? {s == 0}")
    n_checked += 1
for name, F in (("STRIKE-GOLDD", fM), ("SI.jl", [fS[i] for i in range(1, 26)])):
    tot = sp.simplify(sum(F[1:5]) + F[0])  # sum x1..x5 should be conserved apart from Epo-independent terms
    print(f"{name}: d/dt(x1+..+x5) = {sp.factor(tot)}")
    n_checked += 1
print(f"objects checked: {n_checked}")
