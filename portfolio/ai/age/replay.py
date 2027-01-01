"""Run the exact offline checks on both contraction arguments."""
from pathlib import Path
import json

from scripts.checks import audit
from scripts import transient, windows, window_controls as controls
import quickcheck

EVIDENCE = Path(__file__).resolve().parent / "evidence"


def main():
    quickcheck.main()
    profile = transient.audit()
    assert profile == json.loads((EVIDENCE/"transient.json").read_text(encoding="ascii"))
    print("PASS  Synchronized transient",profile["finite_slot_laws"],"slot laws,",
          profile["age_transitions"],"transitions, max TV",profile["max_tv"])
    from scripts import profile_check
    independent = json.loads((EVIDENCE / "profile_check.json").read_text())
    assert independent["exact_outcome_pairs"] == profile_check.exact()
    estimates = profile_check.profile()
    for k,v in estimates.items():
        assert abs(v-independent["max_profile_errors"][str(k)]) < 1.e-9
    print("PASS  Independent overload comparisons",independent["exact_outcome_pairs"],
          "outcome pairs and 80 additional profiles")
    counts = controls.sign_checks()
    assert counts == (17892,52164,14700)
    print("PASS  Slow, fast and backward sign checks",*counts)
    assert controls.cutoff_check() == 4116
    counts = controls.old_cut_check()
    assert counts == (6912,2376,272)
    print("PASS  4116 cut tests. Labelled histories, surplus resets, old tails",*counts)
    expected = json.loads((EVIDENCE/"results.json").read_text(encoding="ascii"))
    actual = audit()
    assert actual == expected, (actual,expected)
    print("PASS  Reference grid",actual["fluid"])
    print("PASS  Labelled transitions",actual["finite"],"and",len(actual["bounds"]),"binomial pairs")
    extended = windows.run()
    assert extended == json.loads((EVIDENCE/"windows.json").read_text(encoding="ascii"))
    print("PASS  Additional calibrations",extended["cuts_only"])
    for key in ("all_first_four_age_merges","whittle_fluid","finite_populations"):
        item = extended[key]
        print("PASS ",key,"histories",item["histories"],"slots",item["slots"],
              "one-sided steps",item["steps"],"long blocks",item["blocks"])
        print("      Short blocks under parameter test",item["short_blocks_screened"],
              "or local test alone",item["short_blocks_local"])
    noisy = extended["finite_populations"]
    assert noisy["all_tail_comparisons"] == noisy["slots"] == 3560
    assert noisy["unequal_profiles"] == 2976
    print("PASS  All-tail comparisons",noisy["all_tail_comparisons"],
          "with unequal profiles",noisy["unequal_profiles"])
    x,y,_ = controls.witness()
    assert extended["slow_drop_witness"]["first_slow_drop"] == [252,f"{x:.10f}",f"{y:.10f}"]
    print("PASS  Descending cohort and ascending tail calculations agree on the delayed loss of priority.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    main()
