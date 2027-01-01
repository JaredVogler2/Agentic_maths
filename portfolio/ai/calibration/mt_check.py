"""A stand-alone check of both integer thresholds using only CSV and rational sums."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from math import ceil
import csv
import json

if not __debug__:
    raise SystemExit("Run with assertions enabled")
root = Path(__file__).resolve().parent / 'evidence'
with (root / 'scores.csv').open(encoding='ascii', newline='') as r:
    data = list(csv.DictReader(r))
witness = json.loads((root / 'witnesses.json').read_bytes())
questions = set(range(81, 161))
models = 'ACDGLV'
pairs = [''.join(x) for x in combinations(models, 2)]
assert len(data) == 2400
assert {(int(r['question']), int(r['turn']), r['pair']) for r in data} == {
    (q, t, p) for q in questions for t in (1, 2) for p in pairs}
# Accumulate each oriented crossing's excess over the maximum human points.
by_q = defaultdict(lambda: defaultdict(F))
ambiguous = defaultdict(int)
for row in data:
    q, pair, code = int(row['question']), row['pair'], row['auto']
    w, t, l = map(int, (row['wins'], row['ties'], row['losses']))
    s = {'W': 1, 'L': 0, 'T': F(1, 2), 'I': F(1, 2)}[code]
    n = w + t + l
    ambiguous[pair] += code == 'I'
    by_q[q][pair] += s - (F(2*w+t, 2*n) if n else 1)
    by_q[q][pair[::-1]] += 1 - s - (F(2*l+t, 2*n) if n else 1)


def gap(S, q):
    return sum(by_q[q][u+v] for u in S for v in models if v not in S)


def total(S):
    return sum(gap(S, q) for q in questions)


chain = ['G', 'CG', 'CDGV']
assert [total(S) for S in chain] == [F(2411, 60), F(353, 8), F(1393, 40)]
print('Excess in points for G, CG and CDGV:', *(total(S) for S in chain))
# Any 20 deletions leave a positive nonnegative combination of constraints.
d = sorted((3*gap('G', q) + 2*gap('CDGV', q) for q in questions), reverse=True)
assert d[19] > 0 and sum(d[20:]) == F(41, 60)
print('For at most 20 questions, weighted residual >=', sum(d[20:]))
# One edit can help several adjacent cuts. Subtract every possible extra use.
required = [ceil(2*total(S)) for S in chain]
overlap = [sum(ambiguous[u+v] + ambiguous[v+u] for u in a for v in models if v not in b)
           for a, b in zip(chain, chain[1:])]
assert required == [81, 89, 70] and overlap == [50, 39]
assert sum(required)-sum(overlap) == 151
print('Required crossings', required, 'minus possible overlaps', overlap)
# Sufficient by the cut theorem. Positive signed edits move half a point
# from the first to the second model on that many inconsistent calls.
R = set(witness['remove_questions'])
z = witness['relabeled_calls_first_to_second']
assert len(R) == 21 and R <= questions
assert all(p in pairs and abs(k) <= ambiguous[p] and type(k) is int for p, k in z.items())
assert sum(abs(k) for k in z.values()) == 151
for k in range(1, 6):
    for S in combinations(models, k):
        assert sum(gap(S, q) for q in questions-R) <= 0
        moved = sum(F(n, 2)*((u in S)-(v in S)) for (u, v), n in z.items())
        assert total(S) <= moved
print('PASS all 62 cuts for each witness. Exact minima 21 questions or 151 calls.')
