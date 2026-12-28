"""Paired policy training for the eight-day simulation. NumPy and C++17.
For research software validation only. Requires inventory_m8.py alongside.
"""
import argparse
import csv
import json
from pathlib import Path
import ctypes as ct
from tempfile import TemporaryDirectory
import subprocess
import numpy as np
from inventory_m8 import Q, SIZES, PROB, cumulative_probs


def feature(setup):
    # Replicate the archived auxiliary value iteration, including the
    # transition that only retains leftovers of the current order.
    mass = np.zeros((7, 21))
    mass[:, 0] = PROB**SIZES
    for j in range(1, 20):
        mass[:, j] = mass[:, j-1] * (SIZES + j - 1) * (1-PROB) / j
    mass[:, -1] = 1-mass.sum(axis=1)
    s, q, d = Q[:, None, None], Q[None, :, None], Q[None, None, :]
    rem = s + q - d
    cost = setup*(q > 0) + rem.clip(min=0) + 20 * (-rem).clip(min=0)
    nxt = (q - (d - s).clip(min=0)).clip(min=0)
    v = np.zeros((7, 21))
    while True:
        costs = cost + .95 * np.roll(v, -1, axis=0)[:, nxt]
        values = np.einsum('dsqt,dt->dsq', costs, mass)
        new = np.where(s[:, :, 0] + Q > 20, np.inf, values).min(axis=2)
        if abs(new - v).max() < .1:
            return np.ascontiguousarray(v)
        v = new


def sample(day, seed):
    day = (np.asarray(day)[:, None] + np.arange(100)) % 7
    rng = np.random.RandomState(seed)
    return np.minimum(20, rng.negative_binomial(SIZES[day], PROB[day])).astype('i')


def streams(offset):
    rng = np.random.RandomState
    draws = np.array([rng(1+offset).negative_binomial(n, p, size=100)
                      for n, p in zip(SIZES, PROB)]).clip(max=20).astype('i')
    start = rng(5+offset)
    starts = np.zeros((30, 8), dtype='i')
    for row in starts:
        row[0] = start.choice(7)
        for j in range(1, 8):
            row[8-j] = start.choice(21-row[1:].sum())
    training = rng(4+offset).random((30, 100, 20))
    exploit = np.array([sample([day]*30, 3+offset) for day in range(7)])
    eval_d = np.vstack([sample([0]*100, k) for k in [5, 9001]])
    eval_u = np.vstack([rng(k).random((100, 100, 20)) for k in [6, 9002]])
    return [draws, rng(2+offset).random((100, 20)), starts,
            sample(starts[:, 0], 3+offset), training, exploit, training, eval_d, eval_u]


def train(fn, setup, expiry, multiplier, offset, repaired, stream_factory=streams):
    vf = feature(setup)
    args = stream_factory(offset)
    cdf = cumulative_probs(multiplier)
    states = np.empty((3000, 8), dtype='i')
    values = np.empty(3000)
    count = np.zeros(1, dtype='i')
    out = np.empty(200)
    b = np.zeros((7, 16))
    scores = []
    for it in range(6):
        arrays = [b, vf, cdf, *args, states, values, count, out]
        assert all(x.flags.c_contiguous and x.dtype in (np.dtype('i'), np.float64) for x in arrays)
        fn(setup, expiry, repaired, *[ct.c_void_p(x.ctypes.data) for x in arrays], int(it<5))
        scores.append(out.copy())
        if it == 5:
            break
        for day in range(7):
            rows = np.where(states[:count[0], 0] == day)[0]
            s = states[rows, 1:][:, ::-1]
            z = np.stack([s, s*s], axis=2).reshape(len(s), 14)
            x = np.column_stack((np.ones(len(s)), vf[day, s.sum(axis=1)], z))
            fit = np.linalg.lstsq(x, values[rows], rcond=None)[0]
            b[day] += (fit-b[day])/(it+1)
    return np.array(scores)


def main(fn, cases, offsets, reference):
    expected = {}
    if reference:
        with open(reference, newline='') as src:
            for row in csv.DictReader(src):
                setup, _, _, expiry = json.loads(row['CS'])
                mult = round(json.loads(row['Endog.'])[7]/-.03)
                expected[setup, expiry, mult, int(row['Iteration'])] = float(row['Cost'])
    print("setup,expiry,mult,offset,iteration,original,repair,held_original,held_repair,paired_change,paired_se,baseline_abs_error")
    for case in cases:
        for offset in offsets:
            original, repaired = [train(fn, *case, offset, version) for version in (0, 1)]
            for i, (a, b) in enumerate(zip(original, repaired)):
                vals = [a[:100].mean(), b[:100].mean(), a[100:].mean(), b[100:].mean()]
                diff = b[100:] - a[100:]
                err = ''
                if expected and offset == 0:
                    err = f'{abs(vals[0] - expected[case + (i,)]):.8g}'
                    assert float(err) < 1e-8, (case, i, err)
                print(*case, offset, i, *(f'{v:.6f}' for v in vals+[diff.mean(), diff.std(ddof=1)/10]),
                      err, sep=',', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', help='Optional original Figure EC.1 CSV')
    parser.add_argument('--controls', action='store_true', help='Run four low-expiry-cost controls')
    options = parser.parse_args()
    selected = [(10, 80, 8), (100, 80, 4)]
    controls = [(10, 5, 0), (100, 5, 0), (10, 5, 1), (100, 5, 1)]
    with TemporaryDirectory() as tmp:
        lib = f'{tmp}/rollout.so'
        subprocess.run(['g++', '-O3', '-std=c++17', '-shared', '-fPIC',
                        str(Path(__file__).with_name('rollout.cpp')), '-o', lib], check=True)
        fn = ct.CDLL(lib).run
        fn.restype = None
        main(fn, controls if options.controls else selected, [0, 200, 400], options.reference)
