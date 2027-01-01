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
    from scripts import bounded, bounded_retest, excursions
    reflected = bounded.run()
    assert reflected == json.loads((evidence/"bounded.json").read_text())
    suffixes = sum(row["checks"]["suffix"] for key, row in reflected.items()
                   if key.endswith("_paths"))
    print("PASS  Bounded demand", suffixes, "suffix paths,",
          reflected["span_coefficients"]["checked"], "projection identities")
    killed = bounded_retest.run()
    assert killed == json.loads((evidence/"bounded_retest.json").read_text())
    roots = killed["thresholds"]["thresholds_by_lead"]
    assert roots == reflected["integer_thresholds"]["thresholds_by_lead"]
    print("PASS  Reversed killed walk", len(roots), "matching thresholds,",
          killed["irrational_savings"]["false_strict_positivity"],
          "failures of the strict-positivity control")
    residuals = excursions.run()
    assert residuals == json.loads((evidence/"excursions.json").read_text())
    print("PASS  Positive excursions", residuals["residuals"]["windows"], "windows,",
          residuals["residuals"]["terminal_checks"], "terminal checks,",
          len(residuals["mixed"]["families"]), "mixed-law exponents")

    from scripts import smooth
    continuous=smooth.run()
    assert continuous==json.loads((evidence/"smooth.json").read_text())
    print("PASS  Smooth demand",sum(k["coefficients"] for k in continuous["killed"]),
          "exact coefficients,",continuous["reset"]["conditional_cases"],"residual tests")
    from scripts import allleads
    matched = allleads.run()
    assert matched == json.loads((evidence/"allleads.json").read_text())
    print("PASS  Smooth separation", matched["inequalities"], "inequalities,",
          matched["paths"]["perturbed_reflections"], "reflections,",
          matched["paths"]["reset_pairs"], "reset pairs")

    print("PASS  Weighted comparison",matched["weighted"]["placements"],"placements,",
          matched["weighted"]["unrolled"],"shortfall updates")
    from scripts import variation, variation_tail, variation_exp, tail, reversal
    project = variation.run()
    assert project == json.loads((evidence/"variation.json").read_text())
    infinite = variation_tail.run()
    assert infinite == json.loads((evidence/"variation_tail.json").read_text())
    print("PASS  Projection",sum(k["gradient_identities"] for k in project["forecast"]),
          "gradient checks,",sum(k["checks"] for k in project["paths"]),"histories,",
          infinite["forecast_differences"],"infinite-variance checks")
    exponential = variation_exp.run()
    assert exponential == json.loads((evidence/"variation_exp.json").read_text())
    assert variation_exp.run(172) == exponential
    print("PASS  Exponential series at 145 and 172 decimal digits")
    plus = tail.run()
    minus = reversal.run()
    assert plus == json.loads((evidence/"tail.json").read_text())
    assert minus == json.loads((evidence/"reversal.json").read_text())
    print("PASS  Tail comparison",plus["conditional_moment_checks"],"moments,",
          minus["conditional_shifted_checks"],"shifted targets")

    from scripts import hyper, hyper_price, ifr
    for name, module in (("hyper",hyper),("hyper_price",hyper_price),("ifr",ifr)):
        checked=module.run()
        assert checked == json.loads((evidence/(name+".json")).read_text())
        print("PASS", name, "phase-type demand checks")

    from scripts import revisit
    checked=revisit.run()
    assert checked==json.loads((evidence/"revisit.json").read_text())
    print("PASS  Reoptimized three-point setting", checked['cop']['series_terms'],
          "terms,", checked['derivatives']['transitions'],"transitions,",
          checked["projections"]["5/2"]["relative_to_best_pct"],"percent")
    from scripts import price_turns,price_audit,kink_prices,position_check,forecast
    prices=price_turns.run()
    assert prices==json.loads((evidence/"price_turns.json").read_text())
    strong=price_audit.run(prices)
    assert strong==json.loads((evidence/"price_audit.json").read_text())
    print("PASS  Optimized price comparisons",strong["nodes"],"states,",
          strong["vertices"],"vertices and",strong["recession_rays"],"rays")
    for module in (kink_prices,position_check,forecast):
        name=module.__name__.split(".")[-1]
        assert module.run()==json.loads((evidence/(name+".json")).read_text())
        print("PASS ",name,"check")
    from scripts import sales,sales_retest,fifth,fifth_check,robust,learning,minimax
    for module in (sales,fifth,robust,learning,minimax):
        name=module.__name__.split(".")[-1]
        assert module.run()==json.loads((evidence/(name+".json")).read_text()),name
        print("PASS ",name,"check")
    sales_retest.test()
    fifth_check.verify()

    from scripts import fifth_interval,fifth_price_retest,fifth_observed
    assert fifth_interval.run()==json.loads((evidence/"fifth_interval.json").read_text())
    print("PASS  Critical fifth value and penalty bounds")
    fifth_price_retest.verify()
    fifth_observed.run()
    from scripts import fifth_service,fifth_service_retest
    assert fifth_service.run()==json.loads((evidence/"fifth_service.json").read_text())
    print("PASS  Fitted and deployed policies")
    fifth_service_retest.verify()

    from scripts import dominance,binary_service,binary_service_retest,sample,sample_retest
    from scripts import sample_cross,size,grid_checks,grid_game,grid_retest
    assert binary_service.certificates()==json.loads((evidence/'binary_service.json').read_text())
    binary_service_retest.verify()
    for module in (dominance,sample,sample_cross,size,grid_game,grid_checks):
        tag=module.__name__.split(".")[-1]
        assert json.loads(json.dumps(module.run()))==json.loads((evidence/(tag+'.json')).read_text())
        print("PASS ",tag)
    print("PASS  Independent training curves",sample_retest.verify())
    print("PASS  Six-period game",grid_retest.verify())

    from scripts import feedback,feedback_retest,one_grid,slack_test,refinement,joint_grid
    for module in (feedback,feedback_retest,one_grid,slack_test,refinement,joint_grid):
        stem=module.__name__.split('.')[-1]
        actual=module.run()
        record=json.loads((evidence/(stem+'.json')).read_text())
        if stem=='refinement':
            module.compare(actual,record)
        else:
            assert actual==record
        print('PASS ',stem)

    from scripts import phase_rule, margin, discard, finer
    for module in (phase_rule, margin, discard, finer):
        tag=module.__name__.split('.')[-1]
        assert module.run()==json.loads((evidence/(tag+'.json')).read_text()),tag
        print('PASS',tag,flush=True)
