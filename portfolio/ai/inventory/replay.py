"""Offline read-only checks for the inventory comparison."""
import json
from pathlib import Path
from quickcheck import verify
from scripts import certificates, polygons, pipeline, fixed, potentials, projection, rate


def audit():
    verify()
    return {"family":certificates.family_checks(), "moments":certificates.moments(),
            "comparator":certificates.comparator(), "independent":polygons.audit(),
            "leads":pipeline.bounds(), "enumeration":pipeline.pipeline_checks(),
            "constant_instance":fixed.audit(),
            "potentials":{"constants":potentials.constants(),"stocks":potentials.check_stocks(),
                          "forecasts":potentials.check_forecasts()},
            "decisions":[projection.replay(lead) for lead in range(1,5)],
            "rate":rate.audit()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    expected = json.loads((Path(__file__).parent / "evidence" / "results.json").read_text())
    actual = audit()
    for k in actual:
        assert actual[k] == expected[k], (k, actual[k], expected[k])
        print("PASS ", k, actual[k])
    assert actual == expected
    from scripts import true_rate, fixed_crosscheck, cop_rate_audit
    evidence = Path(__file__).parent / "evidence"
    compare = fixed_crosscheck.run()
    assert compare == json.loads((evidence / "fixed_crosscheck.json").read_text())
    print("PASS  Independent queue check", compare["reflected"]["lead_count"], "increments")
    values = true_rate.run()
    assert values == json.loads((evidence / "true_rate.json").read_text())
    print("PASS  Adaptive thresholds for both laws, eight-slot optimization and",
          sum(r["visited_states"] for r in values["replay"]), "policy states")
    third = cop_rate_audit.exact_windows()
    assert json.loads(json.dumps(third)) == json.loads((evidence / "cop_rate_audit.json").read_text())["exact"]
    print("PASS  Third law",third["arbitrary_order_comparisons"],"order comparisons,",
          third["paired_paths"], "paired paths")
    from scripts import kink
    cases = kink.run()
    assert cases == json.loads((evidence/"kink.json").read_text())
    print("PASS  Tie weights",sum(a["paths"] for a in cases),"paths,",
          sum(a["supports"] for a in cases),"conditional comparisons")
    from scripts import sandwich
    units = sandwich.audit()
    assert units == json.loads((evidence/"sandwich.json").read_text())
    print("PASS  Finite adaptive gap. Fifteen short horizons and rational tail bound",
          units["base_certified"])
    from scripts import moving, span, blocks, general
    shifted = moving.run()
    assert shifted == json.loads((evidence/"moving.json").read_text())
    print("PASS  Varying tie slopes", shifted["dynamic"]["fractional_supports"],
          "fractional comparisons,", shifted["extension"]["window_checks"],
          "excursions and a third check of (K)")
    periodic = span.run()
    assert periodic == json.loads((evidence/"span.json").read_text())
    print("PASS  Lattice spans", periodic["periodic_projection_cases"],
          "conditional comparisons,", periodic["polynomials"], "polynomial identities")
    cancellation = blocks.run()
    assert cancellation == json.loads((evidence/"blocks.json").read_text())
    print("PASS  Return blocks", cancellation["powers"]["exact_state_lead_checks"],
          "state and lead pairs,", cancellation["pathwise_tie_checks"], "tie checks")
    expanded = general.run()
    assert expanded == json.loads((evidence/"general.json").read_text())
    print("PASS  General demand", expanded["example"]["steps"], "convolution steps,",
          expanded["safe"]["states"], "states for the clipping bound and a failure control")
