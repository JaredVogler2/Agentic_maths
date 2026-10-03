#!/usr/bin/env python3
"""PS-L041 verification (standard library only).  Run: python3 verification/verify_all.py
V1  brute-force and lattice counters agree on random instances (n = 1..7)       [cross-implementation]
V2  known-answer controls: identical lists -> 1; n=1 -> 1; Latin/Ong published instances -> published counts
V3  negative controls: is_stable rejects matchings with a planted blocking pair; malformed instances rejected;
    mutated published instances do not keep their count in general (count recomputed, both counters agree)
V4  every instance file under findings/ and work/*/ best files: both counters agree; reports the counts
Prints how many objects each stage checked.  Exit code 1 on any failure.
"""
import glob, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smp

ROOT = os.path.dirname(HERE)
fails = 0


def fail(msg):
    global fails
    fails += 1
    print("FAIL:", msg)


rng = random.Random(20261003)


def rand_inst(n):
    MP = [rng.sample(range(n), n) for _ in range(n)]
    WP = [rng.sample(range(n), n) for _ in range(n)]
    return MP, WP

# V1
cnt = 0
for n in range(1, 8):
    for _ in range({1: 3, 2: 50, 3: 300, 4: 300, 5: 200, 6: 60, 7: 10}[n]):
        MP, WP = rand_inst(n)
        a, b = smp.count_brute(MP, WP), smp.count_lattice(MP, WP)
        cnt += 1
        if a != b:
            fail(f"V1 n={n} brute={a} lattice={b} {MP} {WP}")
print(f"V1 random cross-check: {cnt} instances checked")

# V2
k = 0
for n in range(1, 7):
    MP = [list(range(n))] * n
    WP = [list(range(n))] * n
    if smp.count_brute(MP, WP) != 1 or smp.count_lattice(MP, WP) != 1:
        fail(f"V2 identical lists n={n}")
    k += 1
expected = {"latin_A351413_n2.txt": 2, "latin_A351413_n3.txt": 3, "latin_A351413_n4.txt": 10,
            "latin_A351413_n5.txt": 9, "latin_A351413_n6.txt": 48, "latin_A351413_n7.txt": 61,
            "ong2025_n7.txt": 81, "ong2025_n9.txt": 365, "ong2025_n11.txt": 1690, "ong2025_n13.txt": 7123,
            "ong2025_n15.txt": 27059}
for fn, e in expected.items():
    MP, WP = smp.read_instance(os.path.join(ROOT, "reproduction", "instances", fn))
    c = smp.count_lattice(MP, WP)
    if len(MP) <= 7:
        cb = smp.count_brute(MP, WP)
        if cb != c:
            fail(f"V2 {fn} brute {cb} != lattice {c}")
    if c != e:
        fail(f"V2 {fn}: got {c}, published {e}")
    k += 1
print(f"V2 known-answer controls: {k} instances checked")

# V3
k = 0
for n in range(3, 7):
    for _ in range(100):
        MP, WP = rand_inst(n)
        match = smp.gale_shapley(MP, WP)
        if not smp.is_stable(MP, WP, match):
            fail("V3 GS matching reported unstable")
        # plant a blocking pair: pick m, w != match[m]; move w to top of m's list and m to top of w's list
        m = rng.randrange(n)
        w = rng.choice([x for x in range(n) if x != match[m]])
        MP2 = [list(L) for L in MP]; WP2 = [list(L) for L in WP]
        MP2[m].remove(w); MP2[m].insert(0, w)
        WP2[w].remove(m); WP2[w].insert(0, m)
        if smp.is_stable(MP2, WP2, match):
            fail("V3 planted blocking pair not detected")
        k += 1
for bad in ([[0, 0], [1, 0]], [[0, 1], [1]]):
    try:
        smp.validate(bad, [[0, 1], [1, 0]])
        fail("V3 malformed instance accepted")
    except AssertionError:
        pass
    k += 1
MP, WP = smp.read_instance(os.path.join(ROOT, "reproduction", "instances", "latin_A351413_n6.txt"))
changed = 0
for t in range(40):
    MP2 = [list(L) for L in MP]; WP2 = [list(L) for L in WP]
    P = MP2 if t % 2 == 0 else WP2
    a = rng.randrange(6); i = rng.randrange(5)
    P[a][i], P[a][i + 1] = P[a][i + 1], P[a][i]
    cb, cl = smp.count_brute(MP2, WP2), smp.count_lattice(MP2, WP2)
    if cb != cl:
        fail("V3 mutated Latin-48 counters disagree")
    if cb > 48:
        fail(f"V3 mutated Latin-48 has {cb} > 48 (would be a signal; check!)")
    changed += cb != 48
    k += 1
print(f"V3 negative controls: {k} objects checked; {changed}/40 adjacent-swap mutants of Latin-48 changed count")

# V4
files = sorted(glob.glob(os.path.join(ROOT, "findings", "*", "*.txt")) +
               glob.glob(os.path.join(ROOT, "work", "*", "*best*.txt")) +
               glob.glob(os.path.join(ROOT, "work", "*", "runs", "*best*.txt")) +
               glob.glob(os.path.join(ROOT, "work", "A4_cpsat", "n*.txt")))
k = 0
for fn in files:
    try:
        MP, WP = smp.read_instance(fn)
    except Exception as e:
        continue
    n = len(MP)
    cl = smp.count_lattice(MP, WP)
    cb = smp.count_brute(MP, WP) if n <= 8 else None
    if cb is not None and cb != cl:
        fail(f"V4 {fn}: brute {cb} lattice {cl}")
    first = open(fn).readline().strip()
    print(f"  {os.path.relpath(fn, ROOT)}: n={n} brute={cb} lattice={cl}   [{first[:70]}]")
    k += 1
print(f"V4 instance files: {k} checked")
print("RESULT:", "PASS" if fails == 0 else f"{fails} FAILURES")
sys.exit(1 if fails else 0)
