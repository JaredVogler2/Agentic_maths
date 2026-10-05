"""Red-team driver (PS-L018). Enumerates non-isomorphic graphs by brute-force canonical form
(no networkx), builds instances with the independent C++ constructor (rt build), and
  (a) compares job data field-by-field against the discovery agent's construct.py
      (black-box output comparison only; its code is not used for any red-team verdict),
  (b) checks the canonical identity C(x) = K - (P/2) sum Delta|x_a-x_b| for all x (rt canon),
  (c) certifies OPT == formula by B&B decision search with UB = formula-1 (rt decide).
Usage: python3 driver.py compare|canon|decide n [cap_millions] [extra...]
"""
import itertools, subprocess, sys, json, os, time, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
RT = os.path.join(HERE, "rt")


def graphs(n):
    pairs = list(itertools.combinations(range(n), 2))
    seen, out = set(), []
    perms = list(itertools.permutations(range(n)))
    for mask in range(1 << len(pairs)):
        E = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
        canon = min(tuple(sorted(tuple(sorted((p[a], p[b]))) for a, b in E)) for p in perms)
        if canon in seen:
            continue
        seen.add(canon)
        out.append(sorted(canon))
    return out


def delta_for(n, E):
    Gamma = n * n // 4 + 1
    Es = {(a + 1, b + 1) for a, b in E}
    return [1 + Gamma * ((a, b) in Es) for a, b in itertools.combinations(range(1, n + 1), 2)]


def run(mode, n, D, mut=0, cap=30):
    r = subprocess.run([RT, mode, str(n), str(mut), str(cap)] + [str(x) for x in D], capture_output=True, text=True)
    return r.stdout, r.returncode


def load_agent_construct():
    p = os.path.join(HERE, "..", "..", "work", "A1_reduction_audit", "construct.py")
    spec = importlib.util.spec_from_file_location("agent_construct", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def compare(n, D):
    out, _ = run("build", n, D)
    lines = out.strip().split("\n")
    hdr = lines[0].split()
    mine_par = {hdr[i]: int(hdr[i + 1]) for i in range(0, len(hdr), 2)}
    mine = {l.split()[0]: tuple(map(int, l.split()[1:])) for l in lines[1:]}
    ac = load_agent_construct()
    Dd = {e: D[i] for i, e in enumerate(itertools.combinations(range(1, n + 1), 2))}
    jobs, par = ac.build_instance(n, Dd)
    theirs = {j["name"]: (j["r"], j["d"], j["w"]) for j in jobs}
    diffs = [k for k in set(mine) | set(theirs) if mine.get(k) != theirs.get(k)]
    pdiff = [k for k in ("P", "K", "U", "G", "Q", "L", "H", "V") if mine_par[k] != par[k]]
    return len(mine), diffs, pdiff


if __name__ == "__main__":
    mode, n = sys.argv[1], int(sys.argv[2])
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    gl = graphs(n)
    print(f"n={n}: {len(gl)} non-isomorphic graphs", flush=True)
    tot = ok = 0
    for E in gl:
        D = delta_for(n, E)
        if mode == "compare":
            nj, diffs, pdiff = compare(n, D)
            tot += 1; ok += (not diffs and not pdiff)
            if diffs or pdiff:
                print("DIFF", E, diffs[:5], pdiff)
        elif mode == "canon":
            out, rc = run("canon", n, D)
            tot += 1; ok += (rc == 0)
            if rc:
                print(E, out)
        elif mode == "decide":
            t = time.time()
            out, rc = run("decide", n, D, 0, cap)
            tot += 1; ok += ("VERDICT=OPT_EQUALS_FORMULA" in out)
            print(json.dumps({"edges": [[a + 1, b + 1] for a, b in E], "out": out.strip()}), flush=True)
    print(f"SUMMARY mode={mode} n={n} instances={tot} ok={ok}")
