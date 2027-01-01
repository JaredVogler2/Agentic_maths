"""A short exact demonstration, independent of the linear-program certificates."""
from collections import Counter
from csv import DictReader
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O.")


def main():
    with (Path(__file__).parent / "evidence/panel.csv").open(encoding="ascii", newline="") as f:
        rows = [r for r in DictReader(f) if r["domain"] == "retail"]
    assert len(rows) == 114
    cells = list(product(range(4), repeat=3))
    D = {c: sum(r["C"][c[0]] == r["G"][c[1]] == "1" for r in rows) for c in cells}
    W = {c: sum(r["C"][c[0]] == r["G"][c[1]] == "1" and r["O"][c[2]] == "0"
                for r in rows) for c in cells}

    def check(law):
        assert min(law.values()) >= 0 and sum(law.values()) == 1
        for i, j in combinations(range(3), 2):
            mass = Counter()
            for t, p in law.items():
                mass[t[i], t[j]] += p
            assert len(mass) == 16 and set(mass.values()) == {F(1, 16)}
        eligible = sum(law[c]*D[c] for c in cells)
        assert eligible == F(185, 16)
        return sum(law[c]*W[c] for c in cells)/eligible

    product_law = {c: F(1, 64) for c in cells}
    assert check(product_law) == F(91, 185)
    print("Product recovery", check(product_law))
    for square, total in [("3102032120131230", 86), ("0123103232102301", 96)]:
        law = {(i, j, k): F(int(int(square[4*i+j]) == k), 16) for i, j, k in cells}
        assert check(law) == F(total, 185)
        print("Pairwise-independent witness", check(law))

    # A pair-additive part is fixed by the three two-way tables. The residual is binary.
    U = [[5, 6, 6, 5], [6, 8, 5, 6], [4, 7, 6, 6], [7, 8, 4, 8]]
    V = [[0, 0, 0, 0], [2, 1, 0, 1], [0, 0, 0, -1], [1, 1, -2, 0]]
    Z = [[-1, -1, 0, 0], [-2, -3, 0, 0], [-2, -1, 0, 0], [-2, -2, -1, 0]]
    residual = {W[i, j, k] - U[i][j] - V[i][k] - Z[j][k] for i, j, k in cells}
    assert residual == {0, 1}
    need = (F(1, 2) - check(product_law))*F(185, 16)
    assert need == F(3, 32)
    shifted = product_law.copy()
    for i, j, k in [(2, 0, 2), (2, 1, 0), (2, 3, 3), (3, 0, 3), (3, 1, 2), (3, 3, 0)]:
        shifted[i, j, k] -= F(1, 64)
        shifted[5-i, j, k] += F(1, 64)
    assert sum(abs(shifted[c]-product_law[c]) for c in cells)/2 == need
    assert check(shifted) == F(1, 2)
    print("PASS. Within P, minimum total variation to reach 1/2 is", need)

    # Planned mobile comparison. Compute the two seed designs directly.
    import json
    frame = json.loads((Path(__file__).parent / "evidence/mobile_scores.json").read_text("ascii"))
    scored = frame["AndroidWorld"]
    assert len(scored) == 116
    eligible = rescued = cells_d = cells_r = 0
    for _, _, _, d, m, g, _ in scored:
        for a, b, c in zip(d, m, g):
            if a == b == "0":
                eligible += 1
                rescued += int(c)
        pair = d.count("0")*m.count("0")
        cells_d += 3*pair
        cells_r += pair*g.count("1")
    assert (eligible, rescued, cells_d, cells_r) == (91, 14, 774, 140)
    q = F(rescued, eligible)
    r = F(cells_r, cells_d)
    assert q < r < F(1, 4)
    print("PASS. Primary mobile rates", q, "and", r, "both below one quarter.")


if __name__ == "__main__":
    main()
