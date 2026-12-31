[Study 10](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for planar lipschitz selections

The project reran **7 of 7 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/rain/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py rain --rebuild-rain
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Check one construction on 102 sites against the proposed lower bound near 1.8. Separate that synthetic calculation from the three-channel field illustration.

```text
one 102-site fit passes and the formula gives a full/local lower bound of 1.79999742
```

## Coverage

Verify 3,429 weighted paths, 4,374 transport traversals and 1,792 local or global fits. For 9B check 2,820 rational paths and 1,320 fits. For 9D check 29,300 sparse paths, 40,684 cuts and 5,460 optimizations. The --rebuild-rain option also regenerates the field certificates.

All 24,324 checked cuts satisfy the factor of two, with equality attained. For the separate three-channel field illustration the calendar result is 0.0058426477 for the full fit and 0.0057642408 after the worst supporting deletion.

| Program | Evidence | Replay |
| --- | --- | --- |
| [check_rain](scripts/check_rain.py) | [rain_check.txt](evidence/rain_check.txt) | Passed |
| [calibration](scripts/calibration.py) | [calibration.txt](evidence/calibration.txt) | Passed |
| [strip_transport](scripts/strip_transport.py) | [strip_transport.txt](evidence/strip_transport.txt) | Passed |
| [strip_fit](scripts/strip_fit.py) | [strip_fit.txt](evidence/strip_fit.txt) | Passed |
| [strip_angles](scripts/strip_angles.py) | [strip_angles.txt](evidence/strip_angles.txt) | Passed |
| [strip_angles_lp](scripts/strip_angles_lp.py) | [strip_angles_lp.txt](evidence/strip_angles_lp.txt) | Passed |
| [rain](scripts/rain.py) | [Regenerated certificates checked](evidence/rain_check.txt) | Passed |

The default replay checks the stored [days](evidence/days.json), [events](evidence/events.json) and [deletions](evidence/deletions.json). The command above also refits the linear programs and checks the results through the same rational verifier. The verifier compares the output and permits equivalent optimizer bases.

## Independent review

Reconstruct the axis split in (C6) as the dominant coordinate changes. Check both endpoint signs in (C7). For a field claim, reprocess spectra and preselect tolerance and drift on a new season.

The theorem concerns two coordinates. The separate three-channel rainfall illustration uses filtered historical summaries and a tolerance selected after inspecting the curve. It needs held-out data for a field claim.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
