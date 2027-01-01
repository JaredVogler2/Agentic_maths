"""Independent release of the four-flag cell analysis on the December panel."""
from collections import Counter
from fractions import Fraction
import json

if __package__:
    from . import links, links_solve
else:
    import links
    import links_solve

# populations use the same order as links.profiles, full then shared
SPEC = ((-3, 63, 41), (0, 77, 6))
ANCHORS = 51


def collapse(data, population):
    rows = []
    for side in (0, 1):
        arm = []
        for quotas, profiles in links.profiles(data, side):
            hist = Counter()
            for (m, z), k in profiles.items():
                hist[m >> 2] += k
            arm.append((quotas[population], hist))
        rows.append(arm)
    return rows


def graph(rows):
    g = links_solve.Network()
    glob = {}
    for cell, ((a, left), (b, right)) in enumerate(zip(*rows)):
        src, dst = g.node(("A", cell)), g.node(("B", cell))
        g.add(g.start, src, 0, a)
        g.add(dst, g.end, 0, b)
        local = {}
        for m in sorted({0} | set(left) | set(right)):
            v = g.node(("global", m))
            u = g.node(("cell", cell, m))
            glob[m, 0], local[m, 0] = v, u
            g.add(u, v, 1, links_solve.INF)
            g.add(v, u, 0, links_solve.INF)
            idx = 16 * cell + m
            if left[m]:
                g.add(src, u, 0, left[m], idx)
            if right[m]:
                g.add(u, dst, 0, right[m], idx)
        links_solve.add_order(g, local, {0: 0})
    links_solve.add_order(g, glob, {0: 0})
    for cell in range(len(rows[0])):
        g.add(g.start, g.ids["cell", cell, 0], 0, ANCHORS, -cell - 1)
    return g


def search(rows, cutoff=None):
    g = graph(rows)
    while True:
        d = g.distances()
        if d[g.end] == links_solve.INF or (cutoff and d[g.end] >= cutoff):
            break
        g.augment(d)
    return g


def gate(rows, q):
    g = search(rows, q)
    g.add(g.start, g.end, q, 1)
    d = g.distances()
    assert d[g.end] == q
    terms = {k[1:]: q - d[i] for k, i in g.ids.items() if k[0] == "cell"}
    # Extend the rule to every mask in each cell by the maximum formula.
    return [[max([0] + [v - int(j != k) for (j, u), v in terms.items() if not m & ~u])
             for m in range(16)] for k in range(len(rows[0]))]


def select(rows):
    chosen = [[Counter() for _ in arm] for arm in rows]
    for i, j, count in search(rows).decompose():
        if i >= 0:
            chosen[0][i // 16][i % 16] += count
        chosen[1][j // 16][j % 16] += count
    for side in (0, 1):
        for cell, (quota, hist) in enumerate(rows[side]):
            tab = chosen[side][cell]
            for m in sorted(hist, key=lambda u: (u.bit_count(), u), reverse=not side):
                tab[m] += min(quota - sum(tab.values()), hist[m] - tab[m])
    return [[[q, a] for (q, _), a in zip(arm, picks)] for arm, picks in zip(rows, chosen)]


def find():
    out, prior = [], None
    for k in range(2):
        base = collapse(links.panel(), k)
        rows = base if prior is None else [
            [(q, selected) for (q, _), (_, selected) in zip(arm, old)]
            for arm, old in zip(base, prior)]
        prior = select(rows)
        out.append({"chosen": [[[h[v] for v in range(16)] for _, h in arm] for arm in prior],
                    "pairs": [search(prior, q).decompose() for q in (None, 2)],
                    "gates": [gate(base, q) for q in (2, 1)]})
    return out


def check(data, cert):
    """Direct primal and dual checks, requiring no invocation of the solver."""
    assert len(cert) == 2
    result = []
    for k, (d, c1, c2) in enumerate(SPEC):
        base = collapse(data, k)
        n, m = [sum(q for q, _ in row) for row in base]
        assert d == n - m
        chosen = cert[k]["chosen"]
        for side in (0, 1):
            for t, (quota, hist) in enumerate(base[side]):
                counts = chosen[side][t]
                assert len(counts) == 16 and sum(counts) == quota
                for v, count in enumerate(counts):
                    assert type(count) is int and 0 <= count <= hist[v]
                    if k:
                        assert count <= cert[0]["chosen"][side][t][v]
        assert len(cert[k]["pairs"]) == 2
        for ix, pairs in enumerate(cert[k]["pairs"]):
            used = [Counter(), Counter()]
            size = cost = 0
            for i, j, x in pairs:
                assert type(i) is type(j) is type(x) is int
                assert -18 <= i < 16 * 18 and 0 <= j < 16 * 18 and x > 0
                for side, idx in enumerate((i, j)):
                    used[side][idx] += x
                    cap = ANCHORS if idx < 0 else chosen[side][idx // 16][idx % 16]
                    assert used[side][idx] <= cap
                ta, ma = (-i - 1, 0) if i < 0 else divmod(i, 16)
                tb, mb = divmod(j, 16)
                assert mb & ~ma == 0
                size += x
                cost += x * (ta != tb)
            assert (size, cost) == ((m, c1 + 2 * c2), (m - c2, c1))[ix]
        assert len(cert[k]["gates"]) == 2
        for q, g in zip((2, 1), cert[k]["gates"]):
            assert len(g) == 18 and all(len(t) == 16 and t[0] == q for t in g)
            for v in range(16):
                credits = [r[v] for r in g]
                assert all(type(i) is int and 0 <= i <= q for i in credits)
                assert max(credits) - min(credits) <= 1
                assert all(r[v] >= r[v | (1 << j)] for r in g for j in range(4))
            lead = 0
            for side, arm in enumerate(base):
                for t, (quota, hist) in enumerate(arm):
                    values = sorted((g[t][v] for v in hist.elements()), reverse=bool(side))
                    lead += (1 - 2 * side) * sum(values[:quota])
            assert lead == d * q + c1 + min(q, 2) * c2
        result.append([d, c1, c2, str(Fraction(-d, c1 + 2 * c2))])
    return result



def ideals(d):
    # Split an ideal by its last bit. The adverse slice is a subset of the clear slice.
    if not d:
        yield 0
        yield 1
        return
    lower = list(ideals(d - 1))
    for clear in lower:
        for bad in lower:
            if not bad & ~clear:
                yield clear | (bad << (1 << (d - 1)))


def favorable(data):
    arms = [list(links.profiles(data, i, favorable=True)) for i in (0, 1)]
    target = sum(1 << m for m in range(16) if not m & 1 and m & 6 != 6)
    records = {}
    for gate in ideals(4):
        if not gate:
            continue
        leads = [0, 0]
        for i, arm in enumerate(arms):
            for counts, hist in arm:
                passes = sum(n for (m, z), n in hist.items() if gate >> (m >> 2) & 1)
                for k, quota in enumerate(counts):
                    leads[k] += min(passes, quota) if i == 0 else -max(0, quota + passes - 50)
        records[gate] = leads
    assert len(records) == 167
    assert records[target] == [max(t) for t in zip(*records.values())] == [166, 212]
    return records[target]

def run():
    if not __debug__:
        raise RuntimeError("Run without -O")
    cert = json.loads((links.DATA / "links_cells.json").read_text())
    out = check(links.panel(), cert)
    assert check(links.panel(), find()) == out
    return {"curves": out, "favorable": favorable(links.panel())}


if __name__ == "__main__":
    print("PASS both four-flag curves, common nested assignments and fresh search", run())
