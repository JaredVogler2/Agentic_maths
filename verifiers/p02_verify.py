#!/usr/bin/env python3
"""P02 verifier A: exact checker for rational Diophantine m-tuples.

P02 asks for seven pairwise-distinct nonzero rationals a1..a7 such that
a_i*a_j + 1 is the square of a rational for all 21 pairs i < j. This verifier
checks a certificate against that definition, for any m >= 2.

Arithmetic uses only ``fractions.Fraction`` and ``math.isqrt``. Every element
becomes a reduced Fraction. For each pair i < j the reduced value
v = a_i*a_j + 1 counts as a square iff v >= 0 and its reduced numerator and
denominator are both perfect squares (``isqrt(n)**2 == n``). The exact root
is printed for every square pair. Verifier B (``verifiers/p02_verify.c``, C
and GMP) is independent: it has its own JSON parser and tests squares by
cross-multiplication. The two share no code.

Certificate format (complete; ``verifiers/P02_VERIFIERS.md`` states the same
rules, and verifier B follows them too)::

    {"elements": ["243/560", "1147/5040", 3, "-6/-4", "+7/-2"], "note": "optional"}

  * The input is one strict JSON document (RFC 8259) in UTF-8 whose top level
    is an object. MALFORMED: a BOM; invalid UTF-8 (overlong forms, encoded
    surrogates, code points above U+10FFFF, truncated sequences); NaN,
    Infinity and -Infinity; comments; trailing commas; trailing data; a
    ``\\u`` escape without exactly four hex digits (``"\\u1_23"``,
    ``"\\u12"``); a duplicate key in any object, with keys compared after
    escapes are decoded (``"elements"`` and ``"\\u0065lements"`` clash, and
    so do ``"/"`` and ``"\\/"``, or ``"\\u00E9"`` and ``"\\u00e9"``); nesting
    deeper than 128 levels, counting arrays and objects alike (the top-level
    object is level 1). Whitespace is only space, tab, LF and CR.
  * The top-level key "elements" is required and must be an array of at
    least 2 elements. Only this key is read. Every other key, including an
    "elements" key inside a nested object, is ignored but must be valid JSON.
  * An element is either a JSON integer ``-?(0|[1-9][0-9]*)`` of any size
    (``-0`` is 0), or a JSON string whose decoded text matches
    ``[+-]?[0-9]+(/[+-]?[0-9]+)?`` with ASCII digits and nothing before or
    after it. Escapes are decoded first: ``"\\u0031/2"`` is 1/2, while
    ``"1\\n"`` and ``"\\t1"`` are MALFORMED. Leading zeros, a ``+`` sign and a
    negative denominator are allowed: ``"0003/-0004"`` is -3/4. The
    denominator must be nonzero: ``"1/0"``, ``"0/0"``, ``"1/-0"`` and
    ``"5/000"`` are MALFORMED.
  * Anything else is not an element (MALFORMED): JSON numbers with a fraction
    or exponent (``1.0``, ``1e0``, ``-0.0``), true, false, null, arrays,
    objects, and strings with spaces, decimals, exponents, hex, underscores,
    non-ASCII digits, a missing numerator or denominator, or two slashes.
  * Fractions need not be reduced. Every comparison is by value: ``"2/4"``,
    ``"-1/-2"`` and ``"0001/2"`` are the same element.
  * ``--stream`` input has one certificate in this format per line (lines end
    at LF). A line of only spaces, tabs and CRs is skipped; any other line,
    even one of only VT or FF, is a certificate.

The JSON layer is CPython's ``json`` module with its C scanner (``_json``).
If that scanner is not in use, A refuses to run (INTERNAL_ERROR, exit 2),
because the pure-Python fallback is less strict (it accepts ``"\\u1_23"``).

A certificate passes iff all of the following hold:
  * m == --size (default 7; ``--size any`` allows any m >= 2);
  * no element is 0;
  * the elements are pairwise distinct by value (``"2/4"`` equals ``"1/2"``);
  * every a_i*a_j + 1 is a rational square;
  * with ``--positive``: every element is > 0.
a_i*a_j + 1 = 0 is literally 0 = 0^2, but whether P02 allows it is not
settled (research/P02_FROZEN_STATEMENT.md section 2). A certificate that
passes only because of such a pair gets its own verdict, ACCEPT_ZERO_SQUARE
(exit 3), with a ``WARNING ZERO_SQUARE`` line and the flag ZERO_SQUARE in the
summary. So exit 0 (ACCEPT) always means that the strict definition holds.
``--strict`` REJECTS such a pair.

Exit codes: 0 ACCEPT, 1 REJECT, 2 MALFORMED or no verdict (usage error,
unreadable input, output error, out of memory, internal error; these print
USAGE_ERROR, CANNOT_READ, OUTPUT_ERROR, OUT_OF_MEMORY or INTERNAL_ERROR on
stderr, and stdout then carries no verdict), 3 ACCEPT_ZERO_SQUARE. With
``--stream`` the exit code is the worst verdict, in the order ACCEPT <
ACCEPT_ZERO_SQUARE < REJECT < MALFORMED. The last line of each certificate's
output is the machine-readable summary ``P02_SUMMARY {json}``. Verifier B
prints the same text, apart from the first line (``P02_VERIFIER ...``), the
"verifier" field, and the free-text detail of a MALFORMED verdict (the
``MALFORMED ...`` line and the "error" field).

Commands (run from the repository root)::

    python3 verifiers/p02_verify.py CERT.json                 # P02: exactly 7 elements
    python3 verifiers/p02_verify.py --size 6 CERT.json        # exactly 6 elements
    python3 verifiers/p02_verify.py --size any CERT.json      # any m >= 2
    python3 verifiers/p02_verify.py --strict CERT.json        # reject a_i*a_j+1 = 0
    python3 verifiers/p02_verify.py --positive CERT.json      # also require every a_i > 0
    python3 verifiers/p02_verify.py --quiet CERT.json         # no per-element / per-pair lines
    python3 verifiers/p02_verify.py --stream CERTS.jsonl      # one certificate per line
    cat CERT.json | python3 verifiers/p02_verify.py -          # read stdin

In-process use (the tests do this)::

    import sys; sys.path.insert(0, "verifiers"); import p02_verify
    code, lines = p02_verify.render(b'{"elements": ["1", "3", "8", "120"]}', size=None)
"""

