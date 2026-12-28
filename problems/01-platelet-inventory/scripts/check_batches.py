"""Check paired cost summaries and aggregate with equal weights."""
import csv
from decimal import Decimal as D
from itertools import product
from statistics import mean
import sys

def report(label, data):
    print(label, len(data), sum(v < 0 for v in data), sum(v == 0 for v in data),
          sum(v > 0 for v in data), format(mean(data), '.6f'))

grid = list(product([10, 100], [5, 20, 80], [0, 1, 2, 4, 8, 16]))
offsets = (600, 800, 1000)
cost = {}
for row in csv.DictReader(sys.stdin):
    k = tuple(int(row[s]) for s in ['setup', 'expiry', 'mult', 'offset', 'batch'])
    assert k not in cost and D(row['paired_se']) >= 0
    cost[k] = D(row['delta'])
    assert abs(D(row['repaired']) - D(row['original']) - cost[k]) <= D('0.000000015')
assert len(cost) == 216
pairs = {(g,o): [cost[g+(o,b)] for b in (1,2)] for g in grid for o in offsets}
print('group n lower tied higher mean_delta')
report('batch1', [x for x,y in pairs.values()])
report('batch2', [y for x,y in pairs.values()])
report('pooled', [mean(v) for v in pairs.values()])
print('lower on both',sum(max(v)<0 for v in pairs.values()))
print('higher on both',sum(min(v)>0 for v in pairs.values()))
for e in [5,20,80]:
    report(f'expiry{e}', [mean(v) for (g,o),v in pairs.items() if g[1]==e])
    for o in offsets:
        report(f'expiry{e}-offset{o}', [mean(pairs[g,o]) for g in grid if g[1]==e])
report('settings', [mean(mean(pairs[g,o]) for o in offsets) for g in grid])
print('settings lower in all six comparisons',sum(
    all(max(pairs[g,o])<0 for o in offsets) for g in grid))
