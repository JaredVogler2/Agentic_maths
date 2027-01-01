"""Independent summary of the held-out marginal movement from the saved counts."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parents[1]/"evidence"


def report(folder=HERE):
    out = ["task calibration max_TV within_1/16"]
    delta = defaultdict(list)
    with (folder/"histograms.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            names = ("first","second","tail")
            x = [int(row[k]) for k in names]
            y = [int(row["test_"+k]) for k in names]
            tv = sum(abs(F(a,sum(x))-F(b,sum(y))) for a,b in zip(x,y))/2
            delta[row["task"],row["training_half"]].append(tv)
    for (name,fold),dist in sorted(delta.items()):
        assert len(dist)==6
        out.append(f"{name} {fold} {max(dist)} {int(max(dist)<=F(1,16))}")
    certified = 0
    with (folder/"designs.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if max(delta[row["task"],row["training_half"]])<=F(1,16):
                assert F(row["test_observed"])>=F(row["test_robust"])>=F(row["tv_robust"])
                certified += 1
    out.append(f"Designs with held-out histograms in the ambiguity set: {certified}")
    return "\n".join(out)+"\n"


if __name__=="__main__":
    print(report(),end="")
