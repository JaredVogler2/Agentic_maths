"""Optional semidefinite search for PLANES.md. Pass the output path as argv[1]."""
import json
import sys
from itertools import combinations_with_replacement as cwr
import numpy as np
from ewald2 import corrected_weights
from search_tubes import asmat, field, solve, transform


def grid(N):
    return np.array([(a/4, b/N, c/N) for a in range(3)
                     for b, c in cwr(range(N//2+1), 2) if a+b+c])*2*np.pi


def search(path):
    classes = np.array(list(cwr(range(7), 3)))
    X = grid(128)
    chunks = np.array_split(X, 1+len(X)//750)
    H = np.vstack([field(x) for x in chunks])
    F = np.vstack([transform(classes, x) for x in chunks])
    current = np.array(sorted(set(tuple(np.sort(row)) for row in grid(24))))
    current = np.vstack([np.zeros(3), current])
    anchor = np.all(abs(X*2/np.pi-np.rint(X*2/np.pi)) < 1e-8, axis=1)
    w = np.maximum(.05, np.sum(np.sin(2*X)**2, axis=1))
    for _ in range(12):
        solve(6, 128, current, anchor_slack=.08, wave_slack=.015, path=path)
        with open(path) as file:
            V = corrected_weights(json.load(file))
        scores = np.linalg.eigvalsh(asmat(H-F@V))[:, 0]/w
        scores[anchor] = 1
        print("minimum score", scores.min(), "at", X[scores.argmin()]/np.pi)
        if scores.min() > .002:
            return
        points = []
        for j in np.argsort(scores):
            if scores[j] > .008:
                break
            x = np.sort(X[j])
            if points and np.min(np.max(abs(np.array(points)-x), axis=1)) < .09:
                continue
            points.append(x)
            if len(points) == 90:
                break
        current = np.vstack([current, points])
    raise RuntimeError("Search stopped without finding the requested numerical margin")


if __name__ == "__main__":
    search(sys.argv[1])
