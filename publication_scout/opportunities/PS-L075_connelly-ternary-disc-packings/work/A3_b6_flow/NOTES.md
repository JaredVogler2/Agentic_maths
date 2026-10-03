# A3: r6 <-> 1 flow (implicit system of Fernique 2022, lower_bound.sage)
Tried 2026-10-03: solved the 10 polynomial equations numerically (scipy least squares, 400 random starts, r = 0.45),
reading the configuration as one unit disc per cell, periods (x1,0), (x2,y2), small discs d3, d4, d5 plus their point
reflections through (x1/2, 0). Every solution found overlaps by about 0.73, so the reading of the cell is wrong.
Abandoned for this run. The flow matters for ratios in (0.349, 1), for example near-miss case 87 (s = 0.356).
Dead approach for now: see work/SEARCH_LEDGER.md.
