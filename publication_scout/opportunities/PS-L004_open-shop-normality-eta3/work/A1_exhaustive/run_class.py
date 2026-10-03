"""Exhaustive classification of the class C(N, K, num/den) (see enum_screen.c for the definition).

Pipeline:
 1. enum_screen enumerates every canonical instance (one per machine-permutation x job-permutation orbit)
    with Lmax/omax >= num/den, and tries a randomized list-scheduling screen. Lines 'N ... | starts' carry an
    explicit schedule of makespan T = max(Lmax, dmax); lines 'U ...' are unresolved.
 2. Every 'N' certificate is re-checked here in Python by verification/common.check_schedule (definition level).
 3. Every 'U' instance is decided by the exact CP-SAT oracle (verification/oracle_cpsat.py), 2 worker processes.
 4. Output: <tag>.screen.txt.gz (all screen lines), <tag>.exact.jsonl (CP-SAT verdicts + schedules),
    <tag>.summary.json (counts, max abnormal ratio, all abnormal instances sorted by ratio, runtimes, sha256s).
Usage: [NPROC=2] python3 run_class.py N K num den [tries=60] [seed=1] [sample=1]
(sample=k: the Python re-check sees every k-th screen certificate; enum_screen checks all of them itself)
"""
import gzip, hashlib, json, os, subprocess, sys, time
from fractions import Fraction
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
from common import parse, fmt, lmax, omax, dmax, target, check_schedule  # noqa: E402

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def exact(line):
    from oracle_cpsat import normal
    inst = parse(line)
    t0 = time.time(); r, st = normal(inst, time_limit=600.0, workers=1)
    if r is True: assert check_schedule(inst, st, target(inst))
    return {"inst": line, "normal": r, "lmax": lmax(inst), "omax": omax(inst), "dmax": dmax(inst),
            "starts": None if st is None else [[i, j, s] for (i, j), s in sorted(st.items())],
            "sec": round(time.time() - t0, 4)}

def main():
    N, K, num, den = map(int, sys.argv[1:5])
    tries = int(sys.argv[5]) if len(sys.argv) > 5 else 60
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    sample = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    nproc = int(os.environ.get("NPROC", "2"))
    tag = f"C_N{N}_K{K}_r{num}-{den}"
    out = os.path.join(HERE, "results"); os.makedirs(out, exist_ok=True)
    scr = os.path.join(out, tag + ".screen.txt.gz")
    t0 = time.time()
    p = subprocess.run([os.path.join(HERE, "enum_screen"), str(N), str(K), str(num), str(den), str(tries), str(seed), "0", str(sample)],
                       capture_output=True, text=True, check=True)
    t_screen = time.time() - t0
    with gzip.open(scr, "wt") as f: f.write(p.stdout)
    unresolved, n_cert, n_total = [], 0, 0
    t1 = time.time()
    for ln in p.stdout.splitlines():
        n_total += 1
        if ln.startswith("U "):
            unresolved.append(ln[2:])
        else:
            body, starts = ln[2:].split(" | ")
            inst = parse(body); vals = list(map(int, starts.split()))
            keys = [(i, j) for j, job in enumerate(inst) for i in range(3) if job[i] > 0]
            assert len(keys) == len(vals), ln
            assert check_schedule(inst, dict(zip(keys, vals)), target(inst)), "bad certificate: " + ln
            n_cert += 1
    t_recheck = time.time() - t1
    t2 = time.time()
    exf = os.path.join(out, tag + ".exact.jsonl")
    with Pool(nproc) as pool, open(exf, "w") as f:
        res = []
        for r in pool.imap(exact, unresolved, chunksize=4):
            f.write(json.dumps(r) + "\n"); f.flush(); res.append(r)
    t_exact = time.time() - t2
    abn = [r for r in res if r["normal"] is False]
    timeouts = [r for r in res if r["normal"] is None]
    for r in abn: r["ratio"] = str(Fraction(r["lmax"], r["omax"])); r["ratio_f"] = r["lmax"] / r["omax"]
    abn.sort(key=lambda r: -r["ratio_f"])
    best = abn[0]["ratio_f"] if abn else None
    summ = {"class": {"N_max_jobs": N, "K_max_op": K, "ratio_cut": f"{num}/{den}",
                      "definition": "multisets of 1..N nonzero jobs in {0..K}^3 with Lmax/omax >= cut, "
                                    "up to machine permutation (canonical form)"},
            "screen": {"tries": tries, "seed": seed, "python_recheck_sample_every": sample, "stderr": p.stderr.strip()},
            "counts": {"total_canonical": int(p.stderr.split("total=")[1].split()[0]), "lines_written": n_total, "screen_certified_normal": n_cert,
                       "unresolved_to_cpsat": len(unresolved),
                       "cpsat_normal": sum(1 for r in res if r["normal"] is True),
                       "cpsat_abnormal": len(abn), "cpsat_timeout": len(timeouts)},
            "max_abnormal_ratio": best,
            "max_abnormal_ratio_exact": abn[0]["ratio"] if abn else None,
            "extremal_instances": [r["inst"] for r in abn if best is not None and r["ratio_f"] == best],
            "abnormal_instances": [{"inst": r["inst"], "ratio": r["ratio"], "lmax": r["lmax"], "omax": r["omax"]} for r in abn],
            "runtime_sec": {"enumerate_and_screen": round(t_screen, 1), "python_recheck": round(t_recheck, 1),
                            "cpsat": round(t_exact, 1)},
            "sha256": {os.path.basename(scr): sha(scr), os.path.basename(exf): sha(exf),
                       "enum_screen.c": sha(os.path.join(HERE, "enum_screen.c"))}}
    with open(os.path.join(out, tag + ".summary.json"), "w") as f: json.dump(summ, f, indent=1)
    print(json.dumps({k: summ[k] for k in ("counts", "max_abnormal_ratio_exact", "extremal_instances", "runtime_sec")}))

if __name__ == "__main__":
    main()
