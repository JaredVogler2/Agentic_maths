"""Independent conversion of the Ong et al. 2025 ranking tables (OEIS a357271_1.txt) into preference lists.
Uses only the 'a,b' pair tables: entry in row i, column j = "a,b" means man i ranks woman j a-th and
woman j ranks man i b-th (as stated in the file's own header comment)."""
import re, sys
from sm_parse import write

def tables(path):
    txt = open(path).read()
    out = {}
    for blk in re.finditer(r'order\s+(\d+)\s+example\s+with\s+(\d+)\s+SM(.*?)\*/', txt, re.S | re.I):
        n, claimed = int(blk.group(1)), int(blk.group(2))
        rows = []
        for line in blk.group(3).splitlines():
            pairs = re.findall(r'(\d+)\s*,\s*(\d+)', line)
            if pairs:
                rows.append([(int(a), int(b)) for a, b in pairs])
        assert len(rows) == n and all(len(r) == n for r in rows), (n, len(rows))
        mpref = [None] * n; wpref = [None] * n
        for i in range(n):
            byrank = sorted(range(n), key=lambda j: rows[i][j][0])
            assert sorted(rows[i][j][0] for j in range(n)) == list(range(1, n + 1))
            mpref[i] = byrank
        for j in range(n):
            assert sorted(rows[i][j][1] for i in range(n)) == list(range(1, n + 1))
            wpref[j] = sorted(range(n), key=lambda i: rows[i][j][1])
        out[n] = (claimed, mpref, wpref)
    return out

if __name__ == '__main__':
    for n, (c, mp, wp) in tables(sys.argv[1]).items():
        fn = f"instances/ong2025_n{n}_uncorr.txt"
        write(fn, n, mp, wp, f"Ong et al. 2025 order {n}, claimed {c}; converted independently by ong_parse.py from the a,b tables")
        print(fn, c)
