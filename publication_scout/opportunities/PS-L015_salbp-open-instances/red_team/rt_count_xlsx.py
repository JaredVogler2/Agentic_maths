#!/usr/bin/env python3
"""Red team: recount LB<UB rows in the four 2013 'Details' xlsx files by raw XML parsing (zipfile, no openpyxl).
Columns located by header text '<Lower bound on the number of stations>' / '<Upper bound ...>' on every sheet."""
import glob, re, zipfile, xml.etree.ElementTree as ET
M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
tot = 0
for f in sorted(glob.glob('../work/data/Details*.xlsx')):
    z = zipfile.ZipFile(f)
    ss = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml')).findall(M + 'si')]
    sheets = sorted(n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml', n))
    for sn in sheets:
        rows = []
        for row in ET.fromstring(z.read(sn)).iter(M + 'row'):
            vals = {}
            for c in row.findall(M + 'c'):
                v = c.find(M + 'v')
                if v is None: continue
                vals[re.match(r'[A-Z]+', c.get('r')).group(0)] = ss[int(v.text)] if c.get('t') == 's' else v.text
            rows.append(vals)
        lbc = ubc = None
        for r in rows[:5]:
            for k, v in r.items():
                if 'Lower bound on the number' in str(v): lbc = k
                if 'Upper bound on the number' in str(v): ubc = k
        if lbc is None: print(f, sn, 'no LB/UB header'); continue
        data = [r for r in rows if any(str(v).strip().startswith('instance_') for v in r.values())]
        opn = sum(1 for r in data if int(float(r[lbc])) < int(float(r[ubc])))
        tot += len(data)
        print(f"{f.split('/')[-1]} [{sn}]: rows {len(data)}, LB<UB {opn}")
print("total instance rows checked", tot)
