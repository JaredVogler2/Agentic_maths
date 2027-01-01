"""Offline exact checks, including all primal/dual ratios and distance segments."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from functools import lru_cache
from fractions import Fraction as F
from itertools import permutations, product
import json
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run without -O.")
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from model import banking_cases, CERT, DOMAINS, cases, cells, counts, digest, dot, law, load, other
from frontier import distance_problem
from break_even import check as check_break_even
import quickcheck
import voice_retry
import voice_audit

PANEL_SHA = "3b9c49f437cb8f4b990b0e7cdba882eedb25bc320b116d3d303a0780bea2b53d"


def unpack(sparse, n):
    ans = [F(0)] * n
    for j, v in sparse.items():
        i = int(j)
        assert j == str(i) and 0 <= i < n
        ans[i] = F(v)
    return ans


def check_lp(A, b, c, cert):
    """A feasible primal and dual of equal value prove optimality by weak duality."""
    x = unpack(cert["primal"], len(c))
    y = unpack(cert["dual"], len(b))
    assert min(x) >= 0 and [dot(row, x) for row in A] == b
    assert all(dot(col, y) <= u for col, u in zip(zip(*A), c))
    assert dot(y, b) == dot(x, c)
    return x, y, dot(y, b)


def bounds(bundle, case, D, W, k, m, kind):
    A, b = law(m, k, kind)
    out = []
    certs = bundle["bounds"][case + "_" + kind]
    assert len(certs) == 2 and min(D) > 0
    for s, cert in zip((1, -1), certs):
        q = F(cert["recovery"])
        c = [s*(w-q*d) for d, w in zip(D, W)]
        x, y, val = check_lp(A, b, c, cert)
        assert val == 0 and dot(W, x)/dot(D, x) == q
        out.append(q)
    assert out[0] <= out[1]
    return tuple(out)


def trace(bundle, D, W):
    """Verify both continuous piecewise linear curves, including between knots."""
    assert sum(D) == 4*185 and sum(W) == 4*91
    ncert = 0
    for side in (1, -1):
        knots = {}
        for g, cert in bundle["distance"][str(side)].items():
            g = F(g)
            x, y, v = check_lp(*distance_problem(W, side, g), cert)
            assert v == sum(abs(t-F(1, 4)) for t in x[:64])/2
            assert side*(dot(x[:64], W)-91) == g
            assert y[-1] >= 0
            knots[g] = v, y[-1]
            ncert += 1
        keys = sorted(knots)
        assert keys[0] == 0 and keys[-1] == 5
        slopes = []
        changes = []
        for a, b in zip(keys, keys[1:]):
            v, l = knots[a]
            w, u = knots[b]
            slope = (w-v)/(b-a)
            assert l <= slope <= u and slope in (l, u)
            if slope not in slopes:
                changes.append((str(a), str(F(v,16))))
                slopes.append(slope)
            else:
                assert slope == slopes[-1]
        changes.append(("5", str(F(knots[F(5)][0],16))))
        expected = [1, 2, 3, 4, F(16, 3)] if side == 1 else [1, F(12, 7), 2, F(5, 2), 5, 7, 11]
        assert slopes == expected
        print("Distance breakpoints (gain magnitude, TV) for sign", side, changes)
    print(ncert, "distance primal/dual certificates. Every segment has a common dual support.")


def rank(rows):
    """Rational Gaussian elimination on the third-order contrasts."""
    contrasts = []
    for r in rows:
        if not all(0 < sum(v) < len(v) for v in r):
            continue
        contrasts.append([F((r[0][i]-r[0][-1])*(r[1][j]-r[1][-1])*(r[2][l]-r[2][-1]))
                          for i, j, l in cells(len(r[0])-1)])
    basis = {}
    for v in contrasts:
        for j in sorted(basis):
            v = [x-v[j]*y for x, y in zip(v, basis[j])]
        pivot = next((j for j, x in enumerate(v) if x), None)
        if pivot is not None:
            basis[pivot] = [x/v[pivot] for x in v]
    return len(contrasts), len(basis)


def taskwise(rows, k):
    """Sharp endpoints with a different labeling law allowed on each task."""
    out = [[F(0), F(0)] for _ in range(6)]
    for row in rows:
        p = [F(sum(v), len(v)) for v in row]
        a, b, c = [p[i] for i in other(k) + (k,)]
        lo, hi = max(0, a+b-1), min(a, b)
        p0, p1 = max(lo, min(hi, c)), max(lo, min(hi, 1-c))
        t = a*b
        fl = max(0, a*(b+c-1), b*(a+c-1), c*(a+b-1))
        fu = min(a*b, a*c, b*c, 1-a-b-c+a*b+a*c+b*c)
        pairs = [(p0, max(0, p0-c)), (p1, min(p1, 1-c)), (t, max(0, t-c)),
                 (t, min(t, 1-c)), (t, t-fu), (t, t-fl)]
        for counter, (d, w) in zip(out, pairs):
            counter[0] += d
            counter[1] += w
    return [F(w, d) for d, w in out]


def pairwise_control():
    """Construct all endpoint binary distributions for 125 marginal triples."""
    n = 0
    for a, b, c in product([F(i, 4) for i in range(5)], repeat=3):
        lo = max(0, a*(b+c-1), b*(a+c-1), c*(a+b-1))
        hi = min(a*b, a*c, b*c, 1-a-b-c+a*b+a*c+b*c)
        for z in [lo, hi]:
            x = [1-a-b-c+a*b+a*c+b*c-z, c-a*c-b*c+z, b-a*b-b*c+z, b*c-z,
                 a-a*b-a*c+z, a*c-z, a*b-z, z]
            assert min(x) == 0 and sum(x) == 1
            p = [a, b, c]
            for i, j in [(0, 1), (1, 2), (0, 2)]:
                assert sum(t for t, h in zip(x, cells(2)) if h[i]) == p[i]
                assert sum(t for t, h in zip(x, cells(2)) if h[i] and h[j]) == p[i]*p[j]
            n += 1
    print("Binary task endpoint controls", n)


@lru_cache(None)
def schedules(m):
    """All deterministic two-permutation maps and all Latin-square supports."""
    perms = list(permutations(range(m)))
    simple = [[i*m*m+j*m+k for i, (j, k) in enumerate(zip(u, v))]
              for u, v in product(perms, repeat=2)]
    latin = []

    def extend(prev):
        if len(prev) == m:
            latin.append([i*m*m+j*m+k for i, row in enumerate(prev) for j, k in enumerate(row)])
            return
        for row in perms:
            if all(prev_row[j] != row[j] for prev_row in prev for j in range(m)):
                extend(prev + (row,))

    extend(())
    assert (len(simple), len(latin)) == {2: (4, 2), 3: (36, 12), 4: (576, 576)}[m]
    return simple, latin


def scan(D, W, supports):
    vals = [F(sum(W[i] for i in sup), sum(D[i] for i in sup)) for sup in supports]
    return min(vals), max(vals)


def assigned(D, W, k, m):
    """For B, assign m copies of each backup label to the m^2 first-pair cells."""
    x, y = other(k)
    table = [[None]*m for _ in range(m*m)]
    denom = [None]*(m*m)
    for labels, d, w in zip(cells(m), D, W):
        i = m*labels[x]+labels[y]
        assert denom[i] in (None, d)
        denom[i], table[i][labels[k]] = d, w

    @lru_cache(None)
    def rec(cap):
        i = m*m-sum(cap)
        if i == m*m:
            return 0, 0
        lows, highs = [], []
        for j in range(m):
            if cap[j]:
                nxt = list(cap)
                nxt[j] -= 1
                l, h = rec(tuple(nxt))
                lows.append(l+table[i][j])
                highs.append(h+table[i][j])
        return min(lows), max(highs)

    return tuple(F(v, sum(denom)) for v in rec((m,)*m))


def alignment_checks(groups):
    """Count decision signs after global permutations or a balanced Latin design."""
    rows = [("retail_O", *counts(groups["retail"], 2), 2)]
    rows.extend(row for row in banking_cases() if row[0] in {"bank_CGQ_C", "bank_GKQ_Q"})
    assert len(rows) == 3
    tests = {
        "retail_O": (F(1, 2), 26, 48, [315,24,237], [486,0,90]),
        "bank_CGQ_C": (F(3, 20), 22, 142, [486,42,48], [576,0,0]),
        "bank_GKQ_Q": (F(1, 4), 41, 174, [310,21,245], [424,0,152])}
    for name, D, W, _ in rows:
        price, w, d, ordinary, balanced = tests[name]
        same = [i for i, a in enumerate(cells(4)) if len(set(a)) == 1]
        assert (sum(W[i] for i in same), sum(D[i] for i in same)) == (w, d)
        for designs, expected in zip(schedules(4), (ordinary, balanced)):
            tally = [0, 0, 0]
            usage = [0]*64
            for subset in designs:
                delta = price.denominator*sum(W[i] for i in subset) - price.numerator*sum(D[i] for i in subset)
                tally[1+(delta > 0)-(delta < 0)] += 1
                for i in subset:
                    usage[i] += 1
            assert tally == expected and len(set(usage)) == 1
        print(name, "price", price, "same-label rescues / eligible", w, d,
              "permutation and Latin signs (negative, tie, positive)", ordinary, balanced)


def deletion(retail):
    # The two explicit endpoints in quickcheck. For every row where the sign test
    # fails, at least one mask is constant, making its contribution fixed under P.
    tables = ["3102032120131230", "0123103232102301"]
    intervals = []
    for j, row in enumerate(retail):
        q = []
        for seq, w0 in zip(tables, [86, 96]):
            d = sum(row[0][i]*row[1][l] for i, l in product(range(4), repeat=2))
            w = sum(row[0][i]*row[1][l]*(1-row[2][int(seq[4*i+l])])
                    for i, l in product(range(4), repeat=2))
            q.append(F(w0-w, 185-d))
        if not q[0] < F(1, 2) < q[1]:
            assert any(len(set(v)) == 1 for v in row) and q[1] < F(1, 2)
            intervals.append((j+1, str(q[1])))
    assert intervals == [(36, "84/169"), (38, "88/177")]
    print("Single-task deletions preserving both decisions", len(retail)-len(intervals), "of", len(retail))
    print("Exceptional retail rows and certified upper ends", intervals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cert", type=Path, default=CERT)
    args = parser.parse_args()
    groups = load()
    bundle = json.loads(args.cert.read_text(encoding="ascii"))
    assert bundle["panel_sha256"] == digest() == PANEL_SHA
    quickcheck.main()
    check_break_even()
    for d, expected in zip(DOMAINS, (3, 11, 9, 23)):
        n, q = rank(groups[d])
        assert n == q == expected
        print(d, "tasks", len(groups[d]), "variable triples", n, "contrast rank", q)
    pairwise_control()
    exceptions, ng = {}, 0
    print("Common law endpoints U B P, product, then taskwise U B P")
    for name, rows, k in cases(groups):
        m = len(rows[0][0])
        D, W = counts(rows, k)
        u, b, p = [bounds(bundle, name, D, W, k, m, typ) for typ in "UBP"]
        q = F(sum(W), sum(D))
        assert u[0] <= b[0] <= p[0] <= q <= p[1] <= b[1] <= u[1]
        simple, latin = schedules(m)
        assert scan(D, W, latin) == p
        assert assigned(D, W, k, m) == b
        z = scan(D, W, simple)
        if z != u:
            exceptions[name] = z, u
        ng += 1
        local = []
        if m == 4:
            local = taskwise(rows, k)
            for j, (l, h) in enumerate((u, b, p)):
                assert local[2*j] <= l <= h <= local[2*j+1]
        print(name, *map(str, u+b+p+(q,)+tuple(local)))
    assert 3*ng == 51
    assert set(exceptions) == {"pooled_G", "parity"}
    assert exceptions["pooled_G"] == ((F(39,287), F(20,99)), (F(39,287), F(119,589)))
    assert exceptions["parity"] == ((F(1,2), F(1,2)), (F(0), F(1)))
    print("Historical and control cases agree on B assignments and P Latin witnesses.")
    print("Two-permutation maps miss one pooled endpoint by", F(119,589)-F(20,99))
    print("Parity control has only 1/2 for two-permutation alignments, yet spans [0,1].")
    from hashlib import sha256
    bank = (CERT.parent / "banking.json").read_text(encoding="ascii").encode("ascii")
    assert sha256(bank).hexdigest() == "40545320bd64c7743198a338876020e297f89a937af68e3ab390b0b44d1e0c81"
    print("Banking 2026. U B P, product, minimum over 576 Latin squares")
    simple, latin = schedules(4)
    gap = {}
    for name, D, W, k in banking_cases():
        u, b, p = [bounds(bundle, name, D, W, k, 4, typ) for typ in "UBP"]
        q = F(sum(W), sum(D))
        assert u[0] <= b[0] <= p[0] <= q <= p[1] <= b[1] <= u[1]
        assert scan(D, W, simple) == u and assigned(D, W, k, 4) == b
        observed = scan(D, W, latin)
        assert p[0] <= observed[0] and p[1] == observed[1]
        if p[0] < observed[0]:
            gap[name] = observed[0]-p[0]
            assert gap[name]*F(sum(D), 4) == F(1, 2)
        print(name, *map(str, u+b+p+(q, observed[0])))
        ng += 1
    assert set(gap) == {"bank_CGQ_" + k for k in "CGQ"}
    assert len(bundle["bounds"]) == 3*ng == 87
    print("174 ratio certificates. One 2026 triple has three lower ends below every Latin schedule.")
    alignment_checks(groups)
    deletion(groups["retail"])
    trace(bundle, *counts(groups["retail"], 2))
    # The separate short transcript contains all 18 least-favorable tables.
    stream = StringIO()
    with redirect_stdout(stream):
        voice_retry.main()
    observed = stream.getvalue()
    assert observed == (CERT.parent / "voice_retry_results.txt").read_text(encoding="ascii")
    print("Voice 2026. 900 task opportunities and 3,600 scored trials.")
    print("Verified the entire voice_retry_results.txt transcript, including all 18 witness tables.")
    print("At quarter value, domain-only worst-case training gain +0.25, held-out total -4.")
    print(observed.rstrip().splitlines()[-1])
    stream = StringIO()
    with redirect_stdout(stream):
        voice_audit.run()
    observed = stream.getvalue()
    assert observed == (CERT.parent / "voice_audit_results.txt").read_text(encoding="ascii")
    print("Eight voice packages. 7,187 scored trials and 13 infrastructure errors.")
    print("Verified the extended full transcript including all audit schedules and sensitivity regions.")
    print(observed.rstrip().splitlines()[-1])
    import mobile
    import mobile_flow
    import mobile_mismatch
    import relabel
    mobile.run()
    mobile_flow.check()
    for exercise, filename in ((mobile_mismatch, "mobile_mismatch.txt"), (relabel, "relabel.txt")):
        computed = exercise.run()
        assert computed == (CERT.parent / filename).read_text(encoding="ascii")
        print("Verified", filename)
        print(computed.splitlines()[-1])
    print("PASS. All calculations are exact rational checks on the frozen panels.")


if __name__ == "__main__":
    main()
