#!/usr/bin/env python3
"""Red-team independent stable-matching counter (PS-L041, 2026-10-03).
Written from the definition only (Gale-Shapley 1962 / Knuth 1976): a perfect matching
between n men and n women with complete strict preference lists is stable iff there is no
pair (m,w), not matched together, such that m strictly prefers w to his partner AND
w strictly prefers m to her partner.
Algorithm: depth-first assignment of men 0..n-1 to unused women, pruning any partial
matching that already contains a blocking pair among assigned people (a blocking pair
between assigned people stays blocking in every completion, so pruning is exact).
Does not share code with the discovery's verification/ or work/ directories.
"""
import sys

def read_lists(path):
    toks = []
    for line in open(path):
        line = line.split('#', 1)[0].strip()
        if line:
            toks.append([int(x) for x in line.split()])
    n = toks[0][0]
    assert len(toks[0]) == 1
    rows = toks[1:]
    assert len(rows) == 2 * n, (len(rows), n)
    for r in rows:
        assert sorted(r) == list(range(1, n + 1)), r  # complete strict list
    return n, rows[:n], rows[n:]

def parse_ong_pairs(path, n):
    """Parse the 'a,b' table block for order n from the Ong et al. file:
    row m, column w: a = rank man m gives woman w, b = rank woman w gives man m."""
    txt = open(path).read()
    key = '/* order %d example' % n
    i = txt.index(key)
    block = txt[i:txt.index('*/', i)].splitlines()[1:]
    rows = []
    for line in block:
        cells = line.split()
        if not cells:
            continue
        rows.append([tuple(int(x) for x in c.split(',')) for c in cells])
    assert len(rows) == n and all(len(r) == n for r in rows)
    mrank = [[rows[m][w][0] - 1 for w in range(n)] for m in range(n)]
    wrank = [[rows[m][w][1] - 1 for m in range(n)] for w in range(n)]
    for r in mrank + wrank:
        assert sorted(r) == list(range(n))
    return n, mrank, wrank

def lists_to_ranks(n, men, women):
    mrank = [[0] * n for _ in range(n)]
    wrank = [[0] * n for _ in range(n)]
    for m in range(n):
        for pos, w in enumerate(men[m]):
            mrank[m][w - 1] = pos
    for w in range(n):
        for pos, m in enumerate(women[w]):
            wrank[w][m - 1] = pos
    return mrank, wrank

def count_stable(n, mrank, wrank, collect=False):
    partner = [-1] * n      # partner[m] = w
    used = [False] * n
    out = []
    cnt = 0
    def ok(m, w):
        # check new pair (m,w) against every earlier pair (m2,w2)
        for m2 in range(m):
            w2 = partner[m2]
            if mrank[m][w2] < mrank[m][w] and wrank[w2][m] < wrank[w2][m2]:
                return False
            if mrank[m2][w] < mrank[m2][w2] and wrank[w][m2] < wrank[w][m]:
                return False
        return True
    def rec(m):
        nonlocal cnt
        if m == n:
            cnt += 1
            if collect:
                out.append(tuple(partner))
            return
        for w in range(n):
            if not used[w] and ok(m, w):
                used[w] = True; partner[m] = w
                rec(m + 1)
                used[w] = False; partner[m] = -1
    rec(0)
    return cnt, out

def is_stable_full(n, mrank, wrank, match):
    inv = [0] * n
    for m, w in enumerate(match):
        inv[w] = m
    for m in range(n):
        for w in range(n):
            if match[m] != w and mrank[m][w] < mrank[m][match[m]] and wrank[w][m] < wrank[w][inv[w]]:
                return False
    return True

if __name__ == '__main__':
    n, men, women = read_lists(sys.argv[1])
    mr, wr = lists_to_ranks(n, men, women)
    c, _ = count_stable(n, mr, wr)
    print(sys.argv[1], 'n=%d' % n, 'stable=%d' % c)