import json
import json.scanner
import re
import sys
from fractions import Fraction
from math import isqrt

VERIFIER_ID = "A-python"
HEADER = "P02_VERIFIER A python3 fractions.Fraction+math.isqrt"
EXIT_ACCEPT, EXIT_REJECT, EXIT_MALFORMED, EXIT_ACCEPT_ZERO_SQUARE = 0, 1, 2, 3
VERDICT_NAME = {EXIT_ACCEPT: "ACCEPT", EXIT_REJECT: "REJECT", EXIT_MALFORMED: "MALFORMED",
                EXIT_ACCEPT_ZERO_SQUARE: "ACCEPT_ZERO_SQUARE"}
# --stream exits with the worst verdict: ACCEPT < ACCEPT_ZERO_SQUARE < REJECT < MALFORMED.
SEVERITY = {EXIT_ACCEPT: 0, EXIT_ACCEPT_ZERO_SQUARE: 1, EXIT_REJECT: 2, EXIT_MALFORMED: 3}
MAX_DEPTH = 128
DEFAULT_SIZE = 7
MAX_SIZE_OPTION = 1000000

# Python 3.11+ refuses int <-> str conversions above 4300 digits by default.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

# [0-9] rather than \d, so that only ASCII digits match.
_ELEMENT_RE = re.compile(r"([+-]?)([0-9]+)(?:/([+-]?)([0-9]+))?")


class Malformed(ValueError):
    """The input is not a well-formed certificate."""


class InternalError(RuntimeError):
    """A cannot give a trustworthy verdict (not a property of the input)."""


class _JsonFloat:
    """Stands for a JSON number with a fraction or exponent part."""

    __slots__ = ("text",)

    def __init__(self, text):
        self.text = text


def _reject_constant(name):
    raise Malformed(f"{name} is not valid JSON")


def _object_pairs(pairs):
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise Malformed("duplicate key in a JSON object")
    return dict(pairs)


def _nesting_depth(value):
    """Deepest container nesting: a scalar is 0, a container 1 + max child."""
    deepest = 0
    stack = [(value, 0)]
    while stack:
        item, depth = stack.pop()
        if isinstance(item, dict):
            children = item.values()
        elif isinstance(item, list):
            children = item
        else:
            continue
        depth += 1
        deepest = max(deepest, depth)
        stack.extend((child, depth) for child in children)
    return deepest


