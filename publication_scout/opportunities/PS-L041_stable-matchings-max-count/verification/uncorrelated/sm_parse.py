"""Independent parser for PS-L041 instance files (written from the file-format header only).

Format interpretation (documented in RECOUNT.md):
  * lines starting with '#' are comments, blank lines ignored
  * first data line: n
  * next n lines: MEN's preference lists; line i (1-based) is man i; entries are women, 1-based, best first
  * next n lines: WOMEN's preference lists; line j is woman j; entries are men, 1-based, best first
Returns 0-based structures: mpref[m] = list of women best-first, wpref[w] = list of men best-first.
"""
import sys

def parse(path):
    toks = []
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('#'):
                continue
            toks.append([int(x) for x in s.split()])
    n = toks[0][0]
    assert len(toks[0]) == 1, "first data line must be n alone"
    rows = toks[1:]
    assert len(rows) == 2 * n, f"expected {2*n} list lines, got {len(rows)}"
    for r in rows:
        assert sorted(r) == list(range(1, n + 1)), f"row is not a permutation of 1..{n}: {r}"
    mpref = [[x - 1 for x in r] for r in rows[:n]]
    wpref = [[x - 1 for x in r] for r in rows[n:]]
    return n, mpref, wpref

def ranks(pref):
    n = len(pref)
    rk = [[0] * n for _ in range(n)]
    for a, lst in enumerate(pref):
        for r, b in enumerate(lst):
            rk[a][b] = r
    return rk

def write(path, n, mpref, wpref, comment=""):
    with open(path, 'w') as f:
        if comment:
            f.write('# ' + comment + '\n')
        f.write(f"{n}\n")
        for lst in mpref + wpref:
            f.write(' '.join(str(x + 1) for x in lst) + '\n')

if __name__ == '__main__':
    n, mp, wp = parse(sys.argv[1])
    print(n, mp, wp)
