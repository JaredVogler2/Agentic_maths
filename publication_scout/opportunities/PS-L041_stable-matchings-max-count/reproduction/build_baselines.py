#!/usr/bin/env python3
"""Rebuild the published baseline instances as plain-text instance files and count them.
Sources: OEIS A351413 (Latin examples, literature/A351413.txt) and Ong et al. 2025
(literature/oeis_a357271_1_ong2025.txt)."""
import os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "verification"))
import smp

lit = os.path.join(HERE, "..", "literature")
out = os.path.join(HERE, "instances")
# Latin examples from A351413 %e lines
txt = open(os.path.join(lit, "A351413.txt")).read()
rows = re.findall(r"%e A351413\s+(\d+)\s*$", txt, re.M)
blocks, cur = [], []
for r in rows:
    if cur and len(r) != len(cur[0]):
        blocks.append(cur); cur = []
    cur.append(r)
    if len(cur) == len(r):
        blocks.append(cur); cur = []
claimed = {2: 2, 3: 3, 4: 10, 5: 9, 6: 48, 7: 61}
for b in blocks:
    n = len(b)
    L = [[int(c) for c in r] for r in b]
    MP, WP = smp.from_latin(L)
    fn = os.path.join(out, f"latin_A351413_n{n}.txt")
    smp.write_instance(fn, MP, WP, f"OEIS A351413 Latin example of order {n}, claimed {claimed[n]} stable matchings")
    t = time.time()
    cb = smp.count_brute(MP, WP); cl = smp.count_lattice(MP, WP)
    print(f"A351413 n={n}: claimed={claimed[n]} brute={cb} lattice={cl} ({time.time()-t:.1f}s)")
# Ong et al. pair tables
txt = open(os.path.join(lit, "oeis_a357271_1_ong2025.txt")).read()
for m in re.finditer(r"/\*\s*(?i:order) (\d+) example with (\d+) SM\s*\n(.*?)\*/", txt, re.S):
    n, cl_claim = int(m.group(1)), int(m.group(2))
    pairs = re.findall(r"(\d+)\s*,\s*(\d+)", m.group(3))
    assert len(pairs) == n * n, (n, len(pairs))
    T = [[(int(a), int(b)) for a, b in pairs[i * n:(i + 1) * n]] for i in range(n)]
    try:
        MP, WP = smp.from_pair_table(T)
    except AssertionError as e:
        print(f"Ong n={n}: table is not a valid profile: {e}"); continue
    fn = os.path.join(out, f"ong2025_n{n}.txt")
    smp.write_instance(fn, MP, WP, f"Ong, Ang, Ho, Eilers, Marks, Buzi 2025 (OEIS A357271 a357271_1.txt), order {n}, claimed {cl_claim}")
    t = time.time()
    cl = smp.count_lattice(MP, WP)
    cb = smp.count_brute(MP, WP) if n <= 9 else "skipped(n>9)"
    print(f"Ong2025 n={n}: claimed={cl_claim} brute={cb} lattice={cl} ({time.time()-t:.1f}s)")
