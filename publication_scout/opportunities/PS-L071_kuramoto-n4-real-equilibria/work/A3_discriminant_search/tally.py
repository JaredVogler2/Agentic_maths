"""Tally exact screened-evaluation counts from runs/**/*.summary.json and the probe file -> budget_table.md"""
import json, glob, os
rows = []; tot = {}; grand = 0
for f in sorted(glob.glob('runs/**/*.summary.json', recursive=True)):
    d = json.load(open(f))
    h = {int(k): v for k, v in d['hist'].items()}
    rows.append('| %s | %s | %s | %s | %.0f | %d | %d | %d | %d | %d |' % (
        os.path.relpath(f, 'runs'), d['strategy'], d.get('obj', 'lex'), d['space'], d['seconds'], d['screened_evaluations'],
        d['attempted'], d['failed'], h.get(18, 0), h.get(20, 0)))
    tot[d['space']] = tot.get(d['space'], 0) + d['screened_evaluations']; grand += d['screened_evaluations']
for f in glob.glob('runs/probe_F02_*.json'):
    d = json.load(open(f)); n = d['evaluations']
    rows.append('| %s | (1+1) elitist from F02 + P-probe | lex | signedP | 90 | %d | %d | - | - | 0 |' % (os.path.relpath(f, 'runs'), n, n))
    tot['signedP'] = tot.get('signedP', 0) + n; grand += n
out = ['| run | strategy | objective | space | seconds | screened | attempted | failed | #screened with 18 | #screened with 20 |',
       '|---|---|---|---|---|---|---|---|---|---|'] + rows + ['', 'Totals by space: ' + json.dumps(tot), 'Grand total screened evaluations: %d' % grand,
       'Note: counts with 18/20 are screening counts (numerical); only the instances in cert/ are certified.']
open('budget_table.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
