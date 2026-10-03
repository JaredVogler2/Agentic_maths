"""Section-11 cross-check for the finite classification (PS-L004, A1).

 1. Negative/positive controls with known status (Sevastyanov-type families, PoP[3]=4/3 instance, fillers variant).
 2. Every abnormal instance reported by any class summary: oracle 2 (HiGHS MILP, continuous starts) must also
    report infeasibility of makespan T = max(Lmax, dmax); oracle 1 is re-run too.
 3. Random sample (seeded) of >= 200 instances: 120 from the CP-SAT-decided ("hard", screen-unresolved) pool and
    120 from the screen-certified pool, across all classes; both oracles must agree, and every schedule returned by
    either oracle is checked by the definition-level checker.
 4. Mutated certificates: a valid schedule with one start shifted must be rejected by check_schedule (when the shift
    creates an overlap / overrun).
 5. Enumeration completeness: canonical counts from the C enumerator vs the independent Python enumerator
    (work/A1_exhaustive/enum_reference_py.py) on small classes.
Writes verification/crosscheck_report.json. Usage: python3 crosscheck.py [seed=20261002]
"""
import glob, gzip, json, os, random, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import parse, fmt, lmax, omax, dmax, target, check_schedule  # noqa: E402
import oracle_cpsat, oracle_milp  # noqa: E402
RES = os.path.join(HERE, "..", "work", "A1_exhaustive", "results")
A1 = os.path.join(HERE, "..", "work", "A1_exhaustive")

def both(inst):
    a, sa = oracle_cpsat.normal(inst, time_limit=300)
    b, sb = oracle_milp.normal(inst, time_limit=600)
    T = target(inst)
    ca = check_schedule(inst, sa, T) if a else None
    cb = check_schedule(inst, sb, T + 1e-6) if b else None
    return a, b, ca, cb

def controls():
    out = []
    for K in range(3, 9):
        sev = [(K, K, K)] + [(K - 1, 0, 0)] * 3 + [(0, K - 1, 0)] * 3 + [(0, 0, K - 1)] * 3
        sev4 = [(K, K, K)] + [(K - 1, 0, 0)] * 4 + [(0, K - 1, 0)] * 4 + [(0, 0, K - 1)] * 4
        prop = [(K, K, K)] + [(K - 1, K - 1, K - 1)] * 3
        out += [("sevastyanov_10job_K%d" % K, sev, False), ("sevastyanov_4fillers_K%d" % K, sev4, True),
                ("proportionate_4job_K%d" % K, prop, False)]
    out.append(("PoP_4/3_instance_S4", [(1, 1, 1), (2, 0, 0), (0, 2, 0), (0, 0, 2)], False))
    out.append(("single_op_jobs_trivially_normal", [(3, 0, 0), (0, 3, 0), (0, 0, 3), (2, 0, 0)], True))
    out.append(("one_job", [(2, 3, 1)], True))
    return out

def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261002
    rng = random.Random(seed); rep = {"seed": seed, "failures": []}; t0 = time.time()
    # 1 controls
    cres = []
    for name, inst, expect in controls():
        a, b, ca, cb = both(inst)
        ok = (a is expect) and (b is expect) and (ca in (None, True)) and (cb in (None, True))
        cres.append({"name": name, "inst": fmt(inst), "expected_normal": expect, "cpsat": a, "milp": b, "ok": ok})
        if not ok: rep["failures"].append(("control", name))
    rep["controls"] = cres
    # 2 all abnormal instances
    abn = {}
    hard, easy = [], []
    for sf in sorted(glob.glob(os.path.join(RES, "*.summary.json"))):
        tag = os.path.basename(sf)[:-13]
        d = json.load(open(sf))
        for r in d["abnormal_instances"]: abn.setdefault(r["inst"], []).append(tag)
        ex = os.path.join(RES, tag + ".exact.jsonl")
        if os.path.exists(ex):
            for ln in open(ex):
                r = json.loads(ln)
                if r["normal"] is True: hard.append((tag, r["inst"]))
        sc = os.path.join(RES, tag + ".screen.txt.gz")
        if os.path.exists(sc):
            with gzip.open(sc, "rt") as f:
                for ln in f:
                    if ln.startswith("N "): easy.append((tag, ln[2:].split(" | ")[0]))
    ares = []
    for s, tags in sorted(abn.items()):
        inst = parse(s); a, b, ca, cb = both(inst)
        ok = a is False and b is False
        ares.append({"inst": s, "classes": tags, "ratio": f"{lmax(inst)}/{omax(inst)}", "cpsat": a, "milp": b, "ok": ok})
        if not ok: rep["failures"].append(("abnormal", s))
    rep["abnormal_checked"] = ares
    # 3 random sample
    samp = rng.sample(hard, min(120, len(hard))) + rng.sample(easy, min(120, len(easy)))
    sres = []
    for tag, s in samp:
        inst = parse(s); a, b, ca, cb = both(inst)
        ok = a is True and b is True and ca and cb
        sres.append({"class": tag, "inst": s, "cpsat": a, "milp": b, "ok": bool(ok)})
        if not ok: rep["failures"].append(("sample", tag, s))
    rep["sample"] = {"n_hard": min(120, len(hard)), "n_easy": min(120, len(easy)), "pool_hard": len(hard),
                     "pool_easy": len(easy), "results": sres}
    # 4 mutated certificates
    mut, rejected = 0, 0
    for tag, s in samp[:120]:
        inst = parse(s); a, st = oracle_cpsat.normal(inst)
        if not a: continue
        T = target(inst)
        for k in list(st)[:3]:
            for delta in (1, -1, T):
                st2 = dict(st); st2[k] = st[k] + delta
                # a mutation is a valid negative control only if it truly breaks feasibility; decide by brute logic
                mut += 1
                if not check_schedule(inst, st2, T): rejected += 1
    rep["mutations"] = {"tried": mut, "rejected": rejected,
                        "note": "shift by T always overruns -> must be rejected; +-1 shifts may remain feasible"}
    # shift-by-T mutations must all be rejected
    for tag, s in samp[:40]:
        inst = parse(s); a, st = oracle_cpsat.normal(inst); T = target(inst)
        for k in st:
            st2 = dict(st); st2[k] = st[k] + T
            if check_schedule(inst, st2, T): rep["failures"].append(("mutation_accepted", s, str(k)))
    # 5 enumeration counts
    cnt = []
    for spec in [("4", "3", "3", "1"), ("6", "2", "5", "2"), ("5", "3", "3", "1"), ("3", "5", "2", "1")]:
        c = subprocess.run([os.path.join(A1, "enum_screen"), *spec, "0", "1", "1"], capture_output=True, text=True).stderr
        cc = int(c.split("total=")[1].split()[0])
        p = subprocess.run([sys.executable, os.path.join(A1, "enum_reference_py.py"), *spec], capture_output=True,
                           text=True, cwd=A1).stdout.split()
        pc = int(p[-1])
        cnt.append({"class": " ".join(spec), "c_count": cc, "python_count": pc, "ok": cc == pc})
        if cc != pc: rep["failures"].append(("count", spec))
    rep["enumeration_counts"] = cnt
    rep["runtime_sec"] = round(time.time() - t0, 1)
    rep["PASS"] = not rep["failures"]
    json.dump(rep, open(os.path.join(HERE, "crosscheck_report.json"), "w"), indent=1)
    print("PASS" if rep["PASS"] else "FAIL", len(ares), "abnormal checked;", len(sres), "sampled;",
          len(cres), "controls;", rep["mutations"], cnt, rep["runtime_sec"], "s")

if __name__ == "__main__":
    main()
