"""Extract the explicit arcs from Daskalov-Wassermann 'The best known (n,r)-arcs in PG(2,13)' (PDF linked from
Ball's table as daskalov13.pdf) and store them as JSON. Text is obtained by zlib-decompressing the PDF streams."""
import re, zlib, json
d = open('data/daskalov_wassermann_best_arcs_PG2_13.pdf', 'rb').read()
out = []
for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', d, flags=re.S):
    try:
        dec = zlib.decompress(m.group(1))
    except Exception:
        continue
    txt = []
    for tm in re.finditer(rb'\[(.*?)\]\s*TJ|\((.*?)\)\s*Tj', dec, flags=re.S):
        if tm.group(1) is not None:
            txt.append(b''.join(re.findall(rb'\(((?:\\.|[^\\)])*)\)', tm.group(1))))
        else:
            txt.append(tm.group(2))
    out.append(b' '.join(txt))
s = b'\n'.join(out).decode('latin-1').replace('\\050', '(').replace('\\051', ')')
arcs = []
for blk in re.finditer(r'A\((\d+) ?[,;] ?(\d+)\)-arc(.*?)Thesecantdistributionofthearcis \S* =\(([\d ;]+)\)', s, flags=re.S):
    n, r = int(blk.group(1)), int(blk.group(2))
    pts = [tuple(int(x) for x in t) for t in re.findall(r'\((\d+) ; (\d+) ; (\d+)\)', blk.group(3))]
    tau = [int(x) for x in blk.group(4).split(';')]
    arcs.append({'n': n, 'r': r, 'points': pts, 'secant_distribution': tau})
json.dump(arcs, open('data/daskalov13_arcs.json', 'w'))
for a in arcs:
    print(a['n'], a['r'], len(a['points']), a['secant_distribution'][:a['r'] + 1])
