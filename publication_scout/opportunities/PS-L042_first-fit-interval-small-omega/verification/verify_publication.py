#!/usr/bin/env python3
"""Reproduce the finite FF(2..4) certificates. No network or Python dependencies.

Run: python3 verification/verify_publication.py [--quick]
Full mode regenerates and checks the 4,876,733-state invariant (several minutes,
roughly 1 GB RAM). Quick mode DOES NOT certify FF(4)'s upper bound.
This gate checks computation, not novelty or the proof of Lemma C.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(args, expected=0, marker=None):
    p = subprocess.run([str(x) for x in args], text=True, capture_output=True,
                       timeout=1200)
    output = p.stdout + p.stderr
    if p.returncode != expected or (marker and marker not in output):
        raise RuntimeError(f"unexpected result {args}: code={p.returncode}\n{output}")
    print(output.strip(), flush=True)
    return output


def lower(path):
    d = json.loads(path.read_text())
    intervals = [(Fraction(a), Fraction(b)) for a, b in d['intervals']]
    if not intervals or any(a > b for a, b in intervals):
        raise ValueError('invalid intervals')
    colours = []
    events = []
    for i, (a, b) in enumerate(intervals):
        forbidden = {colours[j] for j, (c, e) in enumerate(intervals[:i])
                     if max(a, c) <= min(b, e)}
        colour = 1
        while colour in forbidden:
            colour += 1
        colours.append(colour)
        events.extend([(a, 0), (b, 1)])  # starts before ends: closed intervals
    active = omega = 0
    for _, kind in sorted(events):
        active += 1 if kind == 0 else -1
        omega = max(omega, active)
    if omega != d['w'] or max(colours) != d['k']:
        raise ValueError('lower-bound certificate failed')
    print(f"LOWER {path.name}: n={len(intervals)} clique={omega} FF={max(colours)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true')
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix='ff-publication-') as tmp:
        tmp = Path(tmp)
        checker, search = tmp/'checker', tmp/'search'
        run(['gcc', '-O3', '-std=c11', ROOT/'verification/check_invariant.c', '-o', checker])
        run(['g++', '-O3', '-std=c++17', ROOT/'work/A2_automaton/ffauto.cpp', '-o', search])
        for name in ('w2k4.json', 'w3k7.json', 'w4k11_min.json'):
            lower(ROOT/'verification/certs'/name)
        cases = [(2, 5, 66), (3, 8, 7057)]
        if not args.quick:
            cases.append((4, 12, 4876733))
        for w, k, count in cases:
            cert = tmp/f'w{w}k{k}.txt'
            run([search, w, k, 6000000, 0, cert], marker=f'REJECT visited_states={count} expanded={count}')
            run([checker, w, k, cert], marker='INVARIANT OK')
            print(f'SHA256 w{w}k{k} {hashlib.sha256(cert.read_bytes()).hexdigest()}', flush=True)
        # Validly encoded corrupt invariants must fail a mathematical gate (exit 1).
        source = (tmp/'w3k8.txt').read_text().splitlines()
        for name, lines in [('missing', source[1:]), ('accepting', source+['1 1:0'])]:
            path = tmp/(name+'.txt'); path.write_text('\n'.join(lines)+'\n')
            run([checker, 3, 8, path], expected=1, marker='FAIL')
        # Malformed inputs must reject cleanly, never crash or appear certified.
        for i, text in enumerate(['', '2 1:0\n', '0 1:0 1:0\n', '0 1:0 junk\n',
                                  '0 9:0\n', '0 2:2\n', '0 1;0\n']):
            path = tmp/f'malformed{i}.txt'; path.write_text(text)
            run([checker, 3, 8, path], expected=2, marker='BAD INPUT')
        run([checker], expected=2, marker='BAD INPUT')
        run([checker, 3, 17, tmp/'w3k8.txt'], expected=2, marker='BAD INPUT')
        run([checker, 3, 8, tmp/'absent.txt'], expected=2, marker='BAD INPUT')
        # Positive controls prevent a reject-everything search from passing.
        for w, k in [(1, 1), (2, 4), (3, 7)]:
            run([search, w, k, 6000000, 0], marker=f'w={w} k={k} ACCEPT')
        print('QUICK PASS (FF(4) upper bound NOT checked)' if args.quick else
              'FULL PASS: lower bounds and unrestricted invariants certify FF(2)=4, FF(3)=7, FF(4)=11, conditional on Lemma C', flush=True)


if __name__ == '__main__':
    main()
