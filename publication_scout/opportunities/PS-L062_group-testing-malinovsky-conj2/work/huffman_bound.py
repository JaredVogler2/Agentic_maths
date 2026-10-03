"""Reproduce Malinovsky 2020 Comment 1(d): expected length of the optimal prefix (Huffman) code over the 2^4 outcomes
for q = (0.62, 0.62, 0.65, 0.68) is 3.7977344."""
import heapq
from fractions import Fraction as F
from itertools import product
q = [F(62,100), F(62,100), F(65,100), F(68,100)]
w = []
for x in product((0,1), repeat=4):
    r = F(1)
    for xi, qi in zip(x, q): r *= (1-qi) if xi else qi
    w.append(r)
h = list(w); heapq.heapify(h); cost = F(0)
while len(h) > 1:
    a = heapq.heappop(h); b = heapq.heappop(h); cost += a + b; heapq.heappush(h, a + b)
print("checked", len(w), "outcomes; Huffman expected length =", cost, "=", float(cost), "(paper: 3.7977344)")
