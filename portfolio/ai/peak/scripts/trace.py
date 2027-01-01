"""Ordered Azure length stress test. No estimate of live serving performance."""
import csv
import hashlib
import io
from collections import Counter
from fractions import Fraction
from itertools import groupby
from math import ceil

from .azure import ARCHIVE
from .independent import audit_optimum
from .model import Job, peak, robust_optimum

EXTRACT_HASH = "ffd6c7e1a9a803c41e12383106ee43ce011bedda4dff239ae6f3cb402c5e4b64"
N = 32


def evaluate():
    raw = ARCHIVE.read_text(encoding="utf-8")
    assert hashlib.sha256(raw.encode()).hexdigest() == EXTRACT_HASH
    buf = io.StringIO()
    write = csv.writer(buf, lineterminator="\n").writerow
    write(["trace", "first_zero_based", "B", "Gamma", "cap_rule",
           "nominal_pages", "robust_pages", "tail_pages", "minimum_drops",
           "one_larger_subsets_retested", "omitted_zero_based"])
    summary = ["trace B G rule batches any >1page >1pct median_extra p95_extra max_extra loss_hist"]
    cases = retested = 0
    rows = csv.DictReader(io.StringIO(raw))
    for trace, group in groupby(rows, key=lambda r: r["trace"]):
        data = [(int(r["prompt"]), int(r["generated"])) for r in group]
        assert len(data) == {"code": 8819, "conv": 19366}[trace]
        for B in (1, 16, 64):
            for G in (1, 4):
                for rule in ("+1", "2d"):
                    drops = Counter()
                    extra = []
                    one_pct = 0
                    for start in range(0, len(data) - N + 1, N):
                        jobs = [Job(i, p, d, d + 1 if rule == "+1" else 2 * d)
                                for i, (p, d) in enumerate(data[start:start+N])]
                        C = peak(jobs, B, G, "nominal")
                        Z = peak(jobs, B, G)
                        U = peak(jobs, B, G, "tail")
                        assert U <= C  # observed, not assumed in the solver
                        kept = robust_optimum(jobs, B, C, G)
                        test_count = audit_optimum(jobs, kept, B, G, C, Z)
                        retested += test_count
                        omitted = sorted(j.i for j in set(jobs).difference(kept))
                        loss = len(omitted)
                        write([trace, start, B, G, rule, C, Z, U, loss,
                               test_count, " ".join(map(str, omitted))])
                        drops[loss] += 1
                        extra.append(Z-C)
                        one_pct += 100 * (Z-C) > C
                        cases += 1
                    extra.sort()
                    n = len(extra)
                    hist = ",".join(f"{k}={drops[k]}" for k in sorted(drops))
                    summary.append(" ".join(map(str, [
                        trace, B, G, rule, n, n - drops[0],
                        sum(z > 1 for z in extra), one_pct,
                        extra[(n-1)//2], extra[ceil(Fraction(95*n,100))-1],
                        extra[-1], hist])))
    summary.append(f"Azure cases {cases}, one-larger subsets retested {retested}")
    return buf.getvalue(), "\n".join(summary) + "\n"
