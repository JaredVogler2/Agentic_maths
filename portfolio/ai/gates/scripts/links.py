"""Offline proof checks for the two-population, two-penalty December comparison.

All upper bounds are verified as explicit pair counts. No optimization library
or trust in the search algorithm is required. Denominators are cleared by
integer scaling. See UNLINKED.md for the extension from knots to all prices.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "evidence"
PANEL_SHA = "0df093ca40007d1fe27dc3f08db19f2ad6d5d6e4eadd9adbf6aa377f9a92f140"
CERT_SHA = "06eaf8f6efdaf336fa12fdfff0d26adc68bac7024e58979bedc4ffb554a5c7c9"
REV = "9826b62bc1ef4d00e70339c0d84a083d7e35ec79"
WEIGHTS = ((0, 1), (29, 14), (30, 13), (33, 14), (32, 13),
           (34, 13), (11, 4), (3, 1), (1, 0))
PRICES = ((0, 1), (1, 3), (1, 2), (1, 1), (1, 0))
# Scaled excess leads of the named sums of gates. Each row sums to a+b gates.
CORNERS = (
    {"P": (18, 12), "C": (31, -20)},
    {"RPPP": (55, 37), "RPPC": (69, 8), "RPCD": (83, -25), "RCCD": (95, -58)},
    {"RPP": (37, 25), "RPC": (51, -4), "RCD": (64, -38)},
    {"RP": (19, 13), "RC": (32, -17), "RD": (33, -20)},
    {"R": (0, 0)},
)


def read(name, digest):
    raw = (DATA / name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Checksum mismatch for " + name)
    return json.loads(raw)


def panel():
    data = read("links_panel.json", PANEL_SHA)
    assert data["revision"] == REV
    cuts = data["cuts"]
    assert set(cuts) == {"0", "1", "1/4", "3/28", "1/8", "4/25", "5/26", "7/15"}
    ranks = [cuts[s] for s in sorted(cuts, key=Fraction)]
    assert ranks == sorted(set(ranks)) and ranks[0] == 0
    labels = [cell[0] for cell in data["cells"]]
    assert labels == sorted(f"{l}/{d}" for l in ("en", "es", "hi", "ko", "pt", "zh")
                            for d in ("airline", "retail", "telecom"))
    flags = [[0] * 5 for _ in range(2)]
    missing = [0, 0]
    totals = [0] * 4
    for _, freq, left, right in data["cells"]:
        assert len(freq) == 4 and min(freq) >= 0 and sum(freq) == 50
        totals = [old + n for old, n in zip(totals, freq)]
        for side, rows in enumerate((left, right)):
            assert len({(s, k) for s, k, n in rows}) == len(rows)
            assert sum(n for s, k, n in rows) == 50
            for s, k, n in rows:
                assert len(s) == 5 and set(s) <= set("01?")
                assert type(n) is int and n > 0 and type(k) is int and -1 <= k <= cuts["1"]
                for i, bit in enumerate(s):
                    flags[side][i] += n * (bit == "?")
                missing[side] += n * (k < 0)
    assert totals == [732, 60, 63, 45]
    assert flags == [[5, 0, 11, 5, 6], [0, 0, 9, 0, 0]] and missing == [15, 92]
    return data


def profiles(data, side, binary=False, favorable=False):
    """Each cell gives two quotas and counts indexed by (N,X,I,S,M,U mask, rank)."""
    unknown = side if favorable else 1 - side
    for cell in data["cells"]:
        both, only_a, only_b, _ = cell[1]
        hist = Counter()
        for flags, rank, n in cell[2 + side]:
            bits = flags[0] + str(int(rank < 0)) + flags[1:]
            mask = sum((unknown if ch == "?" else int(ch)) << j for j, ch in enumerate(bits))
            if rank < 0:
                rank = unknown * data["cuts"]["1"]
            if binary:
                rank = int(rank > data["cuts"]["1/4"])
            hist[mask, rank] += n
        yield (both + (only_a, only_b)[side], both), hist


def supplies(data, side, p, q, binary=False):
    """Enumerate row classes. Duplicate independent full and shared supplies."""
    rows, quotas = [], []
    for layer, weight in enumerate((p, q)):
        if weight == 0:
            continue
        for counts, hist in profiles(data, side, binary):
            rows.extend((len(quotas), x, n * weight) for x, n in sorted(hist.items()))
            quotas.append(counts[layer] * weight)
    return rows, quotas


def components(mask, z, cuts):
    n, x, i, _, m, u = ((mask >> j) & 1 for j in range(6))

    def issue(lo, hi):
        threshold = "7/15" if not i else hi if u else lo
        return int(not (x or m) and z <= cuts[threshold])

    return (1 - n, 1 - x * i, issue("1/8", "3/28"), issue("5/26", "4/25"))


def gate_grid(cuts):
    grid = {(mask, z): components(mask, z, cuts)
            for mask, z in product(range(64), range(cuts["1"] + 1))}
    assert grid[0, 0] == (1, 1, 1, 1)
    for (mask, z), g in grid.items():
        if z:
            prev = grid[mask, z - 1]
            assert all(x >= y for x, y in zip(prev, g))
            if mask & 2:
                assert prev == g
        for j in range(6):
            after = grid[mask | (1 << j), z]
            assert all(x >= y for x, y in zip(g, after))
            if j == 0:
                assert g[1:] == after[1:]
            if j == 1:
                assert g[0] == after[0]
    return grid


def worst(data, grid, code):
    indices = tuple("RPCD".index(k) for k in code)
    scores = [0, 0]
    for side in (0, 1):
        for counts, hist in profiles(data, side):
            values = sorted((sum(grid[x][i] for i in indices) for x in hist.elements()),
                            reverse=bool(side))
            for j, quota in enumerate(counts):
                scores[j] += (1 - 2 * side) * sum(values[:quota])
    return tuple(scores)


def support(row, p, q):
    return max(p * full + q * shared for full, shared in row.values())


def lower(data):
    grid = gate_grid(data["cuts"])
    out = {}
    for (a, b), row in zip(PRICES, CORNERS):
        for code, point in row.items():
            assert len(code) == a + b and code.count("R") == a
            f, s = worst(data, grid, code)
            assert (f + 3 * (a + b) - 498 * a, s - 435 * a) == point
            out[code] = [f, s, a + b]
        # The same gate must attain the support at the two ends of every weight cone.
        for u, v in zip(WEIGHTS, WEIGHTS[1:]):
            assert any(u[0] * f + u[1] * s == support(row, *u)
                       and v[0] * f + v[1] * s == support(row, *v)
                       for f, s in row.values())
    return out


def requests():
    """Unique target pairings. a,b are interior search costs, not cap fractions."""
    for kind, weights in (("rate", WEIGHTS), ("binary", [(1, 0)])):
        for p, q in weights:
            term = ([support(row, p, q) for row in CORNERS] if kind == "rate" else
                    [18 * b + min(a, b) for a, b in PRICES])
            seen = set()
            for (a, b), (c, d), left, right in zip(PRICES, PRICES[1:], term, term[1:]):
                det = a * d - b * c
                assert det == -1
                dn = (left * d - right * b) // det
                nx = (right * a - left * c) // det
                assert dn >= 0 and nx >= 0
                if (dn, nx) in seen:
                    continue
                seen.add((dn, nx))
                key = f"{kind}:{p},{q}:{dn},{nx}"
                yield key, (kind, p, q, a + c, b + d, dn, nx)


def verify(data, req, pairs):
    kind, p, q, _, _, dn, nx = req
    (rows_a, quota_a), (rows_b, quota_b) = [
        supplies(data, i, p, q, kind == "binary") for i in (0, 1)]
    used, sent = (Counter(), Counter()), (Counter(), Counter())
    violations = Counter()
    assert pairs == sorted(pairs)
    assert len(set((i, j) for i, j, n in pairs)) == len(pairs)
    for i, j, count in pairs:
        assert type(i) is type(j) is type(count) is int and count > 0
        assert -1 <= i < len(rows_a) and 0 <= j < len(rows_b)
        for k, row_id, rows in ((0, i, rows_a), (1, j, rows_b)):
            used[k][row_id] += count
            if row_id >= 0:
                cell, _, cap = rows[row_id]
                assert used[k][row_id] <= cap
                sent[k][cell] += count
        ma, za = rows_a[i][1] if i >= 0 else (0, 0)
        mb, zb = rows_b[j][1]
        diff = mb & ~ma
        assert zb <= za and diff in (0, 1, 3)
        violations[diff] += count
    assert used[0][-1] == 3 * p
    assert sent[0] == Counter(dict(enumerate(quota_a)))
    assert sent[1] == Counter(dict(enumerate(quota_b)))
    assert sum(violations.values()) == 795 * p + 732 * q
    assert violations[1] + violations[3] == 498 * p + 435 * q + dn
    assert violations[3] == nx
    return [violations[i] for i in (0, 1, 3)]



def joint_boundary(data, verified):
    # Positive leads in both populations require a strictly positive support for
    # each of these four weight directions. Each is one verified upper certificate.
    constraints = []
    active = ("rate:32,13:135,732", "rate:11,4:30,261",
              "rate:1,0:2,31", "rate:1,0:0,33")
    for key in active:
        _, n_only, both = verified[key]
        p = int(key.split(":")[1].split(",")[0])
        constraints.append((n_only + both, both, 3 * p))
    assert constraints == [(21726, 732, 96), (7248, 261, 33), (500, 31, 3), (498, 33, 3)]
    # Boundary policy weights in order R, P, C, D. Remaining mass always passes.
    points = [(61, 0, 5, 3, 0), (811, 2, 2, 43, 2), (7849, 20, 0, 417, 20),
              (177, 1, 0, 0, 1), (166, 1, 0, 0, 0)]
    grid = gate_grid(data["cuts"])
    results = []
    for i, (h, r, p, c, d) in enumerate(points):
        code = "R" * r + "P" * p + "C" * c + "D" * d
        b = p + c + d
        assert 0 < r + b <= h
        if i:
            assert Fraction(r, h) > Fraction(points[i - 1][1], points[i - 1][0])
        vals = [n * r + x * b - t * h for n, x, t in constraints]
        assert min(vals) == 0 and all((v == 0) == (j in (i-1, i)) for j, v in enumerate(vals))
        full, shared = worst(data, grid, code)
        full -= 3 * (h - len(code))
        assert full == 0 and shared == [0, 0, 0, 415, 435][i]
        results.append([h, r, b, full, shared])
    return results

def run():
    if not __debug__:
        raise RuntimeError("Run without -O")
    data = panel()
    scores = lower(data)
    witnesses = read("links_certificates.json", CERT_SHA)
    assert set(witnesses) == {key for key, _ in requests()}
    checks = {key: verify(data, req, witnesses[key]) for key, req in requests()}
    return {"rank_grid_points": 64 * (1 + data["cuts"]["1"]),
            "boundary_denominator_caps_and_leads": joint_boundary(data, checks),
            "scaled_leads_and_divisor": scores, "paired_units_by_violation": checks,
            "nonzero_pair_counts": sum(map(len, witnesses.values()))}


if __name__ == "__main__":
    result = run()
    assert result == json.loads((DATA / "links.json").read_text())
    print("PASS", len(result["scaled_leads_and_divisor"]), "policies,",
          len(result["paired_units_by_violation"]), "upper certificates and",
          result["nonzero_pair_counts"], "nonzero pair counts")
