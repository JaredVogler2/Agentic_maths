"""Rebuild aggregate point tables from Kargi and Salinas (2026)."""
from argparse import ArgumentParser
from collections import defaultdict, Counter
from pathlib import Path
from urllib.request import urlopen
import csv, hashlib, io, json

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent/'evidence'
REVISION = '4608e45a522d3f569061ff462d7e4ee934c77d7f'
BASE = 'https://huggingface.co/datasets/kbora/SoftElo/resolve/'+REVISION+'/'
FILES = json.loads((HERE/'files.json').read_bytes())
FIELDS = 'battle_id source_id model_a model_b human_pref judge_pref shared_eligible judge'.split()


def read(file, columns, source):
    import pyarrow as pa
    import pyarrow.parquet as pq
    if source:
        raw = (source/file).read_bytes()
    else:
        with urlopen(BASE+file, timeout=90) as response:
            raw = response.read(8_000_000)
    assert hashlib.sha256(raw).hexdigest() == FILES[file], file
    return pq.read_table(pa.BufferReader(raw), columns=columns).to_pydict()


def load(size, source):
    names = sorted(p for p in FILES if p.startswith('data/lmarena'+size+'/'))
    ids = set(read('subsets/lmarena'+size+'_shared_valid.parquet', ['battle_id'], source)['battle_id'])
    assert (len(names), len(ids)) == {'100k':(8,18158), '140k':(7,18927)}[size]
    judges, votes, eligible, source_ids = [], {}, [], set()
    for k, name in enumerate(names):
        d = read(name, FIELDS, source)
        assert len(set(d['judge'])) == 1
        judges.append(d['judge'][0])
        active = set()
        for i, key in enumerate(d['battle_id']):
            if not d['shared_eligible'][i]:
                continue
            assert key not in active
            active.add(key)
            if key not in ids:
                continue
            src, a, b, h, j = (d[col][i] for col in FIELDS[1:6])
            assert a != b and h in (0, .5, 1) and j in (0,.25,.5,.75,1)
            # In the source zero means A wins. Count points for
            # the lexicographically first candidate, in quarter units.
            u, v = sorted((a, b))
            h, j = (int(4*(1-z if u == a else z)) for z in (h,j))
            if k == 0:
                assert src not in source_ids
                source_ids.add(src)
                votes[key] = [src, u, v, h, []]
            assert votes[key][:4] == [src, u, v, h] and len(votes[key][4]) == k
            votes[key][4].append(j)
        eligible.append(active)
    assert ids == set.intersection(*eligible) == set(votes)
    assert all(len(v[-1]) == len(names) for v in votes.values())
    return judges, sorted(votes.values())


def aggregate(judges, votes, weak):
    data = defaultdict(Counter)
    for _, u, v, h, js in votes:
        if weak == 'ties':
            js = [j if j in (0,4) else 2 for j in js]
        elif weak == 'direction':
            js = [0 if j<2 else 4 if j>2 else 2 for j in js]
        c = data[u,v]
        c['n'] += 1
        c['human'] += h
        c['lo'] += min(js)
        c['hi'] += max(js)
        for name, j in zip(judges, js):
            c[name] += j
    f = io.StringIO()
    w = csv.writer(f, lineterminator='\n')
    fields = ['n', 'human','lo','hi']+judges
    w.writerow(['first','second']+fields)
    for pair, counts in sorted(data.items()):
        w.writerow(list(pair)+[counts[key] for key in fields])
    return f.getvalue()


def results(source):
    for size in ('100k','140k'):
        judges, votes = load(size, source)
        from loss import export
        yield from export(size,judges,votes)
        from ballots import summaries
        for kind,text in zip(("patterns.csv","agreement.json"),summaries(judges,votes)):
            yield f"arena_{size}_{kind}",text
        for weak in ('ties','raw','direction'):
            yield f'arena_{size}_{weak}.csv', aggregate(judges, votes, weak)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument('--source-dir', type=Path)
    args.add_argument('--fetch', action='store_true')
    for fname, text in results(parser.parse_args().source_dir):
        assert (EVIDENCE/fname).read_text(encoding='utf-8') == text
        print('PASS', fname, hashlib.sha256(text.encode()).hexdigest())
