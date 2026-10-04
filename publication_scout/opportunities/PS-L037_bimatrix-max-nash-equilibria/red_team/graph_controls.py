# Controls for the pair test of rt_check.c (compiled with -DGRAPHTEST). Prints expected vs got.
import subprocess, sys, itertools, random
exe = sys.argv[1]
def torus(a, b):  # C_a x C_b, 4-regular
    idx = lambda i, j: (i % a) * b + (j % b)
    E = set()
    for i in range(a):
        for j in range(b):
            E.add(tuple(sorted((idx(i, j), idx(i + 1, j))))); E.add(tuple(sorted((idx(i, j), idx(i, j + 1)))))
    return a * b, sorted(E)
cases = []
V, E = torus(8, 4); cases += [("C8xC4_bipartite32", V, 16, E, 1), ("C8xC4_k17", V, 17, E, 0)]
V, E = torus(7, 5); cases += [("C7xC5_k16", V, 16, E, 0)]   # 35 vertices, odd cycles everywhere: need check vs brute force
V, E = torus(8, 4); E2 = E + [(0, 5)]; cases += [("C8xC4_plus_odd_chord_k16", V, 16, E2, 0), ("C8xC4_plus_even_chord_k16", V, 16, E + [(0, 9)], 1)]  # (0,5) joins equal colours, (0,9) opposite
V, E = torus(6, 6); cases += [("C6xC6_k16_remove4", V, 16, E, 1), ("C6xC6_k18", V, 18, E, 1), ("C6xC6_k19", V, 19, E, 0)]
# brute-force cross-check on small random graphs
def brute(V, E, k):
    adj = {v: set() for v in range(V)}
    for u, v in E: adj[u].add(v); adj[v].add(u)
    stab = [set(S) for S in itertools.combinations(range(V), k) if all(b not in adj[a] for a, b in itertools.combinations(S, 2))]
    return int(any(not (S & T) for S, T in itertools.combinations(stab, 2)))
random.seed(1)
for t in range(60):
    V = random.randint(6, 12); p = random.choice([0.2, 0.35, 0.5])
    E = [(u, v) for u, v in itertools.combinations(range(V), 2) if random.random() < p]
    k = random.randint(2, V // 2)
    cases.append((f"rand{t}", V, k, E, brute(V, E, k)))
inp = "".join(f"{n} {V} {k} {len(E)} " + " ".join(f"{u} {v}" for u, v in E) + "\n" for n, V, k, E, _ in cases)
out = subprocess.run([exe], input=inp, capture_output=True, text=True).stdout.splitlines()
bad = 0
for (n, V, k, E, exp), line in zip(cases, out):
    got = int(line.split("PAIR=")[1])
    if exp is not None and got != exp: bad += 1; print("MISMATCH", n, exp, got)
print(f"graph controls checked: {len(cases)}, mismatches: {bad}")
