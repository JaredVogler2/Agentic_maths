"""Rebuild the CC BY 4.0 numeric table from two pinned Parquet files.

Use python extract.py --fetch or python extract.py --source-dir DIRECTORY.
Requires pyarrow. Never changes the archived evidence. No user text is printed.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import csv, hashlib, io
from urllib.request import urlopen

REV = 'f7d2896d2cc5d80f8b55c2bbc722613555233c25'
BASE = 'https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/resolve/' + REV + '/data/'
FILES = {
    'gpt4_pair': ('gpt4_pair-00000-of-00001-c0b431264a82ddc0.parquet',
                  '57068327ffb5f8fddb15fedbbfe40b26fe862da2326331e5cf64a42320a00e71'),
    'human': ('human-00000-of-00001-25f4910818759289.parquet',
              '4877bc46a40929f4082c3c79593700fb897b1d6c7f4c473032694a01322f5769')
}
NAMES = ('alpaca-13b', 'claude-v1', 'gpt-3.5-turbo', 'gpt-4', 'llama-13b', 'vicuna-13b-v1.2')
CODES = 'ACDGLV'
ARTIFACT = Path(__file__).resolve().parent / 'evidence' / 'scores.csv'


def read_table(kind, source):
    import pyarrow.parquet as pq
    import pyarrow as pa
    name, digest = FILES[kind]
    if source:
        p = source / name
        if not p.is_file():
            p = source / (kind + '.parquet')
        data = p.read_bytes()
    else:
        with urlopen(BASE + name, timeout=90) as response:
            data = response.read(2_000_000)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('unexpected file hash for ' + name)
    for r in pq.read_table(pa.BufferReader(data)).to_pylist():
        key = r['question_id'], r['turn']
        u, v = sorted('ab', key=lambda k: NAMES.index(r['model_' + k]))
        pair = ''.join(CODES[NAMES.index(r['model_' + k])] for k in (u, v))
        value = {'model_' + u: 'W', 'model_' + v: 'L', 'tie': 'T',
                 'tie (inconsistent)': 'I'}[r['winner']]
        yield (*key, pair), value, [r['conversation_' + k] for k in (u, v)]


def converted(source):
    counts, judges, reference = {}, {}, {}
    for key, val, dialogs in read_table('gpt4_pair', source):
        assert key not in reference and all(len(d) == 4 for d in dialogs)
        counts[key] = Counter()
        judges[key] = val
        reference[key] = dialogs
    assert len(reference) == 2400
    for key, val, dialogs in read_table('human', source):
        assert val in 'WTL' and reference[key] == dialogs, key
        counts[key][val] += 1
    assert sum(sum(t.values()) for t in counts.values()) == 3355
    assert sum(bool(t) for t in counts.values()) == 1814
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator='\n')
    out.writerow(('question', 'turn', 'pair', 'auto', 'wins', 'ties', 'losses'))
    for key in sorted(reference):
        out.writerow((*key, judges[key], *(counts[key][v] for v in 'WTL')))
    return buf.getvalue().encode('ascii')


def main():
    parser = ArgumentParser(description=__doc__)
    m = parser.add_mutually_exclusive_group(required=True)
    m.add_argument('--fetch', action='store_true')
    m.add_argument('--source-dir', type=Path)
    parser.add_argument('--copy', type=Path, help='write an additional verified copy to a new file')
    args = parser.parse_args()
    data = converted(args.source_dir)
    assert data == ARTIFACT.read_bytes()
    if args.copy:
        with args.copy.open('xb') as out:
            out.write(data)
    print('PASS paired responses identical in all 3,355 rows, numeric table identical')
    print('SHA-256', hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main()
