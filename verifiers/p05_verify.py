#!/usr/bin/env python3
"""P05 certificate verifier (Python, exact integer arithmetic).

Written from the definition alone.  It does not import or read anything from
src/p05/ or results/P05/.

Definition.  A *cover of length n* is a finite set of congruences
x == a_i (mod m_i) with pairwise distinct moduli m_i >= 2 such that every
integer x in {1..n} satisfies exactly one congruence and every congruence is
satisfied by at least two integers of {1..n}.  P05 also requires every modulus
to be >= 3.

Certificate (JSON):
    {"n": <int>, "classes": [[a_1, m_1], [a_2, m_2], ...], ...extra keys ignored}
Each pair [a, m] is the congruence x == a (mod m).  The residue a can be any
integer of any sign or size.

Acceptance with --min-hits H (default 2), --min-modulus M (default 3):
  * n is an integer >= 1 and the class list is non-empty;
  * every modulus is an integer >= M, and the moduli are pairwise distinct;
  * every x in {1..n} satisfies exactly one congruence;
  * every congruence is satisfied by at least H integers of {1..n}.

Two algorithms for the coverage part:
  default   definition-only: for every x in 1..n, test every congruence with
            (x - a) % m == 0.  Cost O(n * r).  Use it for small n.
  --fast    for every class, step through its points t, t+m, t+2m, ... <= n
            (t is the least positive member), count how often each x is hit
            in a byte array (saturating at 2), and count the points stepped
            as the class's hits.  Cost O(n + r).

Exit codes (also for --stream, where the worst line decides):
  0  ACCEPT
  1  REJECT          well-formed certificate that fails the definition
  2  MALFORMED       not strict JSON (RFC 8259, UTF-8, no NaN/Infinity, no
                     duplicate keys, nesting depth <= 128), wrong schema, a
                     non-integer or boolean where an integer is required
     CANNOT_VERIFY   n > --max-n (default 10^9) and no cheaper rejection found
     usage error, unreadable file, empty stream

--stream reads one JSON certificate per line (blank lines are skipped) and
prints one verdict per line plus a SUMMARY line.
"""
import argparse
import json
import sys

EXIT_ACCEPT = 0
EXIT_REJECT = 1
EXIT_MALFORMED = 2

ACCEPT = "ACCEPT"
REJECT = "REJECT"
MALFORMED = "MALFORMED"
CANNOT_VERIFY = "CANNOT_VERIFY"
EXIT_OF = {ACCEPT: EXIT_ACCEPT, REJECT: EXIT_REJECT, MALFORMED: EXIT_MALFORMED,
           CANNOT_VERIFY: EXIT_MALFORMED}

DEFAULT_MIN_HITS = 2
DEFAULT_MIN_MODULUS = 3
DEFAULT_MAX_N = 10 ** 9
MAX_DEPTH = 128          # arrays/objects; the top-level object has depth 1
MAX_LISTED = 20          # listed examples per kind of violation

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)   # residues may have any number of digits


class Malformed(Exception):
    """The input is not a well-formed certificate."""


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


# ---------------------------------------------------------------- parsing --

def _reject_constant(name):
    raise Malformed(f"non-standard JSON constant {name}")


