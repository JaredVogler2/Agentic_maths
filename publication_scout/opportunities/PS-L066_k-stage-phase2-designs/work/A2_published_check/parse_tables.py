#!/usr/bin/env python3
"""Transcribe Tables S1 (4-stage) and S2 (5-stage) of the Chen et al. 2026 JCGS
supplement (pdftotext -layout output) into published_designs.json."""
import re, json, os
here = os.path.dirname(os.path.abspath(__file__))
txt = open(os.path.join(here, '../../literature/sources/Chen2026_JCGS_supplement.txt')).read().splitlines()
pat = re.compile(r'(\d+/\s*\d+(?:,\s*\d+/\s*\d+)+)\s+(\d\.\d+)\s+(\d\.\d+)\s+(\d+\.\d+)\s+(\d+/\s*\d+(?:,\s*\d+/\s*\d+)+)\s+(\d\.\d+)\s+(\d\.\d+)\s+(\d+\.\d+)')
out = []
def grab(start, end, K, settings):
    p0 = p1 = None; idx = 0
    for line in txt[start:end]:
        m0 = re.match(r'\s*(0\.\d+)\s+(0\.\d+)\s', line)
        if m0:
            p0, p1 = m0.group(1), m0.group(2); idx = 0
        m = pat.search(line)
        if m and p0:
            al, be = settings[idx]; idx += 1
            for typ, g in (("optimal", 1), ("minimax", 5)):
                out.append(dict(table=f"S{1 if K==4 else 2}", K=K, p0=p0, p1=p1, alpha=al, beta=be, type=typ,
                                design=re.sub(r'\s', '', m.group(g)), t1e_pub=m.group(g+1), power_pub=m.group(g+2), EN_pub=m.group(g+3)))
i1 = next(i for i, l in enumerate(txt) if l.startswith('Table S1:'))
i2 = next(i for i, l in enumerate(txt) if l.startswith('Table S2:'))
i3 = next(i for i, l in enumerate(txt) if l.startswith('S4 '))
grab(i1, i2, 4, [("0.1","0.1"),("0.05","0.2"),("0.05","0.1")])
grab(i2, i3, 5, [("0.1","0.1")])
json.dump(out, open(os.path.join(here, 'published_designs.json'), 'w'), indent=1)
print(len(out), "designs transcribed;", sum(d['K']==4 for d in out), "4-stage,", sum(d['K']==5 for d in out), "5-stage")
