"""Full offline retest. Compare exact cuts with independently constructed flows."""
from itertools import product
from hashlib import sha256
from collections import Counter
from fractions import Fraction as F
import csv
import io
import json
import random
import subprocess
import sys

from network import ROOT, M, E, CUTS, W, Cell, Panel, cells
from projection import verify


def testpanel(p):
    gaps = {S: p.gap(S) for S in CUTS}
    g = max(F(0), max(gaps.values()))
    tv, first = p.complete()
    assert tv == g == p.check_completion(first)
    return tv, first, gaps


def experiments():
    small = 0
    # Each pair in a four-model single round has four possibilities.
    # In state 0, judge and human agree on a split. In state 1 the
    # human score is absent. In states 2 and 3 they disagree completely.
    # The remaining two model nodes are isolated.
    edges = ['AC', 'AD', 'AG', 'CD', 'CG', 'DG']
    states = [('T', 0, 1, 0), ('W', 0, 0, 0), ('W', 0, 0, 1), ('L', 1, 0, 0)]
    for v in product(range(4), repeat=6):
        p = Panel([Cell(1, 1, e, *states[x]) for e, x in zip(edges, v)])
        tv, first = p.complete()
        # In this subfamily an optimal integral completion always exists.
        # Test this claim independently by enumerating outcomes.
        best = 100
        for t in product((0, 1), repeat=v.count(1)):
            outcomes = iter(t)
            shares = {e: p.fixed[e] + (next(outcomes) if p.cap[e] else 0) for e in E}
            best = min(best, p.check_completion(shares))
        assert tv == best == max(p.gap(s) for s in CUTS if set(s) <= set('ACDG'))
        small += 1
    rnd = random.Random(30120)
    for n in range(256):
        rows = [Cell(i//len(E), 1, rnd.choice(E), rnd.choice('WTLI'),
                     *([0]*3 if rnd.random() < 0.35 else [rnd.randrange(4) for _ in range(3)]))
                for i in range(1 + rnd.randrange(100))]
        testpanel(Panel(rows, flexible=bool(n % 2)))
    return small


