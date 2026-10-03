"""Upper-bound certificate: 'no Clar cover with >= K hexagons' as CNF, refuted by CaDiCaL with a DRAT proof that is
checked by drat-trim (both built from source, tools/VERSIONS.txt). Usage as a module: sat_upper(adj, K, stem).
Returns dict with status ('UNSAT_VERIFIED', 'SAT', 'UNSAT_PROOF_FAILED', 'TIMEOUT'), times and sizes.
The proof file is deleted after a successful check unless keep=True (sizes can be GBs); its sha256 is recorded."""
import os, subprocess, time, hashlib
from clar_tools import sat_cnf
TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def sat_upper(adj, K, stem, timeout=3600, keep=False):
    cnf = stem + '.cnf'; prf = stem + '.drat'
    nv, nc = sat_cnf(adj, K, cnf)
    t = time.time()
    try:
        r = subprocess.run([TOOLS + '/cadical', '-q', '--binary=false', cnf, prf], capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        for p in (prf,):
            if os.path.exists(p): os.remove(p)
        return {'status': 'TIMEOUT', 'K': K, 'cnf_vars': nv, 'cnf_clauses': nc, 'sat_sec': timeout}
    tsat = time.time() - t
    if r.returncode == 10:
        os.remove(prf)
        return {'status': 'SAT', 'K': K, 'cnf_vars': nv, 'cnf_clauses': nc, 'sat_sec': round(tsat, 1)}
    assert r.returncode == 20, r.stdout + r.stderr
    psize = os.path.getsize(prf)
    t = time.time()
    d = subprocess.run([TOOLS + '/drat-trim', cnf, prf, '-t', str(max(20000, 20 * timeout))], capture_output=True, text=True)
    tchk = time.time() - t
    ok = 's VERIFIED' in d.stdout
    rec = {'status': 'UNSAT_VERIFIED' if ok else 'UNSAT_PROOF_FAILED', 'K': K, 'cnf_vars': nv, 'cnf_clauses': nc,
           'sat_sec': round(tsat, 1), 'drat_bytes': psize, 'drat_sha256': sha256(prf), 'cnf_sha256': sha256(cnf),
           'check_sec': round(tchk, 1), 'drat_trim_tail': [l for l in d.stdout.splitlines() if l.startswith('s ')]}
    if not keep: os.remove(prf)
    os.remove(cnf) if not keep else None
    return rec