def _no_duplicate_keys(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise Malformed(f"duplicate JSON key {k!r}")
        d[k] = v
    return d


def _depth(obj):
    best = 0
    stack = [(obj, 1)]
    while stack:
        o, d = stack.pop()
        if isinstance(o, dict):
            children = o.values()
        elif isinstance(o, list):
            children = o
        else:
            continue
        best = max(best, d)
        stack.extend((c, d + 1) for c in children)
    return best


def parse_certificate(data):
    """bytes -> (n, [(a, m), ...]); raises Malformed."""
    if isinstance(data, str):
        data = data.encode("utf-8", "surrogatepass")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Malformed(f"input is not valid UTF-8 ({e.reason} at byte {e.start})")
    try:
        obj = json.loads(text, object_pairs_hook=_no_duplicate_keys,
                         parse_constant=_reject_constant)
    except Malformed:
        raise
    except RecursionError:
        raise Malformed("JSON nested too deeply")
    except ValueError as e:
        raise Malformed(f"invalid JSON: {e}")
    if _depth(obj) > MAX_DEPTH:
        raise Malformed(f"JSON nested deeper than {MAX_DEPTH}")
    if not isinstance(obj, dict):
        raise Malformed("top level is not a JSON object")
    if "n" not in obj:
        raise Malformed('missing key "n"')
    if "classes" not in obj:
        raise Malformed('missing key "classes"')
    n = obj["n"]
    if not _is_int(n):
        raise Malformed('"n" is not an integer')
    raw = obj["classes"]
    if not isinstance(raw, list):
        raise Malformed('"classes" is not an array')
    classes = []
    for i, pair in enumerate(raw):
        if not isinstance(pair, list) or len(pair) != 2:
            raise Malformed(f"class {i} is not a pair [a, m]")
        a, m = pair
        if not _is_int(a) or not _is_int(m):
            raise Malformed(f"class {i} has a non-integer entry")
        classes.append((a, m))
    return n, classes


# ----------------------------------------------------------- the checks --

def _precheck(n, classes, min_modulus):
    """Checks that need no pass over [1, n].  Returns (reasons, stop)."""
    if n < 1:
        return [f"n = {n} < 1"], True
    if not classes:
        return ["empty class list"], True
    small = [f"class {i} [{a}, {m}]: modulus {m} < {min_modulus}"
             for i, (a, m) in enumerate(classes) if m < min_modulus]
    if small:
        return small, True
    seen = {}
    for i, (a, m) in enumerate(classes):
        seen.setdefault(m, []).append(i)
    reasons = [f"modulus {m} is used by classes {idx}"
               for m, idx in sorted(seen.items()) if len(idx) > 1]
    return reasons, False


def _coverage_definition(n, classes, min_hits):
    """Definition only: every x against every congruence."""
    r = len(classes)
    hits = [0] * r
    reasons = []
    n_unc = n_multi = 0
    for x in range(1, n + 1):
        c = 0
        for i in range(r):
            a, m = classes[i]
            if (x - a) % m == 0:
                c += 1
                hits[i] += 1
        if c == 0:
            n_unc += 1
            if n_unc <= MAX_LISTED:
                reasons.append(f"x = {x} satisfies no congruence")
        elif c > 1:
            n_multi += 1
            if n_multi <= MAX_LISTED:
                reasons.append(f"x = {x} satisfies {c} congruences")
    if n_unc:
        reasons.append(f"{n_unc} integers of [1, {n}] are uncovered")
    if n_multi:
        reasons.append(f"{n_multi} integers of [1, {n}] are covered more than once")
    for i, h in enumerate(hits):
        if h < min_hits:
            a, m = classes[i]
            reasons.append(f"class {i} [{a}, {m}] has {h} < {min_hits} hits in [1, {n}]")
    return reasons


_INC = bytes([1] + [2] * 255)    # saturating +1 on the values 0, 1, 2


def _coverage_fast(n, classes, min_hits):
    """Step through the points of every class; count coverage in a byte array."""
    cov = bytearray(n + 1)           # cov[x] = min(2, #classes containing x)
    reasons = []
    for i, (a, m) in enumerate(classes):
        t = (a - 1) % m + 1          # least positive integer == a (mod m)
        if t > n:
            h = 0
        elif m > n:                  # the only point in [1, n] is t
            cov[t] = _INC[cov[t]]
            h = 1
        else:
            seg = cov[t::m]          # the points t, t+m, ... <= n
            h = len(seg)
            cov[t::m] = seg.translate(_INC)
        if h < min_hits:
            reasons.append(f"class {i} [{a}, {m}] has {h} < {min_hits} hits in [1, {n}]")
    n_unc = cov.count(0, 1)
    n_multi = cov.count(2, 1)
    cov_reasons = []
    pos = 0
    for _ in range(min(n_unc, MAX_LISTED)):
        pos = cov.find(0, pos + 1)
        cov_reasons.append(f"x = {pos} satisfies no congruence")
    pos = 0
    for _ in range(min(n_multi, MAX_LISTED)):
        pos = cov.find(2, pos + 1)
        cov_reasons.append(f"x = {pos} satisfies >= 2 congruences")
    if n_unc:
        cov_reasons.append(f"{n_unc} integers of [1, {n}] are uncovered")
    if n_multi:
        cov_reasons.append(f"{n_multi} integers of [1, {n}] are covered more than once")
    return cov_reasons + reasons


def check(n, classes, min_hits=DEFAULT_MIN_HITS, min_modulus=DEFAULT_MIN_MODULUS,
          max_n=DEFAULT_MAX_N, fast=False):
    """Return (category, reasons); category is ACCEPT/REJECT/MALFORMED/CANNOT_VERIFY."""
    if not _is_int(n):
        return MALFORMED, ["n is not an integer"]
    norm = []
    for i, pair in enumerate(classes):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            return MALFORMED, [f"class {i} is not a pair"]
        a, m = pair
        if not _is_int(a) or not _is_int(m):
            return MALFORMED, [f"class {i} has a non-integer entry"]
        norm.append((a, m))
    reasons, stop = _precheck(n, norm, min_modulus)
    if stop:
        return REJECT, reasons
    if max_n is not None and n > max_n:
        if reasons:
            return REJECT, reasons + [f"(coverage not checked: n > max_n = {max_n})"]
        return CANNOT_VERIFY, [f"n = {n} > max_n = {max_n}"]
    try:
        cover = _coverage_fast if fast else _coverage_definition
        reasons += cover(n, norm, min_hits)
    except MemoryError:
        return CANNOT_VERIFY, [f"out of memory for n = {n}"]
    return (REJECT, reasons) if reasons else (ACCEPT, [])


def verify(n, classes, min_hits=DEFAULT_MIN_HITS, min_modulus=DEFAULT_MIN_MODULUS,
           fast=False):
    """Return (ok, reasons).  No max_n limit; definition-only unless fast."""
    cat, reasons = check(n, classes, min_hits, min_modulus, max_n=None, fast=fast)
    return cat == ACCEPT, reasons


def check_bytes(data, **kw):
    """bytes of one certificate -> (category, reasons, n, r)."""
    try:
        n, classes = parse_certificate(data)
    except Malformed as e:
        return MALFORMED, [str(e)], None, None
    cat, reasons = check(n, classes, **kw)
    return cat, reasons, n, len(classes)


def stream_lines(data):
    """Yield (line_number, line_bytes) for the non-blank lines of data."""
    for k, line in enumerate(data.split(b"\n"), 1):
        if line.strip(b" \t\r"):
            yield k, line


# -------------------------------------------------------------------- CLI --

def main(argv=None, out=None):
    out = out or sys.stdout
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("certificate", help="JSON certificate file ('-' for stdin)")
    ap.add_argument("--fast", action="store_true", help="step-through algorithm, O(n + r)")
    ap.add_argument("--min-hits", type=int, default=DEFAULT_MIN_HITS)
    ap.add_argument("--min-modulus", type=int, default=DEFAULT_MIN_MODULUS)
    ap.add_argument("--max-n", type=int, default=DEFAULT_MAX_N)
    ap.add_argument("--stream", action="store_true", help="one certificate per line")
    ap.add_argument("--quiet", action="store_true", help="--stream: print only non-ACCEPT lines")
    args = ap.parse_args(argv)
    if args.min_modulus < 1 or args.min_hits < 0 or args.max_n < 1:
        print("usage error: need --min-modulus >= 1, --min-hits >= 0, --max-n >= 1", file=out)
        return EXIT_MALFORMED
    try:
        if args.certificate == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(args.certificate, "rb") as fh:
                data = fh.read()
    except OSError as e:
        print(f"CANNOT_VERIFY: cannot read {args.certificate}: {e}", file=out)
        return EXIT_MALFORMED
    kw = dict(min_hits=args.min_hits, min_modulus=args.min_modulus,
              max_n=args.max_n, fast=args.fast)
    mode = "fast" if args.fast else "definition"
    params = f"min_hits={args.min_hits} min_modulus={args.min_modulus} mode={mode}"

    if not args.stream:
        cat, reasons, n, r = check_bytes(data, **kw)
        if cat == ACCEPT:
            print(f"ACCEPT n={n} r={r} {params}", file=out)
        elif cat == REJECT:
            print(f"REJECT n={n} r={r} {params}", file=out)
            for line in reasons[:60]:
                print("  " + line, file=out)
            if len(reasons) > 60:
                print(f"  ... {len(reasons) - 60} more", file=out)
        else:
            print(f"{cat}: {reasons[0]}", file=out)
        return EXIT_OF[cat]

    counts = {ACCEPT: 0, REJECT: 0, MALFORMED: 0, CANNOT_VERIFY: 0}
    worst = EXIT_ACCEPT
    total = 0
    for k, line in stream_lines(data):
        total += 1
        cat, reasons, n, r = check_bytes(line, **kw)
        counts[cat] += 1
        worst = max(worst, EXIT_OF[cat])
        if cat == ACCEPT:
            if not args.quiet:
                print(f"line {k}: ACCEPT n={n} r={r}", file=out)
        else:
            more = f" (+{len(reasons) - 1} more)" if len(reasons) > 1 else ""
            print(f"line {k}: {cat}: {reasons[0]}{more}", file=out)
    if total == 0:
        worst = EXIT_MALFORMED
    print(f"SUMMARY certificates={total} accept={counts[ACCEPT]} reject={counts[REJECT]} "
          f"malformed={counts[MALFORMED]} cannot_verify={counts[CANNOT_VERIFY]} {params}",
          file=out)
    return worst


if __name__ == "__main__":
    sys.exit(main())
