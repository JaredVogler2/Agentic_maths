#!/usr/bin/env python3
"""Driver for the red-team local identifiability replication. Parses the benchmark source files directly
(fresh clone path argv[1]) with a parser written for this red team. Prints per-model rank and the non-identifiable set.
Usage: run_models.py <Benchmarking_files clone> [model ...] [--seeds s1,s2] [--N n]
"""
import re, sys, json, time
import sympy as sp
from rt_localid import local_id


def parse_jl(path, pre=lambda s: s):
    txt = open(path).read()
    body = txt[txt.index("@ODEmodel(") + len("@ODEmodel("):]
    body = body[: body.index("\n)")]
    st, ou = {}, {}
    names = set()
    for l in body.splitlines():
        l = l.strip().rstrip(',')
        if not l:
            continue
        lhs, rhs = l.split('=', 1)
        rhs = re.sub(r"\b([A-Za-z_][A-Za-z_0-9]*)\(t\)", r"\1", rhs).replace('^', '**')
        rhs = pre(rhs)
        mm = re.match(r"\s*([A-Za-z_][A-Za-z_0-9]*)'\(t\)", lhs)
        if mm:
            st[mm.group(1)] = rhs
        else:
            ou[re.match(r"\s*([A-Za-z_][A-Za-z_0-9]*)\(t\)", lhs).group(1)] = rhs
        names |= set(re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*)\(t\)", l))
    allsym = set()
    for r in list(st.values()) + list(ou.values()):
        allsym |= set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9]*\b", r))
    loc = {s: sp.Symbol(s) for s in allsym | names}
    states = [sp.Symbol(s) for s in st]
    inputs = sorted([sp.Symbol(s) for s in names if s not in st and s not in ou], key=str)
    params = sorted([sp.Symbol(s) for s in allsym if s not in st and s not in ou and s not in names], key=str)
    f = [sp.sympify(st[s], locals=loc, rational=True) for s in st]
    h = [sp.sympify(ou[o], locals=loc, rational=True) for o in ou]
    return states, params, inputs, f, h


def parse_m(path, consts):
    ms = "\n".join(l.split('%')[0] for l in open(path).read().splitlines())
    def bracket(name):
        i = re.search(r"\b" + name + r"\s*=\s*\[", ms).end() - 1
        depth = 0
        for k in range(i, len(ms)):
            if ms[k] == '[': depth += 1
            elif ms[k] == ']':
                depth -= 1
                if depth == 0: return ms[i + 1:k]
    xs = re.findall(r"[A-Za-z_0-9]+", bracket("x"))
    ps = re.findall(r"[A-Za-z_0-9]+", bracket("p"))
    us = re.findall(r"[A-Za-z_0-9]+", bracket("u"))
    loc = {n: sp.Symbol(n) for n in xs + ps + us}
    loc.update({k: sp.nsimplify(v) for k, v in consts.items()})
    def rows(name):
        return [sp.sympify(r.strip().rstrip(';').replace('^', '**'), locals=loc, rational=True)
                for r in re.split(r";\s*\n", bracket(name)) if r.strip().rstrip(';').strip()]
    return ([loc[n] for n in xs], [loc[n] for n in ps], [loc[n] for n in us], rows("f"), rows("h"))



if __name__ == '__main__':
    root = sys.argv[1]
    args = sys.argv[2:]
    seeds = [1, 2]; N = 60
    if '--seeds' in args:
        seeds = [int(s) for s in args[args.index('--seeds') + 1].split(',')]
    if '--N' in args:
        N = int(args[args.index('--N') + 1])
    which = [a for a in args if not a.startswith('--') and not a.replace(',', '').isdigit()]
    PRIMES = [16777213, 16777199, 16777183]  # largest primes below 2^24


    MODELS = {
        'JAKSTAT2_reference_m': lambda: parse_m(f"{root}/StrikeGoldd/z_create_JAKSTAT2.m", {'nuc': '11/40', 'cyt': '2/5'}),
        'JAKSTAT2_SIjl': lambda: parse_jl(f"{root}/StructuralIdentifiability/JAKSTAT2.jl"),
        'NFKB1_SIjl': lambda: parse_jl(f"{root}/StructuralIdentifiability/NFKB1.jl"),
        'PK2_SIjl': lambda: parse_jl(f"{root}/StructuralIdentifiability/PK2.jl"),
        'PK2_strikegoldd_m': lambda: parse_m(f"{root}/StrikeGoldd/z_create_PK_2.m", {}),
        # negative control: NFkB1 with the c4 term replaced by c4*c5 (adds a symmetry c4 -> L c4, c5 fixed? no: makes c4,c5 entangled)
    }

    if not which:
        which = list(MODELS)
    results = {}
    for name in which:
        states, params, inputs, f, h = MODELS[name]()
        # a parameter that appears nowhere in f, h is trivially non-identifiable; keep it so the test must detect it
        print(f"== {name}: {len(states)} states, {len(params)} params, {len(inputs)} inputs, {len(h)} outputs, N={N}", flush=True)
        vs = []
        for s in seeds:
            p = PRIMES[(s - 1) % len(PRIMES)]
            t0 = time.time()
            full, m, verdict = local_id(states, params, inputs, f, h, p, N, seed=s, const_inputs=('--const-inputs' in args))
            nonid = sorted(k for k, v in verdict.items() if not v)
            print(f"  seed {s} p {p}: rank {full}/{m}; non-identifiable ({len(nonid)}): {nonid}; params checked {len(verdict)}; {time.time()-t0:.1f}s", flush=True)
            vs.append({'seed': s, 'p': p, 'rank': full, 'unknowns': m, 'nonid': nonid, 'n_params': len(verdict)})
        results[name] = vs
    out = f"rt_localid_N{N}{'_constu' if '--const-inputs' in args else ''}_" + "_".join(which) + ".json"
    json.dump(results, open(out, 'w'), indent=1)
    print("wrote", out)
