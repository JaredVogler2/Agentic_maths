#!/usr/bin/env python3
"""Extract every hole-free CERT from solver logs, keep those with <= MAXTWO two-hit classes (after checking),
dedupe (up to reflection), write each to OUTDIR/irdcs_n<N>_t<T>_<hash>.json, and run BOTH verifiers
(verifiers/p04_verify.py --min-hits 2 and the C verifier verifiers/p04_verify --min-hits 2); also run them with
--min-hits 3 and report (a cover with 0 two-hit classes would be an H=3 candidate; those go to CANDDIR).
Usage: save_certs.py MAXTWO OUTDIR CANDDIR LOG..."""
import hashlib, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from postproc import check
from extend import extension

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

def canon(n, cls):
    a = sorted(((x - 1) % m + 1, m) for x, m in cls)
    b = sorted(((n + 1 - x - 1) % m + 1, m) for x, m in a)  # reflection x -> n+1-x
    return min(a, b)

def verify(path, H):
    py = subprocess.run([sys.executable, os.path.join(ROOT, "verifiers/p04_verify.py"), "--min-hits", str(H), path],
                        capture_output=True, text=True)
    c = subprocess.run([os.path.join(ROOT, "verifiers/p04_verify"), "--min-hits", str(H), path], capture_output=True, text=True)
    return py.returncode == 0, c.returncode == 0

def main():
    maxtwo, outdir, canddir = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    seen = set()
    for fn in sys.argv[4:]:
        for line in open(fn):
            if "CERT" not in line:
                continue
            d = json.loads(line.split("CERT", 1)[1])
            if d.get("holes"):
                continue
            n, cls = d["n"], [[(a - 1) % m + 1, m] for a, m in d["classes"]]
            hits = check(n, cls)
            if hits is None:
                print("INVALID", fn, line[:60]); continue
            u, v, _, _, _ = extension(n, cls, 1)
            variants = [(n, cls, hits)]
            if (u, v) != (1, n):   # also keep the maximal extension, shifted to [1, v-u+1]
                N2 = v - u + 1
                cls2 = [[(a - u) % m + 1, m] for a, m in cls]
                variants.append((N2, cls2, check(N2, cls2)))
            for n, cls, hits in variants:
                save_one(n, cls, hits, maxtwo, outdir, canddir, seen)

def save_one(n, cls, hits, maxtwo, outdir, canddir, seen):
    if True:
        if True:
            t = sum(1 for k in hits if k == 2)
            if t > maxtwo:
                return
            key = (n, tuple(canon(n, cls)))
            if key in seen:
                return
            seen.add(key)
            h = hashlib.sha256(json.dumps(key).encode()).hexdigest()[:10]
            target = canddir if t == 0 else outdir
            os.makedirs(target, exist_ok=True)
            path = os.path.join(target, f"irdcs_n{n}_t{t}_{h}.json")
            json.dump({"n": n, "classes": sorted(cls, key=lambda c: c[1])}, open(path, "w"))
            ok2 = verify(path, 2); ok3 = verify(path, 3)
            print(f"n={n} two_hit={t} file={os.path.relpath(path, ROOT)} verify_H2(py,c)={ok2} verify_H3(py,c)={ok3}")

if __name__ == "__main__":
    main()