def parse_element(x, index):
    """Turn one JSON element into a reduced Fraction (index is 1-based)."""
    if type(x) is int:  # excludes bool
        return Fraction(x)
    if type(x) is str:
        match = _ELEMENT_RE.fullmatch(x)
        if match is None:
            raise Malformed(f"element {index} is not a string of the form [+-]digits[/[+-]digits]")
        num_sign, num_digits, den_sign, den_digits = match.groups()
        num = int(num_digits)
        if num_sign == "-":
            num = -num
        den = 1
        if den_digits is not None:
            den = int(den_digits)
            if den_sign == "-":
                den = -den
        if den == 0:
            raise Malformed(f"element {index} has a zero denominator")
        return Fraction(num, den)
    if isinstance(x, _JsonFloat):
        raise Malformed(f"element {index} is a JSON number with a fraction or exponent")
    raise Malformed(f"element {index} must be a JSON string or a JSON integer")


def parse_certificate(data):
    """bytes -> list of Fractions; raises Malformed."""
    try:
        text = data.decode("utf-8")  # strict: no overlongs, surrogates or > U+10FFFF
    except UnicodeDecodeError as exc:
        raise Malformed(f"input is not valid UTF-8 (byte {exc.start})") from None
    decoder = json.JSONDecoder(object_pairs_hook=_object_pairs,
                               parse_constant=_reject_constant, parse_float=_JsonFloat)
    c_scanner = json.scanner.c_make_scanner
    if c_scanner is None or not isinstance(decoder.scan_once, c_scanner):
        # The pure-Python scanner accepts "\u1_23" and non-ASCII digits after an ASCII one.
        raise InternalError("CPython's C JSON scanner (_json) is not in use; A would not be strict")
    try:
        doc = decoder.decode(text)
    except Malformed:
        raise
    except RecursionError:
        raise Malformed(f"JSON nesting deeper than {MAX_DEPTH}") from None
    except ValueError as exc:
        raise Malformed(f"invalid JSON: {exc}") from None
    if _nesting_depth(doc) > MAX_DEPTH:
        raise Malformed(f"JSON nesting deeper than {MAX_DEPTH}")
    if not isinstance(doc, dict):
        raise Malformed("top-level JSON value must be an object")
    if "elements" not in doc:
        raise Malformed('missing key "elements"')
    raw = doc["elements"]
    if not isinstance(raw, list):
        raise Malformed('"elements" must be an array')
    if len(raw) < 2:
        raise Malformed("at least 2 elements are required")
    return [parse_element(x, i) for i, x in enumerate(raw, 1)]


def rational_sqrt(v):
    """Nonnegative Fraction r with r*r == v, or None if v is not a rational square."""
    if v < 0:
        return None
    num, den = v.numerator, v.denominator  # Fraction keeps these reduced, den > 0
    rn, rd = isqrt(num), isqrt(den)
    if rn * rn == num and rd * rd == den:
        return Fraction(rn, rd)
    return None


