"""Compare every independently reconstructed result with the stored record."""
import json
from pathlib import Path
from scripts import conditioning, large, lines, extension, monotone


def audit():
    return {"trees":conditioning.audit(), "branching":large.audit(), "other":lines.audit()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    expected = json.loads((Path(__file__).parent / "evidence" / "results.json").read_text())
    actual = audit()
    for key in actual:
        assert actual[key] == expected[key], key
        print("PASS ",key,actual[key] if key!="branching" else
              f"{len(actual[key]['examples'])} lower examples and {actual[key]['deep_cuts']} deep cuts")
    assert actual == expected
    root = Path(__file__).parent / "evidence"
    extra = dict(rational_branches=extension.moment_check(),
                 enumerated=extension.small(), compressed=extension.compressed())
    assert extra == json.loads((root / "extension.json").read_text())
    print("PASS  Unbounded degree", extra["rational_branches"], "moment checks,",
          extra["enumerated"]["failure_certificate_checks"], "failure certificates,",
          extra["compressed"]["trees"], "compressed trees")
    dnf = dict(toy=monotone.small_instances(), coverage=monotone.coverage(),
               scales=monotone.scales())
    assert dnf == json.loads((root / "monotone.json").read_text())
    print("PASS  Monotone DNF", dnf["toy"]["designs"], "toy designs,",
          dnf["toy"]["control_data_prefix_triples"], "input and prefix triples,",
          dnf["coverage"]["hypergeometric_bounds"], "coverage bounds")
    from scripts import terms
    costs = dict(lower=terms.lower_controls(), upper=terms.event_histories(),
                 scales=terms.scale_checks())
    assert costs == json.loads((root / "terms.json").read_text())
    print("PASS  Term budget", costs["upper"]["models"], "monotone functions,",
          costs["upper"]["downward_histories"], "histories,",
          costs["lower"]["prefix_triples"], "prefix cases")
    from scripts import transcripts, sparse
    paths = dict(short_transcript=transcripts.check_lemma(),
                 conditional_experiments=transcripts.shifted())
    assert paths == json.loads((root / "transcripts.json").read_text())
    print("PASS  Transcript comparisons", paths["short_transcript"]["downbias_checks"],
          "conditional probabilities,", paths["conditional_experiments"]["transcript_tilts"],
          "changes of law")
    lists = sparse.main()
    assert lists == json.loads((root / "sparse.json").read_text())
    print("PASS  Sparse DNF", lists["exhaustive_four_label"]["assignments"],
          "four-label cases,", lists["overlapping"]["assignments"], "stress cases,",
          lists["padding"]["cases"], "padded optima")
    from scripts import literals
    size = literals.run()
    assert size == json.loads((root / "literals.json").read_text())
    print("PASS  Literal budgets", size["inputs"], "prefix cases,",
          size["packets"], "disjoint families,", size["scale_checks"], "scale checks")

    from scripts import trials, charges
    unrestricted = trials.audit()
    assert unrestricted == json.loads((root / 'trials.json').read_text())
    inputs = sum(group['assignments'] for group in [unrestricted['enumeration'],unrestricted['larger']])
    print('PASS  Unrestricted trees',inputs,'assignments')
    check = charges.run()
    assert check == json.loads((root / 'charges.json').read_text())
    print('PASS  Path estimates',check['totals']['query_invariance'],'branch events')

    from scripts import full, census
    general = full.run()
    assert json.loads(json.dumps(general)) == json.loads((root / 'full.json').read_text())
    print('PASS  General AND/OR',general['partition']['partitions'],'partitions,',
          general['finite']['direct_group_completions'],'direct completions')
    small = census.run()
    assert small == json.loads((root / 'census.json').read_text())
    print('PASS  Read-once census',sum(r['shapes'] for r in small),'shapes,',
          sum(r['truth_table_retests'] for r in small), 'truth-table retests,',
          small[-1]['max_ratio'], 'largest ratio with eleven tests')

    from scripts import order, scheme, exact_interval
    approx=order.run()
    assert approx == json.loads((root/'order.json').read_text())
    print('PASS  Computable order',approx['counts']['cases'],'cases,',
          approx['counts']['prefixes'],'subset checks')
    close=scheme.run()
    assert close == json.loads((root/'scheme.json').read_text())
    print('PASS  Approximation scheme',close['exchange']['assignments'],'assignments,',
          close['compress']['dates'],'date checks,',close['merge']['cases'],'merge tables')
    hard=exact_interval.run()
    assert hard == json.loads((root/'exact_interval.json').read_text())
    print('PASS  Interval reduction',hard['instances'],'instances,',
          hard['item_heads'],'item prefixes,',hard['special_heads'],'special prefixes')

    from scripts import coupon_check, restart_check, block_check, merge_check, early_stop
    for challenge in (coupon_check, restart_check, block_check, merge_check, early_stop):
        key=challenge.__name__.split('.')[-1]
        assert challenge.run()==json.loads((root/(key+'.json')).read_text())
        print('PASS  Independent audit',key)

    from scripts import strong,duplicates,weighted,early
    for challenge in (strong,duplicates,weighted,early):
        key=challenge.__name__.split('.')[-1]
        result=json.loads(json.dumps(challenge.run()))
        assert result==json.loads((root/(key+'.json')).read_text()),key
        print('PASS  Ordering checks',key)