def analyze():
    table = cells()
    assert sha256((ROOT/'scores.csv').read_bytes()).hexdigest() == (
        '4652e85a0ceb1c1fe383c5c113057c698071bbf473acea9db4d53bc004643dc8')
    assert len(table) == 2400 and sum(c.count for c in table) == 3355
    assert Counter(c.count for c in table) == {0:586, 1:853, 2:561, 3:271, 4:92, 5:25, 6:10, 7:2}
    assert Counter(c.label for c in table) == {'W':929, 'L':871, 'I':380, 'T':220}
    p = Panel(table)
    assert all(0 < p.fixed[e] <= p.fixed[e]+p.cap[e] < p.n[e] for e in E)
    assert all(0 < p.auto[e] < p.n[e] for e in E)
    assert all(p.n[e] == 160 for e in E)
    tv, first, gaps = testpanel(p)
    assert tv == F(353, 8) and max(gaps, key=gaps.get) == 'CG'
    assert p.j['G'] == 686 and gaps['G'] == F(2411, 60)
    assert p.j['G'] - gaps['G'] == F(38749, 60)
    assert sum(g > 0 for g in gaps.values()) == 6
    # Missing human calls scored as the automatic judge is one feasible completion.
    same = Counter()
    for c in table:
        same[c.e] += c.human()[0] if c.count else c.auto
    p.check_completion(same)
    assert all(sorted(v, key=v.get, reverse=True) == list('GCDVAL')
               for v in [p.totals(same), p.j])
    assert len(set(p.totals(same).values())) == 6
    # Losing all the information within a covered cell except the observed range.
    sensitivity = {}
    short = {q: [r for r in table if r.q == q] for q in range(81,161)}
    for name, panel in [
        ('full', p), ('favorable_observed_rater', Panel(table, flexible=True)),
        ('non_G', Panel([c for c in table if 'G' not in c.e])),
        ('G_only', Panel([c for c in table if 'G' in c.e])),
        ('turn_1', Panel([c for c in table if c.turn == 1])),
        ('turn_2', Panel([c for c in table if c.turn == 2])),
        ('delete_21', Panel([r for r in table if r.q not in W['remove_questions']])),
        ('edit_151', Panel(table, edits=W['relabeled_calls_first_to_second']))]:
        loss, y, diag = testpanel(panel)
        sensitivity[name] = {'distance':str(loss), 'first_points':{k:str(v) for k,v in y.items()},
                             'binding_positive_sets':[s for s,v in diag.items() if v == loss and loss > 0]}
        if name in ['delete_21','edit_151']:
            assert loss == 0
            assert all(0 < panel.auto[e] < panel.n[e] for e in E)
            assert all(0 < panel.fixed[e] <= panel.fixed[e]+panel.cap[e] < panel.n[e] for e in E)
    assert sensitivity['favorable_observed_rater']['distance'] == '1/2'
    assert sensitivity['non_G']['distance'] == '281/30'
    for q in W['remove_questions']:
        assert Panel([r for r in table if r.q == q or r.q not in W['remove_questions']]).complete()[0] > 0
    for e, z in W['relabeled_calls_first_to_second'].items():
        edits = dict(W['relabeled_calls_first_to_second'])
        edits[e] -= (1 if z > 0 else -1)
        assert Panel(table, edits=edits).complete()[0] > 0
    # Leave-one-out robustness with no stationarity assumptions.
    question_rows = []
    for q in short:
        r = Panel(short[q])
        leave = Panel([x for x in table if x.q != q])
        d, _, gc = testpanel(leave)
        assert all(gc[S] == gaps[S]-r.gap(S) for S in CUTS)
        assert d > 0
        question_rows.append([q, str(r.gap('G')), str(r.gap('CDGV')),
                              str(3*r.gap('G')+2*r.gap('CDGV')), str(d)])
    lo, hi, radius = verify(p)
    print('Flow distance, missing human scores unrestricted:', tv, 'points')
    print('Projection KL sum in [%.8f, %.8f] nats (outward rounded)' %
          ((lo*10**8//1)/10**8, (-(-hi*10**8//1))/10**8))
    print('The same complete strict rank order is attainable. All 80 leave-one-out checks passed.')
    output = {}
    for name, headers, rows in [
        ('models', ['model','judge','observed','ceiling','impute_judge'],
         [[x, p.j[x], p.obs[x], p.j[x]-gaps[x], p.totals(same)[x]] for x in M]),
        ('cuts',['set','gap'],list(gaps.items())),
        ('questions',['question','G','CDGV','weighted','distance_if_dropped'],question_rows),
        ('pairs',['pair','judge','fixed_first','missing','inconsistent'],
         [[e,p.auto[e],p.fixed[e],p.cap[e],p.inc[e]] for e in E])]:
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator='\n')
        writer.writerow(headers)
        writer.writerows(rows)
        output[name+'.csv'] = buf.getvalue()
    output['flows.json'] = json.dumps(sensitivity, sort_keys=True, indent=2)+'\n'
    return output


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    subprocess.run([sys.executable, '-B', str(ROOT.parent/'mt_check.py')], check=True)
    subprocess.run([sys.executable, '-B', str(ROOT.parent/'arena'/'checks.py')], check=True)
    for script in ('disagreement','histogram','signature'):
        subprocess.run([sys.executable, '-B', str(ROOT.parent/'arena'/(script+'.py'))], check=True)
    for script in ('solve', 'retest', 'sharp', 'hardness', 'blocks', 'nine', 'small', 'frontier', 'uniform'):
        subprocess.run([sys.executable, '-B', str(ROOT.parent/'judgment'/(script+'.py'))], check=True)
    for name, record in analyze().items():
        assert (ROOT/name).read_text(encoding='ascii') == record, name
    subprocess.run([sys.executable,'-B',str(ROOT.parent/'robot'/'replay.py')],check=True)
    small = experiments()
    print('PASS exact flow, dual bounds, witnesses, all evidence,', small, 'small panels and 256 generated panels.')
