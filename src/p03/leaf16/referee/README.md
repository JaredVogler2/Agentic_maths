# Independent referee re-implementation (2026-10-02)

These scripts share no code with `../attach_T.py` or `../attach_R.py`. Report: `research/P03_LEAF16_REFEREE_2026-10-02.md`.
* `ref_check.py`: attaches T to a 15-vertex base by two methods. `cegar` uses a Glucose4 master and a Minisat22
  colouring oracle, with no partition enumeration. `cpsat` uses OR-Tools CP-SAT with its own bitmask partition
  enumerator.
* `ref_attachR.py`: an independent version of the T′ attachment to a 12-vertex core.
* `ref_a2filter.py`: independent construction of the α = 2 bases from geng output.

Paths inside the scripts may refer to the session scratchpad; adjust them to `results/P03/leaf16/` to re-run.
