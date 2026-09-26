#!/usr/bin/env python3
"""Decode and store the published odd IRDCS of Emanuel (2011 thesis Ch. 6 / INTEGERS 12A (2012) #A8) and the
MathOverflow 462981 length-344 all-divisible-by-4 cover; check each with t2n01_check.check.
Output: certs/emanuel/n<NNN><tag>.json, certs/mo344/n0344.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2n01_check import check, decode_compact, decode_alternate

ALT83 = [61,41,21,65,9,43,53,59,11,15,37,17,13,9,23,19,27,33,55,11,35,25,9,21,15,13,31,29,17,51,11,9,49,45,19,47,39,
         23,13,15,9,11,41,27,21,17,25,37,43,9,33,13,11,19,15,35,29,31,9,53,23,61,17,11,13,21,59,9,65,15,27,25,19,55,11,
         39,9,13,45,17,51,49,47]
C = {
 ("83", 83): [61,41,21,65,9,43,53,59,11,15,37,17,13,23,19,27,33,55,35,25,31,29,51,49,45,47,39],
 ("90a", 90): [55,15,23,51,31,17,9,19,11,49,13,61,35,27,39,21,25,37,29,59,53,41,33,43,47,45],
 ("90b", 90): [55,15,23,51,31,17,9,19,11,63,13,47,35,27,39,21,25,37,29,57,53,41,33,43,49,45],
 ("91", 91): [63,69,45,49,15,51,17,13,9,29,11,31,19,35,41,43,25,21,23,27,57,59,33,55,47,39,53],
 ("92", 92): [51,17,9,19,11,57,13,47,35,59,43,15,21,25,33,29,23,27,39,41,63,31,49,55,37,45],
 ("93", 93): [39,15,17,45,13,9,49,11,57,19,35,53,21,29,43,63,23,41,25,27,31,33,47,37,55,51],
 ("94", 94): [55,47,63,57,65,23,13,9,29,11,71,19,17,27,21,61,33,39,41,25,31,35,67,51,59,37,53,43,49,45],
 ("95", 95): [57,77,47,63,59,37,23,13,9,61,11,45,19,17,27,43,29,33,21,71,25,31,35,67,39,49,41,55,53,51],
 ("96", 96): [49,57,15,17,61,13,9,33,11,47,19,35,63,21,81,45,29,23,41,59,27,39,31,37,53,55,43,51],
 ("97", 97): [69,59,53,15,63,23,65,9,19,11,29,43,83,49,31,17,21,39,35,25,27,33,61,67,55,47,37,57,41,51,45],
 ("98", 98): [9,25,65,59,55,77,23,61,13,15,67,19,51,43,17,21,27,29,71,31,33,37,69,35,63,39,57,41,53,45,49,47],
 ("99", 99): [63,59,49,53,69,9,65,47,19,13,15,17,81,45,21,33,75,29,25,23,31,67,27,35,37,57,39,41,61,43,51,55],
 ("100", 100): [63,55,69,57,17,9,47,19,31,13,75,23,21,15,67,77,45,33,25,29,43,27,65,37,35,59,61,39,41,49,53,51],
 ("101", 101): [13,59,61,53,47,9,49,57,25,67,75,17,15,33,19,29,71,21,27,23,31,73,69,41,39,35,37,63,43,55,45,51],
}
def mv(lst, x):
    l = list(lst); l.remove(x); return [x] + l
# derived examples stated in the text
C[("90a_as91", 91)] = C[("90a", 90)]; C[("90a_as92", 92)] = C[("90a", 90)]
C[("90a_as93", 93)] = C[("90a", 90)]; C[("90a_as94", 94)] = C[("90a", 90)]
C[("93_as94", 94)] = mv(C[("93", 93)], 25)
C[("98_as99", 99)] = mv(C[("98", 98)], 47)
C[("100_as101", 101)] = mv(C[("100", 100)], 41)
MO344 = [4,8,12,340,16,24,20,176,84,288,208,48,200,36,228,32,120,72,156,40,240,80,160,168,132,248,252,76,164,92,100,
         96,108,88,136,104,112,140,128,124,116,144,204,196,148,192,188,152,180,184]
here = os.path.dirname(os.path.abspath(__file__))
ok_all = True
cl = decode_alternate(ALT83)
cc = decode_compact(83, C[("83", 83)])
print("83 alternate == compact:", sorted(cl) == sorted(cc))
alt84 = [13] + ALT83
res = check(84, decode_alternate(alt84), ["odd"]); print("84 (13 + alt83):", res)
json.dump({"n": 84, "classes": decode_alternate(alt84), "source": "Emanuel 2012 sec 1.1 (alt notation 13 + length-83)", "family": "odd"},
          open(os.path.join(here, "certs/emanuel/n084_ext83.json"), "w"))
for (tag, n), comp in sorted(C.items(), key=lambda t: (t[0][1], t[0][0])):
    try:
        classes = decode_compact(n, comp)
    except ValueError as e:
        print(f"{tag} n={n}: DECODE FAIL {e}"); ok_all = False; continue
    ok, msg = check(n, classes, ["odd"])
    ok_all &= ok
    print(f"{tag:>10} n={n}: {msg if ok else 'REJECT ' + msg}")
    json.dump({"n": n, "classes": classes, "family": "odd",
               "source": f"Emanuel thesis 2011 ch.6 / INTEGERS 2012, compact notation ({tag})"},
              open(os.path.join(here, f"certs/emanuel/n{n:03d}_{tag}.json"), "w"))
cls = decode_compact(344, MO344)
ok, msg = check(344, cls, ["div:4"]); print("MO344 div4:", ok, msg)
json.dump({"n": 344, "classes": cls, "family": "div:4", "source": "MathOverflow 462981 update 2026-08-09 (compact notation)"},
          open(os.path.join(here, "certs/mo344/n0344.json"), "w"))
print("ALL OK" if ok_all and ok else "SOME FAIL")
