#!/usr/bin/env python3
"""Count instances flagged with LB < UB in the 2013 Otto 'Details' xlsx files."""
import openpyxl, glob
tot=0
for f in sorted(glob.glob('../data/Details*.xlsx')):
    ws=openpyxl.load_workbook(f,read_only=True,data_only=True).worksheets[0]
    off=1 if 'medium' in f else 0
    rows=[r for r in list(ws.iter_rows(values_only=True))[2:] if r[0] is not None]
    opn=[r[1+off].strip() for r in rows if r[7+off]!=r[8+off]]
    tot+=len(rows)
    print(f"{f}: rows checked {len(rows)}, LB<UB {len(opn)}; first: {opn[:4]}")
print(f"total rows checked {tot}")
