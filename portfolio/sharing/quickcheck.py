"""Jared Vogler research program. First checks for academic review.

Run this standalone file with Python 3.10 or later, without -O. No third-party packages,
data files or network connection are needed. Uses integer and rational comparisons.
Printed decimals are for orientation. These finite examples do not establish
the general statements or priority. Generated with OpenAI Codex.
"""
from fractions import Fraction as F
if not __debug__:
    raise SystemExit("Enable assertions by running Python without -O.")


def sharing():
    """14C. Solve the four original mean equations by rational elimination."""

    def means(weights):
        mat = []
        for i, a in enumerate(weights):
            w = [F(b, 8 * (a + b)) for b in weights]
            row = [-v for v in w]
            row[i] += 1 - sum(w)
            mat.append(row + [F(1)])
        for i in range(4):
            mat[i] = [q / mat[i][i] for q in mat[i]]
            for j in range(4):
                if j != i:
                    mat[j] = [q - mat[j][i] * v for q, v in zip(mat[j], mat[i])]
        return [r[-1] for r in mat]

    goal = [F(64, (8 - i) * (7 - i)) + F(1, 1000) for i in range(4)]

    def test(n):
        return [v <= g for v, g in zip(means([n, 108850, 356, 1]), goal)]

    assert all(test(41556693))
    assert not all(test(41556692))
    return "weights (41556693,108850,356,1) pass, reducing just the first by one fails"


if __name__ == "__main__":
    print(sharing())
