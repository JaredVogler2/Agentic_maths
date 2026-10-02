#!/usr/bin/env python3
"""Least lengths L(M) by exact LP duals, exact LP probing and branch-and-bound cover search.

For each M: every n with M < n is tested in increasing order.
  * EXACT_LP_DUAL: bb_exact.leaf_certificate on the whole instance (exact rational dual; no cover);
  * PROBE_CLOSED: probe_exact.run closes the instance (certificate written to probe_N###_M###.json.gz, re-checked);
  * COVER: bb_progress.py N M (subprocess, time limit) finds a cover, written to certs/ and checked;
  * otherwise UNKNOWN and the sweep for this M stops.
L(M) is the first n with COVER when every smaller n has a certificate.  One JSON line per M in sweep_probe.jsonl.
Usage: sweep_probe.py M_LO M_HI [WORKERS=3] [BB_SECONDS=900]
"""
import gzip, json, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
import bb_exact as b
import probe_exact as pe
HERE = Path(__file__).resolve().parent
BB = 900


def one(M):
    t0 = time.time()
    row = {"M": M, "steps": {}, "least_length": None}
    n = M + 1
    while n <= 4 * M:
        if b.leaf_certificate(n, list(range(1, n + 1)), b.usable(n, M, frozenset(), frozenset())) is not None:
            row["steps"][n] = "EXACT_LP_DUAL"
            n += 1
            continue
        row.setdefault("lp_threshold", n)
        cert = pe.run(n, M, 5)
        if cert is not None and pe.check(cert):
            with gzip.open(HERE / f"probe_N{n:03d}_M{M:03d}.json.gz", "wt") as f:
                json.dump(cert, f)
            row["steps"][n] = "PROBE_CLOSED"
            n += 1
            continue
        try:
            out = subprocess.run([sys.executable, "bb_progress.py", str(n), str(M)], cwd=HERE, capture_output=True,
                                 text=True, timeout=BB).stdout
        except subprocess.TimeoutExpired:
            out = ""
        if "COVER" in out:
            row["steps"][n] = "COVER"
            row["least_length"] = n
        else:
            row["steps"][n] = "UNKNOWN"
        break
    row["4M-L"] = 4 * M - row["least_length"] if row["least_length"] else None
    row["secs"] = round(time.time() - t0)
    return row


if __name__ == "__main__":
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    W = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    BB = int(sys.argv[4]) if len(sys.argv) > 4 else 900
    with Pool(W) as pool, open(HERE / "sweep_probe.jsonl", "a") as f:
        for row in pool.imap_unordered(one, range(lo, hi + 1)):
            f.write(json.dumps(row) + "\n")
            f.flush()
            tail = {k: v for k, v in row["steps"].items() if v != "EXACT_LP_DUAL"}
            print(row["M"], "L =", row["least_length"], "threshold", row.get("lp_threshold"), tail, row["secs"], "s",
                  flush=True)
