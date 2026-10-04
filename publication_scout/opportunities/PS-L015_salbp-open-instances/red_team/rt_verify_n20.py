#!/usr/bin/env python3
"""Red team: verify SALBP-1 optima of ALL 525 Otto n=20 instances with the independent C ideal-DP (ideal_dp.c),
check every DP assignment with an independent Python checker, run negative controls (mutated assignments must be
rejected), and compare against the 2013 xlsx (parsed here directly from the xlsx XML with zipfile, no openpyxl).
Integer arithmetic only. Run from red_team/: gcc -O2 -o ideal_dp ideal_dp.c && python3 rt_verify_n20.py"""
import glob, os, re, subprocess, zipfile, random, json, xml.etree.ElementTree as ET
D = '../work/data/small data set_n=20/small data set_n=20'
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def parse_alb(p):
    txt = open(p).read(); sec = None; n = c = None; t = {}; prec = []
    for ln in txt.splitlines():
        ln = ln.strip()
        if ln.startswith('<'): sec = ln; continue
        if not ln: continue
        if sec == '<number of tasks>': n = int(ln)
        elif sec == '<cycle time>': c = int(ln)
        elif sec == '<task times>': a, b = ln.split(); t[int(a)] = int(b)
        elif sec == '<precedence relations>': a, b = ln.split(','); prec.append((int(a), int(b)))
    return n, c, t, prec

def check(n, c, t, prec, st, m):
    """True iff st (task->station in 1..m) is feasible for SALBP-1 with m stations."""
    if sorted(st) != list(range(1, n + 1)): return False
    if any(not (1 <= st[j] <= m) for j in st): return False
    load = [0] * (m + 1)
    for j in st: load[st[j]] += t[j]
    if max(load) > c: return False
    return all(st[a] <= st[b] for a, b in prec)

def xlsx_rows(path):
    z = zipfile.ZipFile(path)
    ss = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', NS)]
    sh = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    out = {}
    for row in sh.iter('{%s}row' % NS['m']):
        vals = {}
        for cell in row.findall('m:c', NS):
            col = re.match(r'[A-Z]+', cell.get('r')).group(0); v = cell.find('m:v', NS)
            if v is None: continue
            vals[col] = ss[int(v.text)] if cell.get('t') == 's' else v.text
        name = vals.get('B', '').strip()
        if name.startswith('instance_'): out[name] = (vals.get('G'), vals.get('H'), vals.get('I'))
    return out

X = xlsx_rows('../work/data/Details of the small data set (n=20).xlsx')
res = {}; ok = neg_total = neg_rej = 0; random.seed(20261004)
mism = []; openflag = []
for p in sorted(glob.glob(D + '/*.alb')):
    name = os.path.basename(p)[:-4]; n, c, t, prec = parse_alb(p)
    out = subprocess.run(['./ideal_dp', p], capture_output=True, text=True).stdout
    m = int(re.search(r'm=(\d+)', out).group(1)); a = list(map(int, out.split('assign=')[1].split(',')))
    st = {j + 1: a[j] for j in range(n)}
    good = check(n, c, t, prec, st, m); ok += good
    # trivial LB: ceil(sum t / c) must be <= m
    assert -(-sum(t.values()) // c) <= m
    # negative controls: (1) squeeze into m-1 stations by relabelling station m -> m-1;
    # (2) swap stations along a random precedence arc so it is violated (when st differ);
    muts = []
    s1 = dict(st); s1.update({j: m - 1 for j in st if st[j] == m}); muts.append((s1, m - 1))
    arcs = [(a_, b_) for a_, b_ in prec if st[a_] < st[b_]]
    if arcs:
        a_, b_ = random.choice(arcs); s2 = dict(st); s2[a_], s2[b_] = st[b_], st[a_]; muts.append((s2, m))
    s3 = dict(st); s3.pop(1); muts.append((s3, m))           # missing task
    for s, mm in muts:
        if mm >= 1:
            neg_total += 1; neg_rej += (not check(n, c, t, prec, s, mm))
    xo, xl, xu = X[name]; xl, xu = int(float(xl)), int(float(xu))
    if xl != xu: openflag.append((name, xl, xu, m))
    if not (xl <= m <= xu): mism.append((name, xl, xu, m))
    elif xl == xu and m != xl: mism.append((name, xl, xu, m))
    res[name] = m
print(f"instances checked: {len(res)}; DP assignments accepted by independent checker: {ok}/{len(res)}")
print(f"negative controls rejected: {neg_rej}/{neg_total} (note: the 'squeeze' mutant may be feasible only if DP were non-optimal)")
print(f"xlsx rows parsed (zipfile XML): {len(X)}; LB<UB flagged: {len(openflag)} -> {openflag}")
print(f"inconsistencies with xlsx [LB,UB]: {len(mism)} {mism[:10]}")
json.dump(res, open('rt_n20_optima.json', 'w'), indent=0)
