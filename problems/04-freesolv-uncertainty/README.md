# FreeSolv uncertainty estimates

[All problems](../README.md) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Computational chemistry** · Pilot · 27 December 2026

## Research question

How sensitive are hydration-energy comparisons to uncertainty provenance? [FreeSolv](https://scispace.com/papers/freesolv-a-database-of-experimental-and-calculated-hydration-f2z0kn89zl?utm_source=chatgpt&utm_medium=tool) and its [update](https://scispace.com/papers/approaches-for-calculating-solvation-free-energies-and-2jftdr0p2l?utm_source=chatgpt&utm_medium=tool) document the dataset. The narrow issue is how an automated evaluator interprets a recurring note.

## Evidence and limits

In [v0.52](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt), 538 of 642 rows carry exactly the same default-only note yet contain 39 distinct experimental uncertainties. Of these, 431 use 0.60 kcal/mol. The inverse-variance-weighted signed error of GAFF minus experiment is **+0.176** as recorded, **+0.117** if those 538 uncertainties are set to 0.60, and **+0.262** if that substitution covers all 583 notes containing “default”. [Results](results/freesolv.txt)

## Next test

Trace the 107 nonmodal exact-note values to primary sources, retaining documented overrides. Compare two prediction methods on identical compounds with source-level resampling. Close the ranking question if results are insensitive. Identical wording need not imply identical uncertainty.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [freesolv.py](scripts/freesolv.py)
- Saved outputs — [freesolv.txt](results/freesolv.txt)
