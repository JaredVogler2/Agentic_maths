"""Evaluate one fullerene: validation, symmetry, Clar number with certificates. Appends one JSON line per graph.
Certificate types (column 'cert'):
  LP_EXACT      : witness checked + exact-rational LP dual bound (with {0,1/2}-CG cuts) < C+1, re-checked
  BB_EXACT      : witness checked + branch-and-bound tree, every leaf an exact-rational dual/Farkas certificate,
                  re-checked by check_tree()  (tree stored gzipped in certs/)
  TWO_SOLVERS   : witness checked; CP-SAT and HiGHS both report OPTIMAL with the same value (no checked UB proof)
  ONE_SOLVER    : witness checked; one solver reports OPTIMAL (weak)
  LOWER_ONLY    : witness checked only (value is a certified lower bound)
"""
import json, os, sys, time, gzip
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from goldberg import validate_fullerene, map_automorphisms, canonical_spiral
from clar_tools import check_witness
import subprocess
def cpsat_clar(adj, time_limit):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'cpsat_worker.py')], input=json.dumps({'adj': adj, 'tl': time_limit}),
                       capture_output=True, text=True)
    d = json.loads(r.stdout)
    return d['status'], d['value'], d['H'], d['M'], d['bound']
from clar_mip import mip_clar
import lp_cert, bb_cert

def done_names(path):
    s = set()
    if os.path.exists(path):
        for l in open(path):
            try: s.add(json.loads(l)['name'])
            except Exception: pass
    return s

def evaluate(adj, name, family, params, out_jsonl, mip_tl=300, cpsat_tl=120, cpsat_vmax=400, bb_tl=900, bb_vmax=400,
             aut=True, extra=None):
    t0 = time.time()
    v, np_, nh = validate_fullerene(adj)
    rec = {'name': name, 'family': family, 'params': params, 'v': v, 'n_hex': nh}
    if extra: rec.update(extra)
    if aut: rec['aut_order'] = map_automorphisms(adj)
    if v <= 256: rec['spiral'] = canonical_spiral(adj)
    gdir = os.path.join(HERE, 'graphs'); os.makedirs(gdir, exist_ok=True)
    # solvers
    st, val, bd, sec, H1, M1 = mip_clar(adj, tl=mip_tl, return_solution=True)
    rec['highs'] = {'status': st, 'value': val, 'dual_bound': bd, 'sec': sec}
    wits = []
    if H1 is not None: wits.append((H1, M1))
    if v <= cpsat_vmax:
        st2, val2, H2, M2, bd2 = cpsat_clar(adj, time_limit=cpsat_tl)
        rec['cpsat'] = {'status': st2, 'value': val2, 'bound': bd2}
        if H2 is not None: wits.append((H2, M2))
    best = None
    for H, M in wits:
        k = check_witness(adj, H, M)  # raises if invalid
        if best is None or k > best[0]: best = (k, H, M)
    C = best[0]
    rec['C_lower'] = C
    json.dump({'name': name, 'rotation_system': adj, 'clar_cover_hexagons': best[1],
               'clar_cover_matching': [list(e) for e in best[2]]}, open(os.path.join(gdir, name + '.json'), 'w'))
    # upper bound certificates
    cert, Cu = None, None
    r = lp_cert.certify(adj, C, cand_maxfaces=3)
    rec['lp_root'] = r['lp_float']; rec['lp_ub_exact'] = r['ub_exact']
    if r['ok']:
        chk = lp_cert.check_certificate(adj, r['certificate'])
        assert chk < C + 1
        cert, Cu = 'LP_EXACT', C
        cdir = os.path.join(HERE, 'certs'); os.makedirs(cdir, exist_ok=True)
        with gzip.open(os.path.join(cdir, name + '.lp.json.gz'), 'wt') as f: json.dump({'C': C, **r['certificate']}, f)
    elif v <= bb_vmax and bb_tl > 0:
        bb = bb_cert.BB(adj, C, cand_maxfaces=4, time_limit=bb_tl, local_rounds=3)
        res = bb.run()
        rec['bb'] = {'result': str(res), 'nodes': len(bb.tree), 'root_lp': bb.root_lp}
        if res is True:
            data = bb.export()
            ok, nl, nn = bb_cert.check_tree(adj, json.loads(json.dumps(data)))
            assert ok
            cert, Cu = 'BB_EXACT', C
            cdir = os.path.join(HERE, 'certs'); os.makedirs(cdir, exist_ok=True)
            with gzip.open(os.path.join(cdir, name + '.bb.json.gz'), 'wt') as f: json.dump(data, f)
            rec['bb'].update(leaves=nl)
    if cert is None:
        opt_h = rec['highs']['status'] == 'Optimal' and rec['highs']['value'] == C
        opt_c = rec.get('cpsat', {}).get('status') == 'OPTIMAL' and rec['cpsat']['value'] == C
        if opt_h and opt_c: cert = 'TWO_SOLVERS'
        elif opt_h or opt_c: cert = 'ONE_SOLVER'
        else: cert = 'LOWER_ONLY'
    rec['cert'] = cert; rec['C_upper_certified'] = Cu
    b = Fraction(v - 20, 10)
    rec['bound'] = str(b); rec['deficit'] = str(b - C)  # >0 means C_lower < (v-20)/10
    rec['violates_if_exact'] = Fraction(C) < b
    rec['sec'] = round(time.time() - t0, 1)
    with open(out_jsonl, 'a') as f: f.write(json.dumps(rec) + '\n')
    return rec