def check(elements, size=DEFAULT_SIZE, strict=False, positive=False, quiet=False):
    """Check a list of Fractions. Returns (exit_code, lines, summary_dict).

    size None means any m >= 2.
    """
    m = len(elements)
    lines = [f"m={m}"]
    if not quiet:
        lines += [f"a{i} = {a}" for i, a in enumerate(elements, 1)]
    zero_elements = [i for i, a in enumerate(elements, 1) if a == 0]
    negative_elements = [i for i, a in enumerate(elements, 1) if a < 0]
    duplicate_pairs, nonsquare, zero_square = [], [], []
    square_count = 0
    for i in range(m):
        for j in range(i + 1, m):
            a, b = elements[i], elements[j]
            if a == b:
                duplicate_pairs.append([i + 1, j + 1])
            v = a * b + 1
            root = rational_sqrt(v)
            text = f"pair {i + 1} {j + 1}: a{i + 1}*a{j + 1}+1 = {v}"
            if root is None:
                nonsquare.append([i + 1, j + 1])
                text += " NOT_SQUARE (negative)" if v < 0 else " NOT_SQUARE"
            elif v == 0:
                zero_square.append([i + 1, j + 1])
                text += " = (0)^2 ZERO_SQUARE"
            else:
                assert root * root == v
                square_count += 1
                text += f" = ({root})^2"
            if not quiet:
                lines.append(text)

    reasons = []
    if size is not None and m != size:
        reasons.append("SIZE_MISMATCH")
        lines.append(f"SIZE_MISMATCH m={m} required={size}")
    if zero_elements:
        reasons.append("ZERO_ELEMENT")
        lines += [f"ZERO_ELEMENT a{i}" for i in zero_elements]
    if positive and negative_elements:
        reasons.append("NEGATIVE_ELEMENT")
        lines += [f"NEGATIVE_ELEMENT a{i}" for i in negative_elements]
    if duplicate_pairs:
        reasons.append("DUPLICATE")
        lines += [f"DUPLICATE a{i} a{j}" for i, j in duplicate_pairs]
    if nonsquare:
        reasons.append("NOT_SQUARE")
        lines += [f"NOT_SQUARE pair {i} {j}" for i, j in nonsquare]
    if zero_square:
        if strict:
            reasons.append("ZERO_SQUARE_STRICT")
            lines += [f"ZERO_SQUARE pair {i} {j}: a{i}*a{j}+1 = 0, rejected under --strict"
                      for i, j in zero_square]
        else:
            lines += [f"WARNING ZERO_SQUARE pair {i} {j}: a{i}*a{j}+1 = 0 = 0^2, "
                      f"accepted only under the literal convention (--strict rejects it)"
                      for i, j in zero_square]
    if reasons:
        code = EXIT_REJECT
    elif zero_square:
        code = EXIT_ACCEPT_ZERO_SQUARE
    else:
        code = EXIT_ACCEPT
    summary = {
        "verifier": VERIFIER_ID,
        "verdict": VERDICT_NAME[code],
        "exit": code,
        "m": m,
        "size_required": size,
        "strict": bool(strict),
        "positive": bool(positive),
        "pairs": m * (m - 1) // 2,
        "square_pairs": square_count,
        "zero_square_pairs": len(zero_square),
        "nonsquare_pairs": len(nonsquare),
        "flags": ["ZERO_SQUARE"] if zero_square else [],
        "reasons": reasons,
        "zero_elements": zero_elements,
        "negative_elements": negative_elements,
        "duplicate_pairs": duplicate_pairs,
        "nonsquare_list": nonsquare,
        "zero_square_list": zero_square,
    }
    lines.append(f"VERDICT {VERDICT_NAME[code]}")
    lines.append("P02_SUMMARY " + json.dumps(summary, separators=(",", ":")))
    return code, lines, summary


def verify_bytes(data, size=DEFAULT_SIZE, strict=False, positive=False, quiet=False):
    """One certificate (bytes) -> (exit_code, lines). Never raises on bad input.

    Raises InternalError when no trustworthy verdict is possible (see parse_certificate).
    """
    try:
        elements = parse_certificate(data)
    except Malformed as exc:
        detail = str(exc).replace("\n", " ")
        summary = {"verifier": VERIFIER_ID, "verdict": "MALFORMED",
                   "exit": EXIT_MALFORMED, "error": detail}
        return EXIT_MALFORMED, [f"MALFORMED {detail}", "VERDICT MALFORMED",
                                "P02_SUMMARY " + json.dumps(summary, separators=(",", ":"))]
    code, lines, _ = check(elements, size, strict, positive, quiet)
    return code, lines


def render(data, size=DEFAULT_SIZE, strict=False, positive=False, quiet=False, stream=False):
    """Full program output for input bytes -> (exit_code, lines)."""
    lines = [HEADER, f"options size={'any' if size is None else size} "
                     f"strict={int(bool(strict))} positive={int(bool(positive))}"]
    if not stream:
        code, block = verify_bytes(data, size, strict, positive, quiet)
        return code, lines + block
    counts = {EXIT_ACCEPT: 0, EXIT_ACCEPT_ZERO_SQUARE: 0, EXIT_REJECT: 0, EXIT_MALFORMED: 0}
    worst = EXIT_ACCEPT
    for number, line in enumerate(data.split(b"\n"), 1):
        if not line.strip(b" \t\r"):  # blank: only space, tab, CR (not VT or FF)
            continue
        code, block = verify_bytes(line, size, strict, positive, quiet)
        counts[code] += 1
        worst = max(worst, code, key=SEVERITY.__getitem__)
        lines.append(f"=== certificate {number}")
        lines += block
    total = sum(counts.values())
    if total == 0:
        lines.append("NO_CERTIFICATES")
        worst = EXIT_MALFORMED
    stream_summary = {"verifier": VERIFIER_ID, "certificates": total,
                      "accept": counts[EXIT_ACCEPT],
                      "accept_zero_square": counts[EXIT_ACCEPT_ZERO_SQUARE],
                      "reject": counts[EXIT_REJECT], "malformed": counts[EXIT_MALFORMED],
                      "exit": worst}
    lines.append("P02_STREAM_SUMMARY " + json.dumps(stream_summary, separators=(",", ":")))
    return worst, lines


