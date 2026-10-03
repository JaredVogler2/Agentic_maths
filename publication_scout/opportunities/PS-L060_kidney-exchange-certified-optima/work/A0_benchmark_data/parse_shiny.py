#!/usr/bin/env python3
"""Parse a shiny_query.py JSON dump into rows (plot, row_label, col_label, value, fraction_text)."""
import json, re, sys
def parse(got):
    out = []
    for plot, v in got.items():
        if not isinstance(v, dict) or not isinstance(v.get("x"), dict): continue
        data = v["x"].get("data", [])
        for tr in data:
            if tr.get("type") != "heatmap": continue
            texts = tr.get("text") or []
            # find matching scatter trace with fraction texts
        hm = [tr for tr in data if tr.get("type") == "heatmap"]
        sc = [tr for tr in data if tr.get("type") == "scatter"]
        for h in hm:
            for row in h.get("text") or []:
                for t in (row if isinstance(row, list) else [row]):
                    m = re.match(r"row: (.*?)<br>column: (.*?)<br>value: (.*)", t or "")
                    if m: out.append([plot, m.group(1), m.group(2), m.group(3)])
        fr = []
        for s in sc:
            tx = s.get("text"); tx = tx if isinstance(tx, list) else [tx]
            cd = s.get("customdata"); cd = cd if isinstance(cd, list) else [cd]
            xs = s.get("x"); xs = xs if isinstance(xs, list) else [xs]
            ys = s.get("y"); ys = ys if isinstance(ys, list) else [ys]
            for a in zip(xs, ys, tx, cd): fr.append([plot] + list(a))
        out.append(["__fractions__", plot, fr])
    return out
if __name__ == "__main__":
    for r in parse(json.load(open(sys.argv[1]))): print(r)
