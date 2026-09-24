#!/usr/bin/env python3
"""P01 certificate verifier: accept iff (factor1, factor2) certify an odd composite
n = factor1 * factor2 that passes BPSW in BOTH independent implementations.

Certificate (JSON):
  {"problem": "P01", "n": "<decimal>", "factor1": "<decimal>", "factor2": "<decimal>"}
All integers are decimal strings (no sign, no whitespace, no leading zeros).

Exit code 0 = ACCEPT, 1 = REJECT, 2 = ERROR (malformed input or A/B disagreement).
The gmpy2 library check, when gmpy2 is importable, is reported as information
only and is never needed for acceptance.
"""
import hashlib
import json
import re
import sys

import bpsw_a
import bpsw_b

_DEC = re.compile(r"^(0|[1-9][0-9]*)$")


def _parse_int(obj, key):
    v = obj.get(key)
    if not isinstance(v, str) or not _DEC.match(v):
        raise ValueError(f"field {key!r} must be a canonical decimal string")
    return int(v)


def check(cert: dict, impl_a=None, impl_b=None) -> dict:
    """Return a verdict dict. impl_a / impl_b default to the two real
    implementations; they are injectable only for logic tests."""
    impl_a = impl_a or (lambda n: (bpsw_a.is_strong_prp_base2(n), bpsw_a.is_strong_lucas_selfridge(n)))
    impl_b = impl_b or (lambda n: (bpsw_b.strong_base2(n), bpsw_b.strong_lucas(n)))
    out = {"verdict": "REJECT", "reasons": []}
    if cert.get("problem") not in (None, "P01"):
        out["reasons"].append("problem field is not P01")
        return out
    n, f1, f2 = (_parse_int(cert, k) for k in ("n", "factor1", "factor2"))
    if f1 <= 1 or f2 <= 1:
        out["reasons"].append("factors must both exceed 1")
    if f1 * f2 != n:
        out["reasons"].append("factor1 * factor2 != n")
    if n % 2 == 0:
        out["reasons"].append("n is even")
    if out["reasons"]:
        return out
    a = impl_a(n)
    b = impl_b(n)
    out["impl_a"] = {"strong_base2": a[0], "strong_lucas_selfridge": a[1]}
    out["impl_b"] = {"strong_base2": b[0], "strong_lucas_selfridge": b[1]}
    try:
        import gmpy2  # informational only
        out["gmpy2_info"] = {"is_strong_prp_2": bool(gmpy2.is_strong_prp(n, 2)),
                             "is_strong_selfridge_prp": bool(gmpy2.is_strong_selfridge_prp(n))}
    except Exception:  # noqa: BLE001
        pass
    if tuple(a) != tuple(b):
        out["verdict"] = "ERROR"
        out["reasons"].append("implementations A and B disagree")
        return out
    if a[0] and a[1]:
        out["verdict"] = "ACCEPT"
    else:
        if not a[0]:
            out["reasons"].append("fails strong probable-prime test to base 2")
        if not a[1]:
            out["reasons"].append("fails strong Lucas test (Selfridge Method A)")
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: verify_certificate.py CERT.json", file=sys.stderr)
        return 2
    raw = open(argv[1], "rb").read()
    try:
        res = check(json.loads(raw))
    except (ValueError, json.JSONDecodeError) as e:
        res = {"verdict": "ERROR", "reasons": [str(e)]}
    res["sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(res, indent=2))
    return {"ACCEPT": 0, "REJECT": 1}.get(res["verdict"], 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
