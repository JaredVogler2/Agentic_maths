#!/usr/bin/env python3
"""PS-L041 statement-fidelity checker (memo verification/FIDELITY_F06_F09.md).

For every instance file in findings/F03*, F04*, F06*, F09* (all *.txt that are not *_stable_matchings.txt or
schedule_*.txt) it checks the standard-model conventions of A357269 / Knuth's problem:
  * first token n, then exactly 2n rows of n integers (men's lists, then women's lists);
  * every row is a permutation of 1..n  => complete lists (no person missing), strict (no repeats, so no ties),
    equal numbers of men and women (n and n);
  * no extra tokens.
It also converts each instance to the Ong et al. 2025 file convention (ranking tables: rankMen[m][w] = rank of w
for m, 1 = best; rankWomen likewise) and back, checking the round trip.
For every *_stable_matchings.txt file it checks that each line is a perfect matching (permutation of 1..n,
line i = partner of man i), that no line repeats, and that each is stable in the standard sense (no pair (m, w)
with m strictly preferring w to his partner and w strictly preferring m to hers); it reports the count next to
the count claimed in the instance header. Exit 1 on any failure. Prints counts."""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIND = os.path.join(HERE, "..", "findings")
fails = []


def fail(msg):
    fails.append(msg)
    print("FAIL:", msg)


def parse(path):
    rows, header = [], ""
    for line in open(path):
        if line.lstrip().startswith("#"):
            header += line
            continue
        t = line.split("#")[0].split()
        if t:
            rows.append([int(x) for x in t])
    return header, rows


def main():
    files = []
    for d in ("F03_*", "F04_*", "F06_*", "F09_*"):
        files += sorted(glob.glob(os.path.join(FIND, d, "*.txt")))
    inst = [f for f in files if not f.endswith("_stable_matchings.txt") and not os.path.basename(f).startswith("schedule_")]
    nrows = nlists = nsm = 0
    for f in inst:
        name = os.path.relpath(f, FIND)
        header, rows = parse(f)
        if not rows or len(rows[0]) != 1:
            fail(f"{name}: first data line is not a single n")
            continue
        n = rows[0][0]
        body = rows[1:]
        if len(body) != 2 * n or any(len(r) != n for r in body):
            fail(f"{name}: expected {2*n} rows of {n} entries, got {len(body)} rows")
            continue
        bad = [i for i, r in enumerate(body) if sorted(r) != list(range(1, n + 1))]
        if bad:
            fail(f"{name}: rows not permutations of 1..n: {bad[:5]}")
            continue
        nlists += 2 * n
        MP = [[x - 1 for x in r] for r in body[:n]]
        WP = [[x - 1 for x in r] for r in body[n:]]
        # Ong et al. convention: ranking tables, 1-based ranks; round trip
        rankMen = [[MP[m].index(w) + 1 for w in range(n)] for m in range(n)]
        rankWomen = [[WP[w].index(m) + 1 for m in range(n)] for w in range(n)]
        MP2 = [sorted(range(n), key=lambda w: rankMen[m][w]) for m in range(n)]
        WP2 = [sorted(range(n), key=lambda m: rankWomen[w][m]) for w in range(n)]
        if MP2 != MP or WP2 != WP:
            fail(f"{name}: ranking-table round trip")
        m = re.search(r"(?:stable matchings\s*=|ideal count)\s*(\d+)", header)
        claim = int(m.group(1)) if m else None
        smf = f[:-4] + "_stable_matchings.txt"
        res = "no stable-matching list file"
        if os.path.exists(smf):
            rm = [[0] * n for _ in range(n)]
            rw = [[0] * n for _ in range(n)]
            for a in range(n):
                for k, b in enumerate(MP[a]):
                    rm[a][b] = k
                for k, b in enumerate(WP[a]):
                    rw[a][b] = k
            seen = set()
            cnt = 0
            for line in open(smf):
                t = line.split()
                if not t:
                    continue
                p = tuple(int(x) - 1 for x in t)
                if sorted(p) != list(range(n)):
                    fail(f"{name}: listed matching not perfect: {line.strip()}")
                    continue
                if p in seen:
                    fail(f"{name}: listed matching repeated")
                seen.add(p)
                hus = [0] * n
                for a in range(n):
                    hus[p[a]] = a
                for a in range(n):
                    for w in MP[a][:rm[a][p[a]]]:
                        if rw[w][a] < rw[w][hus[w]]:
                            fail(f"{name}: listed matching has blocking pair ({a+1},{w+1})")
                            break
                cnt += 1
            nsm += cnt
            res = f"{cnt} listed matchings, all perfect, distinct, no blocking pair"
            if claim is not None and claim != cnt:
                fail(f"{name}: header claims {claim}, file lists {cnt}")
        nrows += 2 * n
        print(f"{name}: n={n}, {n} men + {n} women, {2*n} complete strict lists (permutations of 1..{n}, no ties); "
              f"ranking-table round trip ok; header claim {claim}; {res}")
    print(f"instance files: {len(inst)}; preference lists checked: {nlists}; listed stable matchings checked: {nsm}")
    print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
