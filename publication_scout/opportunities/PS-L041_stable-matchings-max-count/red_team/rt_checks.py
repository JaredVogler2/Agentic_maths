#!/usr/bin/env python3
"""Red-team checks for PS-L041 (2026-10-03). Uses only red_team/rt_count.py."""
import random, sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt_count import read_lists, lists_to_ranks, count_stable, is_stable_full, parse_ong_pairs
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = lambda *a: os.path.join(B, *a)
fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    fails += (not ok)
    print(('PASS' if ok else 'FAIL'), name, 'got', got, 'want', want)

def brute(n, mr, wr):
    return sum(is_stable_full(n, mr, wr, p) for p in itertools.permutations(range(n)))

# 0. calibration: backtracker vs brute force on random instances (n=2..6)
rng = random.Random(20261003)
agree = 0; tested = 0
for t in range(300):
    n = rng.randint(2, 6)
    men = [rng.sample(range(1, n+1), n) for _ in range(n)]
    wom = [rng.sample(range(1, n+1), n) for _ in range(n)]
    mr, wr = lists_to_ranks(n, men, wom)
    a = count_stable(n, mr, wr)[0]; b = brute(n, mr, wr)
    tested += 1; agree += (a == b); assert a >= 1  # Gale-Shapley existence
check('random calibration backtrack==brute (300 instances)', agree, tested)

# 1. known positive case: n=4 max is 10 (A357269); Latin instance from A351413 folder copy
#    (built here from the classic cyclic-group construction is not assumed; we use the
#     Ong pair tables, parsed from the OEIS text file directly by our own parser)
for n, want in [(7, 81), (9, 365), (11, 1690)]:
    nn, mr, wr = parse_ong_pairs(P('literature', 'oeis_a357271_1_ong2025.txt'), n)
    check('Ong2025 order %d (parsed from raw OEIS pair table)' % n, count_stable(n, mr, wr)[0], want)

# 2. the claimed instances, read as preference lists
res = {}
for rel, want in [(('findings','F03_order7-lower-bound','instance_n7_85.txt'), 85),
                  (('findings','F03_order7-lower-bound','instance_n7_83_superseded.txt'), 83),
                  (('findings','F04_order9-lower-bound','instance_n9.txt'), 388)]:
    n, men, wom = read_lists(P(*rel))
    mr, wr = lists_to_ranks(n, men, wom)
    c, lst = count_stable(n, mr, wr, collect=True)
    res[rel[-1]] = (n, men, wom, mr, wr, lst)
    check('claimed ' + rel[-1], c, want)
    # every enumerated matching passes the full independent stability test
    check('  full re-test of enumerated matchings ' + rel[-1], sum(is_stable_full(n, mr, wr, m) for m in lst), want)
    # alternative reading: the rows are RANKING TABLES (row m, col w = rank) -> different instance
    mr2 = [[r[w]-1 for w in range(n)] for r in men]; wr2 = [[r[m]-1 for m in range(n)] for r in wom]
    print('INFO', rel[-1], 'count if misread as ranking tables:', count_stable(n, mr2, wr2)[0])
    # swapped roles (women propose / transpose): count must be invariant
    check('  role-swap invariance ' + rel[-1], count_stable(n, wr, mr)[0], want)

# 3. compare with the discovery's stable-matching listing (line = woman of man 1..n, 1-indexed assumed)
for inst, lstf in [('instance_n7_85.txt', P('findings','F03_order7-lower-bound','instance_n7_85_stable_matchings.txt')),
                   ('instance_n9.txt', P('findings','F04_order9-lower-bound','instance_n9_stable_matchings.txt'))]:
    theirs = set()
    for line in open(lstf):
        line = line.split('#')[0].strip()
        if line:
            theirs.add(tuple(int(x)-1 for x in line.split()))
    mine = set(res[inst][5])
    check('listing matches ' + inst, (len(theirs), theirs == mine), (len(mine), True))

# 4. negative controls
for inst in ['instance_n7_85.txt', 'instance_n9.txt']:
    n, men, wom, mr, wr, lst = res[inst]
    # (a) mutated matchings: swap partners of two men in each stable matching; must be unstable or be another listed stable matching
    bad = 0; tot = 0; S = set(lst)
    for m in lst:
        for i in range(n):
            for j in range(i+1, n):
                q = list(m); q[i], q[j] = q[j], q[i]; q = tuple(q); tot += 1
                if is_stable_full(n, mr, wr, q) and q not in S:
                    bad += 1
    check('  neg-control swapped matchings never newly stable ' + inst + ' (%d tested)' % tot, bad, 0)
    # (b) mutated instances: random transpositions in one list change the count in most cases
    changed = 0; trials = 50
    for t in range(trials):
        men2 = [r[:] for r in men]; wom2 = [r[:] for r in wom]
        L = rng.choice([men2, wom2]); r = rng.randrange(n); i, j = rng.sample(range(n), 2)
        L[r][i], L[r][j] = L[r][j], L[r][i]
        a, b = lists_to_ranks(n, men2, wom2)
        changed += (count_stable(n, a, b)[0] != len(lst))
    print('INFO', inst, 'random single-transposition mutants with changed count: %d/%d' % (changed, trials))
    # (c) a non-stable matching: the identity, checked
    print('INFO', inst, 'identity matching stable?', is_stable_full(n, mr, wr, tuple(range(n))))

# 5. how far is F04 from the Ong 365 instance
nn, omr, owr = parse_ong_pairs(P('literature', 'oeis_a357271_1_ong2025.txt'), 9)
n, men, wom, mr, wr, lst = res['instance_n9.txt']
dm = sum(omr[m][w] != mr[m][w] for m in range(9) for w in range(9))
dw = sum(owr[w][m] != wr[w][m] for w in range(9) for m in range(9))
print('INFO F04 vs Ong n=9: differing man-rank entries %d/81, woman-rank entries %d/81' % (dm, dw))
print('FAILS', fails)
