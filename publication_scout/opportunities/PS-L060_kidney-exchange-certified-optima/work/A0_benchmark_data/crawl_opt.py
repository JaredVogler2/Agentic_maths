#!/usr/bin/env python3
"""Crawl 'Number solved optimally' for all 432 parameter groups (6 sizes x 3 NDD x 4 K x 3 L x 2 weighted, 10
instances each) from the public Shiny results app; append one JSON line per group to opt_groups.jsonl (resumable)."""
import json, subprocess, sys, time, os
D = os.path.dirname(os.path.abspath(__file__))
outp = os.path.join(D, sys.argv[1] if len(sys.argv) > 1 else "opt_groups.jsonl")
rep = sys.argv[2] if len(sys.argv) > 2 else "opt"
done = set()
if os.path.exists(outp):
    for l in open(outp):
        j = json.loads(l); done.add(tuple(j["key"]))
sys.path.insert(0, D)
from parse_shiny import parse
for wt in ["1", "0"]:
    for size in ["50", "100", "200", "500", "750", "1000"]:
        for ndd in ["0.05", "0.1", "0.2"]:
            for K in ["3", "4", "5", "6"]:
                for ch in ["cycle_len", "cycle_len+1", "2*cycle_len"]:
                    key = (size, ndd, K, ch, wt)
                    if key in done: continue
                    for attempt in range(3):
                        try:
                            r = subprocess.run([sys.executable, os.path.join(D, "shiny_query.py"), size, ndd, K, ch, wt, rep],
                                               capture_output=True, text=True, timeout=120)
                            got = json.loads(r.stdout)
                            rows = parse(got)
                            if rows: break
                        except Exception as e:
                            rows = None; time.sleep(5)
                    with open(outp, "a") as f:
                        f.write(json.dumps({"key": key, "report": rep, "rows": rows}) + "\n")
                    time.sleep(1)
