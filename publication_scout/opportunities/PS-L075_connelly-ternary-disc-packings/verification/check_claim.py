#!/usr/bin/env python3
"""Final claim check for F01: for each certificate, lower(delta_comp) > upper(bound on every triangulated packing),
where the triangulated bound comes from corona_enum.bundle_bound (rigorous corona enumeration + bundle argument)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
import verify_packing as V, corona_enum as C
HERE = os.path.dirname(os.path.abspath(__file__))
certs = [os.path.join(HERE, '..', 'work', 'A2_b2_flow_certificates', 'certificates', f) for f in ('case78_r9-r2.json', 'case123_r2-1.json')]
n = 0; ok = 0
for p in certs:
    cert = json.load(open(p)); pk = V.check_packing(cert); assert pk['ok']
    low = flint.arb(flint.fmpq(pk['dens_lower_over_pi'].numerator, pk['dens_lower_over_pi'].denominator)) * flint.arb.pi()
    bd = C.bundle_bound(cert['case'])
    hexd = flint.arb.pi() / flint.arb(12).sqrt()
    up = bd if bd > hexd else hexd
    res = bool(low > up); n += 1; ok += res
    print(f"case {cert['case']}: competitor >= {low.str(10)} ; every triangulated packing <= {up.str(10)} ; {'CLAIM HOLDS' if res else 'CLAIM FAILS'}")
print(f"checked {n} claims, {ok} hold"); assert n > 0
sys.exit(0 if ok == n else 1)
