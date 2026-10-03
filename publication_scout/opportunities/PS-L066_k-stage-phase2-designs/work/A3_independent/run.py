"""A3 driver: runs a3search (float candidate generator) and decides everything exactly.

usage: python3 run.py [points.json] [results.jsonl] [timelimit_s]
Resumable: points already present (same key) in results.jsonl are skipped.
"""
import json, subprocess, sys, os, time
from fractions import Fraction
from exact import parse_design, fmt_design, in_class_C, evaluate, feasible

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, 'a3search')


def run_c(K, p0, p1, a, b, mode, Ntop, seed, tl):
    seedarg = 'inf' if seed is None else repr(seed)
    out = subprocess.run([BIN, str(K), p0, p1, a, b, mode, str(Ntop), seedarg, str(tl)],
                         capture_output=True, text=True, check=True).stdout
    cands, end = [], None
    for line in out.splitlines():
        if line.startswith('CAND'):
            _, en, des, al, pw = line.split()
            cands.append(des)
        elif line.startswith('END'):
            end = dict(kv.split('=') for kv in line.split()[1:])
    assert end is not None, out
    return cands, end


def decide(cands, pt):
    """exact decision over the candidate list: returns (best EN Fraction, list of designs, #checked, #exactly feasible)."""
    best, bestd, nfeas = None, [], 0
    for s in cands:
        d = parse_design(s)
        assert in_class_C(d), s
        ev = evaluate(d, pt['p0'], pt['p1'])
        if not feasible(ev, pt['alpha'], pt['beta']):
            continue
        nfeas += 1
        if best is None or ev['EN'] < best:
            best, bestd = ev['EN'], [(s, ev)]
        elif ev['EN'] == best:
            bestd.append((s, ev))
    return best, bestd, len(cands), nfeas


def key(pt):
    return f"{pt['K']}|{pt['p0']}|{pt['p1']}|{pt['alpha']}|{pt['beta']}|{pt['type']}"


def solve(pt, tl):
    K = pt['K']
    pub = parse_design(pt['design'])
    evp = evaluate(pub, pt['p0'], pt['p1'])
    pub_feas = feasible(evp, pt['alpha'], pt['beta']) and in_class_C(pub)
    pubN = pub[-1][1]
    rec = dict(key=key(pt), K=K, p0=pt['p0'], p1=pt['p1'], alpha=pt['alpha'], beta=pt['beta'], type=pt['type'],
               pub_design=pt['design'], pub_feasible_exact=pub_feas, pub_EN_exact=str(evp['EN']),
               pub_alpha=float(evp['alpha']), pub_power=float(evp['power']))
    t0 = time.time()
    seed = float(evp['EN']) + 1e-12 if pub_feas else None
    if pt['type'] == 'optimal':
        Nmax = pt.get('Nmax', pubN + 25)
        cands, end = run_c(K, pt['p0'], pt['p1'], pt['alpha'], pt['beta'], 'opt', Nmax, seed, tl)
        best, bestd, nc, nf = decide(cands, pt)
        rec.update(Nmax_searched=Nmax, c_status=end['status'], nodes=int(end['nodes']), n_cands=nc, n_cands_exact_feasible=nf)
    else:
        infeasible_N = []
        N = K
        total_nodes = 0
        while True:
            s = seed if (N == pubN) else None
            cands, end = run_c(K, pt['p0'], pt['p1'], pt['alpha'], pt['beta'], 'mm', N, s, tl)
            total_nodes += int(end['nodes'])
            if end['status'] != 'complete':
                break
            best, bestd, nc, nf = decide(cands, pt)
            if best is not None:
                break
            infeasible_N.append((N, nc))
            N += 1
            if N > 300:
                raise RuntimeError('no feasible N')
        rec.update(c_status=end['status'], nodes=total_nodes, n_cands=nc, n_cands_exact_feasible=nf,
                   N_proved_infeasible=f"{infeasible_N[0][0]}..{infeasible_N[-1][0]}" if infeasible_N else '',
                   infeasible_with_weak_cands=[x for x in infeasible_N if x[1] > 0])
    rec['secs'] = round(time.time() - t0, 2)
    if rec['c_status'] != 'complete':
        rec['status'] = 'timeout'
        return rec
    rec['status'] = 'certified'
    rec['EN_exact'] = str(best)
    rec['EN'] = float(best)
    rec['designs'] = [s for s, _ in bestd]
    rec['N'] = parse_design(bestd[0][0])[-1][1]
    rec['alpha_exact'] = [str(ev['alpha']) for _, ev in bestd]
    rec['power_exact'] = [str(ev['power']) for _, ev in bestd]
    rec['alpha_float'] = [float(ev['alpha']) for _, ev in bestd]
    rec['power_float'] = [float(ev['power']) for _, ev in bestd]
    # comparison with the published design, exact
    if pt['type'] == 'optimal':
        rec['pub_is_optimal'] = pub_feas and evp['EN'] == best
        rec['pub_strictly_beaten'] = evp['EN'] > best
    else:
        rec['pub_is_optimal'] = pub_feas and pubN == rec['N'] and evp['EN'] == best
        rec['pub_strictly_beaten'] = (pubN > rec['N']) or (pubN == rec['N'] and evp['EN'] > best)
    rec['EN_saving'] = float(evp['EN'] - best)
    return rec


def main():
    pts = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'points.json')))
    outf = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'results_A3.jsonl')
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 1800
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            r = json.loads(line)
            if r.get('status') == 'certified':
                done.add(r['key'])
    for pt in pts:
        if key(pt) in done:
            continue
        rec = solve(pt, tl)
        rec['tag'] = pt.get('tag', '')
        with open(outf, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        print(rec['key'], rec['status'], rec.get('designs'), rec.get('EN'), rec['secs'], flush=True)


if __name__ == '__main__':
    main()
