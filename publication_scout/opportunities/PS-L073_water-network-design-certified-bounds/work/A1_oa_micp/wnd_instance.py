"""Parse MINLPLib waternd_*.gms (Bragalli et al. 2012 water network design, CC-BY 4.0) into a plain instance.

Model as written in MINLPLib (read from the .gms, not assumed):
  SignPower(q_a, 1.852) - K_a * (1.27323954473516 * A_a)**2.435 * (h_i - h_j) = 0
  i.e. h_i - h_j = R_a * q_a |q_a|^0.852 with R_a = 1 / (K_a * D_a^4.87), D_a^2 = (4/pi) A_a,
  A_a = sum_p Area_p b_ap, sum_p b_ap = 1, |q_a| <= v_a * A_a,
  junction j: sum_out q - sum_in q = c_j (c_j = -demand_j), head bounds from .lo/.up/.fx,
  objective = sum_ap cost_ap b_ap.
"""
import re

FOURPI = 1.27323954473516  # literal used in the MINLPLib files


def _equations(text):
    body = text.split('Equations', 1)[1]
    body = body.split(';', 1)[1]  # skip declaration list
    eqs = {}
    for m in re.finditer(r'(e\d+)\.\.(.*?);', body, re.S):
        eqs[m.group(1)] = re.sub(r'\s+', '', m.group(2))
    return eqs


def _lin(expr):
    """Parse a linear expression 'a*x1 - b*b2 + x3' into {var: coef}."""
    out = {}
    for sgn, coef, var in re.findall(r'([+-]?)(\d*\.?\d*(?:[eE][+-]?\d+)?)\*?([xb]\d+)', expr):
        c = float(coef) if coef not in ('', '.') else 1.0
        if sgn == '-':
            c = -c
        out[var] = out.get(var, 0.0) + c
    return out


def parse(path):
    text = open(path).read()
    eqs = _equations(text)
    arcs = []          # dicts: q, A, i, j, K
    area_def = {}      # A var -> list of (b var, area)
    vel = {}           # q var -> v
    cons = []          # (dict, rhs)
    obj = None
    velpairs = []
    for name, e in eqs.items():
        lhs, rel, rhs = re.split(r'(=E=|=L=|=G=)', e)
        if 'SignPower' in lhs:
            m = re.match(r'SignPower\((x\d+),1\.852\)-([\d.eE+-]+)\*\(1\.27323954473516\*(x\d+)\)\*\*2\.435\*\((x\d+)-(x\d+)\)$', lhs)
            assert m, lhs
            arcs.append(dict(q=m.group(1), K=float(m.group(2)), A=m.group(3), i=m.group(4), j=m.group(5)))
            continue
        d = _lin(lhs)
        if 'objvar' in lhs:
            obj = {k: -v for k, v in d.items()}
            continue
        bs = [k for k in d if k[0] == 'b']
        xs = [k for k in d if k[0] == 'x']
        if bs and len(xs) == 1 and rel == '=E=':
            area_def[xs[0]] = [(b, -d[b]) for b in bs]
        elif bs and not xs:
            pass  # sum b = 1
        elif rel in ('=L=', '=G=') and len(xs) == 2:
            velpairs.append(d)  # q -/+ v*A, resolved after arcs are known
        elif rel == '=E=' and not bs:
            cons.append((d, float(rhs)))
        else:
            raise ValueError((name, e))
    avars = {a['A'] for a in arcs}
    for d in velpairs:
        a_var = [k for k in d if k in avars]
        assert len(a_var) == 1, d
        q_var = [k for k in d if k not in avars][0]
        assert abs(d[q_var]) == 1.0
        v = abs(d[a_var[0]])
        assert vel.get(q_var, v) == v
        vel[q_var] = v
    lo, up = {}, {}
    for v, kind, val in re.findall(r'(x\d+)\.(lo|up|fx)\s*=\s*([-\d.eE+]+)', text):
        if kind in ('lo', 'fx'):
            lo[v] = float(val)
        if kind in ('up', 'fx'):
            up[v] = float(val)
    qvars = {a['q'] for a in arcs}
    nodes = sorted({a['i'] for a in arcs} | {a['j'] for a in arcs}, key=lambda s: int(s[1:]))
    # junction equations: map to node by incidence
    inc = {n: {} for n in nodes}
    for a in arcs:
        inc[a['i']][a['q']] = 1.0
        inc[a['j']][a['q']] = -1.0
    junc = {}
    for d, rhs in cons:
        assert set(d) <= qvars, d
        match = [n for n in nodes if inc[n] == d]
        assert len(match) == 1, (d, match)
        junc[match[0]] = rhs
    reservoirs = [n for n in nodes if n not in junc]
    for s in reservoirs:
        assert lo.get(s) == up.get(s), ('reservoir head not fixed', s, lo.get(s), up.get(s))
    inst = dict(name=path.split('/')[-1].replace('.gms', ''), nodes=nodes, junc=junc,
                reservoirs={s: lo[s] for s in reservoirs},
                hlo={n: lo.get(n, -1e9) for n in junc}, hup={n: up.get(n, 1e9) for n in junc},
                arcs=[])
    for a in arcs:
        opts = area_def[a['A']]
        inst['arcs'].append(dict(i=a['i'], j=a['j'], K=a['K'], v=vel[a['q']],
                                 options=[dict(b=b, area=ar, cost=obj[b]) for b, ar in opts]))
    return inst


if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]:
        I = parse(p)
        print(I['name'], 'nodes', len(I['nodes']), 'junctions', len(I['junc']), 'reservoirs', I['reservoirs'],
              'arcs', len(I['arcs']), 'options/arc', sorted({len(a['options']) for a in I['arcs']}),
              'total demand', round(-sum(I['junc'].values()), 6))
