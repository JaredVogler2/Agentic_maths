[Study 07](README.md) · [Working paper](paper.pdf) · [One-page summary](validation.pdf)

# Computational checks for appointment schedules

The project reran **8 of 8 checks successfully** on 31 December 2026, using Python 3.12.14 on Linux. The separate worked example uses standard-library integer or rational arithmetic. Neither agreement between scripts nor a finite run establishes the complete mathematical claim or its novelty.

## Reproduction

Download the [study ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/appointments/study.zip) and extract it. Use a fresh Python environment in the study directory. Review the code before running. Leave assertions enabled and keep an unchanged copy for verification.

```sh
python quickcheck.py
python -m pip install -r requirements.txt
python replay.py appointments
```

The package versions are in [requirements.txt](requirements.txt). After installation, the checks run offline. The [replay script](replay.py) checks each file against the [manifest](SHA256SUMS), runs the calculations in temporary directories and compares outputs. Run times vary. A failed assertion, changed transcript or manifest mismatch calls for investigation.

## Worked example

Compare the six rounded schedules at an idle-to-waiting cost ratio of nine. The full argument treats all positive cost ratios and reoptimizes the appointments.

```text
among six rounded schedules at price ratio 9, CBA costs 2.28018 and CAB 2.30010
```

## Coverage

Compare formal series with high-precision optimizers. Check the finite order switch with the two independent algorithms on the same rational profiles.

The scripts include 198 exact leading-coefficient comparisons, 132 low-cost differences, 72 high-cost ratios and a cover of 18 intervals with 119 cost certificates.

| Program | Evidence | Replay |
| --- | --- | --- |
| [appointments](scripts/appointments.py) | [appointments.txt](evidence/appointments.txt) | Passed |
| [appointment_series](scripts/appointment_series.py) | [appointment_series.txt](evidence/appointment_series.txt) | Passed |
| [appointment_order](scripts/appointment_order.py) | [appointment_order.txt](evidence/appointment_order.txt) | Passed |
| [appointment_swap](scripts/appointment_swap.py) | [appointment_swap.txt](evidence/appointment_swap.txt) | Passed |
| [appointment_quad](scripts/appointment_quad.py) | [appointment_quad.txt](evidence/appointment_quad.txt) | Passed |
| [appointment_path](scripts/appointment_path.py) | [appointment_path.txt](evidence/appointment_path.txt) | Passed |
| [appointment_path_check](scripts/appointment_path_check.py) | [appointment_path_check.txt](evidence/appointment_path_check.txt) | Passed |
| [appointment_uniform](scripts/appointment_uniform.py) | [appointment_uniform.txt](evidence/appointment_uniform.txt) | Passed |

The [path certificates](evidence/appointment_path.json) are compared byte for byte with the regenerated file. The second checker reads the saved file.

## Independent review

Check the two middle gaps and the sign of the swap kernel. Try reproducing the change of order using a different service representation. Test the objective carefully because overtime changes the model.

This is a specified service model and cost function. A comparison of rounded schedules at one price is only a check on that example. Overtime costs can change the objective.

See the [source comparison](SOURCES.md) and [contribution record](AUTHORSHIP.md) before drawing conclusions about novelty. The code and draft arguments came from the same AI-assisted project.
