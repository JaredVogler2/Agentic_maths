"""Verify public archives and export derived distributions, with no engine identifiers."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError
from zipfile import ZipFile

from metrics import TICKS, ceil_div, evaluate
from bounds import actual_comparison
from math import expm1, fsum

if not __debug__:
    raise RuntimeError("Run without -O.")
ROOT = Path(__file__).resolve().parents[1]
NASA = ("https://data.nasa.gov/docs/legacy/CMAPSSData.zip", 12425978,
        "74bef434a34db25c7bf72e668ea4cd52afe5f2cf8e44367c55a82bfd91a5a34f")
ZENODO = ("https://zenodo.org/records/21330745/files/zenodo_upload_package.zip?download=1", 12030424,
          "8cd12ee0a2d77575de2272c7d5f9e7a0831cf230b7f9488e8ce49ce727d3718b")
MAIN = "20260707_190352_104b1180_081591bd"
TUNED = "20260707_202754_81c692e7_f26878cc"
NAMES = ["cnn_lstm_dualattn", "functional_mlp", "lgbm", "lstm", "transformer"]
BASE = "regime_conformal_rul/results/runs/"


def archive(source, path):
    url, size, digest = source
    if path:
        b = path.read_bytes()
    else:
        def get(link):
            req = Request(link, headers={"User-Agent": "Mozilla/5.0 (compatible; scholarly reproducibility check)"})
            with urlopen(req, timeout=90) as response:
                return response.read(size+1)
        try:
            b = get(url)
        except URLError:
            if source != NASA:
                raise
            b = get("https://zenodo.org/records/15346912/files/CMAPSSData.zip?download=1")
    assert len(b) == size and sha256(b).hexdigest() == digest
    return ZipFile(BytesIO(b))


def truth(y):
    return [[v, n] for v, n in sorted(Counter(y).items())]


def summarize(y, p):
    n = len(y)
    ticks = [round(x*TICKS) for x in p]
    order = sorted(range(n), key=ticks.__getitem__)
    scores = [ticks[i] for i in order]
    raw_order = sorted(range(n), key=p.__getitem__)
    cuts = [0] + [ceil_div(j*n, 10) for j in range(1, 4)] + [n]
    quartiles = [ceil_div(j*n, 4) for j in range(5)]
    for k in sorted(set(cuts[1:-1]+quartiles[1:-1])):
        assert scores[k-1] < scores[k] and set(order[:k]) == set(raw_order[:k])
    ranked = [y[i] for i in order]
    # True-label order within a quartile and exact error-to-engine pairings are discarded.
    group_counts = [truth(ranked[a:b]) for a, b in zip(quartiles, quartiles[1:])]
    service = [[sum(v <= h for v in ranked[a:b]) for h in [15, 30, 60]]
               for a, b in zip(cuts, cuts[1:])]
    budget = evaluate(q-TICKS*t for q, t in zip(ticks, y))
    return {"forecast_ticks": scores, "quartile_truth_counts": group_counts,
            "service_counts": service, "score_budget": budget}


def check_native(y, p, panel):
    """Independent test for sensitivity to rounding before export."""
    def cost(a, b):
        errors = [x-t for x, t in zip(a, b)]
        return (fsum(e*e for e in errors),
                fsum(expm1(max(e/10, -e/13)) for e in errors),
                fsum(expm1(max(e/13, -e/10)) for e in errors))
    budget = cost(p, y)
    pairs = sorted(zip(p, y))
    p0 = [x for x, _ in pairs]
    true = sorted(y)
    n = len(true)
    for h in (15, 30, 60):
        r = sum(z <= h for z in true)
        for cap in (1, 2, 3):
            k = ceil_div(n*cap, 10)
            result = actual_comparison(true, panel, h, cap)
            assert result["observed"] == sum(z <= h for _, z in pairs[k:])
            for section in ("unrestricted", "quartiles"):
                if section == "quartiles":
                    cuts = [ceil_div(j*n, 4) for j in range(5)]
                else:
                    cuts = [0, n]
                intervals = list(zip(cuts, cuts[1:]))
                base = [z for lo, hi in intervals for z in sorted(v for _, v in pairs[lo:hi])]
                lo, hi = next((a,b) for a,b in intervals if a <= k < b)
                pool = base[lo:hi]
                u = sum(v <= h for v in pool)
                after = sum(v <= h for v in base[hi:])
                for name, idx in (("common", 1), ("printed", 2)):
                    value = result[section][name]
                    # Test both sides of the reported boundary with native floating scores.
                    for m in [value, value+1]:
                        take = u+after-m
                        if take < 0 or k-lo-take > len(pool)-u:
                            continue
                        selected = set(range(take)) | set(range(u, u+k-lo-take))
                        chosen = [v for j, v in enumerate(pool) if j in selected]
                        rest = [v for j, v in enumerate(pool) if j not in selected]
                        c = cost(p0, base[:lo]+chosen+rest+base[hi:])
                        assert (c[0] <= budget[0] and c[idx] <= budget[idx]) == (m == value)


def extract(nasa_file, yan_file):
    import pyarrow.parquet as parquet
    nasa = archive(NASA, nasa_file)
    depot = archive(ZENODO, yan_file)
    panels = {}
    for i, expected in enumerate((100, 259, 100, 248), 1):
        subset = "FD00"+str(i)
        actual = list(map(int, nasa.read("RUL_"+subset+".txt").split()))
        y = [min(v, 125) for v in actual]
        assert len(y) == expected
        # The unit-count check catches the known FD004 train/test count mismatch.
        train_n, test_n = [len(set(r.split()[0] for r in nasa.read(split+"_"+subset+".txt").splitlines()
                                   if r.strip())) for split in ("train", "test")]
        assert test_n == len(y) and train_n == [100, 260, 100, 249][i-1]
        panels[subset] = {"truth_counts": truth(y), "runs": {}}
        for name in NAMES + ["tuned_transformer"]:
            run_id = TUNED if name.startswith("tuned_") else MAIN
            path = BASE + run_id + "/prediction_cache/" + name.removeprefix("tuned_") + "_" + subset + ".parquet"
            table = parquet.read_table(BytesIO(depot.read(path)), columns=["split", "y_true", "y_pred"],
                                       use_threads=False).to_pydict()
            rows = [(target, forecast) for split, target, forecast in
                    zip(table["split"], table["y_true"], table["y_pred"]) if split == "test"]
            assert [v for v, _ in rows] == y
            forecasts = [p for _, p in rows]
            panel = summarize(y, forecasts)
            check_native(y, forecasts, panel)
            panels[subset]["runs"][name] = panel
    return panels


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nasa", type=Path, help="local copy of the original NASA zip")
    parser.add_argument("--archive", type=Path, help="local copy of the Yan 2026 zip")
    parser.add_argument("--output", type=Path, help="new filename to write instead of comparing")
    args = parser.parse_args()
    panels = extract(args.nasa, args.archive)
    if args.output:
        with args.output.open("x", encoding="ascii") as stream:
            json.dump(panels, stream, separators=(",", ":"))
            stream.write("\n")
    else:
        assert panels == json.loads((ROOT / "evidence/distributions.json").read_text(encoding="ascii"))
    print("PASS. Two hashes, 24 test partitions, 4,242 forecasts and all service cut positions.")