USAGE = """usage: p02_verify.py [--size N|any] [--strict] [--positive] [--quiet] [--stream] CERT.json|-
  --size N    require exactly N elements (default 7); --size any allows any m >= 2
  --strict    reject a pair with a_i*a_j+1 = 0 (default: verdict ACCEPT_ZERO_SQUARE, exit 3)
  --positive  also require every element > 0
  --quiet     omit the per-element and per-pair lines
  --stream    one certificate per line; blank lines are skipped
exit: 0 ACCEPT, 1 REJECT, 2 MALFORMED / usage error / unreadable input / output or
internal error (no verdict), 3 ACCEPT_ZERO_SQUARE (valid only if a_i*a_j+1 = 0 counts)"""


def _parse_size(text):
    if text == "any":
        return None
    if not text or len(text) > 7 or any(c not in "0123456789" for c in text):
        raise ValueError(text)
    value = int(text)
    if not 2 <= value <= MAX_SIZE_OPTION:
        raise ValueError(text)
    return value


def main(argv=None):
    """Command line entry point; returns the exit code.

    Any failure that is not a verdict (an output error such as a full disk or a
    closed pipe, out of memory, an internal error) returns 2 with a message on
    stderr, never 1: exit 1 always means REJECT.
    """
    try:
        return _main(sys.argv[1:] if argv is None else argv)
    except MemoryError:
        _report_failure("OUT_OF_MEMORY")
    except InternalError as exc:
        _report_failure(f"INTERNAL_ERROR {exc}")
    except OSError as exc:  # writing stdout failed (ENOSPC, EPIPE, ...)
        _report_failure(f"OUTPUT_ERROR {exc.strerror or exc}")
    except Exception as exc:  # a bug in A: no verdict, and not the REJECT code
        _report_failure(f"INTERNAL_ERROR {type(exc).__name__}: {exc}")
    return EXIT_MALFORMED


def _report_failure(message):
    try:
        sys.stderr.write(message + "\n")
        sys.stderr.flush()
    except Exception:
        pass


def _main(argv):
    size, strict, positive, quiet, stream, path = DEFAULT_SIZE, False, False, False, False, None
    k = 0
    try:
        while k < len(argv):
            arg = argv[k]
            if arg == "--strict":
                strict = True
            elif arg == "--positive":
                positive = True
            elif arg == "--quiet":
                quiet = True
            elif arg == "--stream":
                stream = True
            elif arg in ("-h", "--help"):
                _write_all((USAGE + "\n").encode())
                return 0
            elif arg == "--size" or arg.startswith("--size="):
                if arg == "--size":
                    k += 1
                    if k >= len(argv):
                        raise ValueError("--size needs a value")
                    value = argv[k]
                else:
                    value = arg[len("--size="):]
                size = _parse_size(value)
            elif arg.startswith("-") and arg != "-":
                raise ValueError(f"unknown option {arg}")
            elif path is not None:
                raise ValueError("more than one input file")
            else:
                path = arg
            k += 1
        if path is None:
            raise ValueError("no input file (use - for stdin)")
    except ValueError as exc:
        print(f"USAGE_ERROR {exc}\n{USAGE}", file=sys.stderr)
        return EXIT_MALFORMED
    try:
        if path == "-":
            if sys.stdin is None:  # file descriptor 0 was closed
                raise OSError("standard input is closed")
            data = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as handle:
                data = handle.read()
    except OSError as exc:
        print(f"CANNOT_READ {path}: {exc.strerror or exc}", file=sys.stderr)
        return EXIT_MALFORMED
    code, lines = render(data, size, strict, positive, quiet, stream)
    _write_all(("\n".join(lines) + "\n").encode())
    return code


def _write_all(data):
    """Write bytes to stdout completely, or raise OSError.

    With PYTHONUNBUFFERED=1 (or -u), sys.stdout.write() can return after a short
    write (for example when the reader closes a pipe) and drop the rest without an
    error. So the bytes go to the unbuffered file object, and every count is
    checked: the next write raises instead. Nothing stays buffered after a
    failure, so the interpreter's final flush cannot fail again (exit 120).
    """
    if sys.stdout is None:  # file descriptor 1 was closed
        raise OSError("standard output is closed")
    sys.stdout.flush()
    out = sys.stdout.buffer
    out = getattr(out, "raw", out)  # the FileIO under a BufferedWriter, if there is one
    view = memoryview(data)
    while view:
        written = out.write(view)
        if not written:  # None (would block) or 0: no progress
            raise OSError("standard output accepts no more data")
        view = view[written:]


if __name__ == "__main__":
    sys.exit(main())
