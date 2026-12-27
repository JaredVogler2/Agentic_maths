"""Pass database.txt from MobleyLab/FreeSolv v0.52. No input edits."""
from collections import Counter
from hashlib import sha256
from math import fsum
from pathlib import Path
import sys

raw = Path(sys.argv[1]).read_bytes().replace(b"\r\n", b"\n")
assert sha256(raw).hexdigest() == "2d13f095713bc39b85f85dd7b4e5483fbb12fc694bf253bb1d92a4c4d484f260"
rows = [[s.strip() for s in line.split(";")] for line in raw.decode().splitlines()
        if line and not line.startswith("#")]
assert len(rows) == len({r[0] for r in rows}) == 642 and all(len(r) == 10 for r in rows)
note = "Experimental uncertainty not presently available, so assigned a default value."
freq = Counter(float(r[4]) for r in rows if r[9] == note)
print("Rows, exact notes, distinct uncertainties, rows at 0.60:", len(rows), sum(freq.values()), len(freq), freq[0.6])
print("GAFF minus experiment (kcal/mol), sensitivity analyses only")
for label, test in [("file", lambda s: False), ("exact note", lambda s: s == note),
                    ("contains default", lambda s: "default" in s)]:
    w, errors = [], []
    for row in rows:
        sigma = 0.6 if test(row[9]) else float(row[4])
        w.append(1 / (sigma**2 + float(row[6])**2))
        errors.append(float(row[5]) - float(row[3]))
    print(label, "flagged", sum(test(r[9]) for r in rows),
          "weighted mean %.6f" % (fsum(x*y for x,y in zip(w,errors))/fsum(w)))
print("Equal weights %.6f" % (fsum(errors)/len(errors)))
