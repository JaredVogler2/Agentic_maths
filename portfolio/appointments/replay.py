"""Offline replay. Run with Python 3.12 and the documented packages, without -O."""

import argparse, os, pathlib, sys, subprocess, shutil, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

root = pathlib.Path(__file__).resolve().parent
groups = {'appointments': ['appointments', 'appointment_series', 'appointment_order', 'appointment_swap', 'appointment_quad', 'appointment_path', 'appointment_path_check', 'appointment_uniform']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("track", nargs="?", choices=["all"] + list(groups), default="all")
    p.add_argument(
        "--rebuild-rain",
        action="store_true",
        help="Also rediscover all rational LP bases in scratch and validate them.",
    )
    p.add_argument("--jobs", type=int, default=2)
    args = p.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        sys.exit("Disable Python optimization. Tests require assertions.")
    if (root / "SHA256SUMS").exists():
        for line in (root / "SHA256SUMS").read_text().splitlines():
            expected, f = line.split("  ", 1)
            if sha256((root / f).read_bytes()).hexdigest() != expected:
                sys.exit("Archive mismatch: " + f)
        print("Archive manifest OK", flush=True)
    targets = list(
        dict.fromkeys(q for g in groups if args.track in ("all", g) for q in groups[g])
    )
    if args.rebuild_rain and args.track in ("all", "rain") and "rain" in groups:
        targets.append("rain")
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONHASHSEED="0",
    )

    def run(name):
        with tempfile.TemporaryDirectory() as scratch:
            wd = pathlib.Path(scratch)
            for f in ("data", "evidence"):
                (wd / f).mkdir()
            if name in ["appointment_path_check", "appointment_uniform"]:
                shutil.copy(root / "evidence/appointment_path.json", wd / "evidence")
            if name == "tandem_check":
                shutil.copy(root / "evidence/tandem_bias.json", wd / "evidence")
            if name == "erlang_recheck":
                shutil.copy(root / "evidence/erlang_normal.txt", wd / "evidence")
            if name == "weight_audit":
                shutil.copy(root / "evidence/weight_integer.txt", wd / "evidence")
            if name == "parallel_check":
                shutil.copy(root / "evidence/parallel_cover.txt", wd / "evidence")
            if name in ["rain", "check_rain"]:
                for f in ["field_check.csv", "days.csv"]:
                    shutil.copy(root / "data" / f, wd / "data")
                if name == "check_rain":
                    for f in ("days", "events", "deletions"):
                        shutil.copy(root / "evidence" / (f + ".json"), wd / "evidence")
            start = time.monotonic()

            def python(q):
                r = subprocess.run(
                    [sys.executable, "-B", str(root / "scripts" / (q + ".py"))],
                    cwd=wd,
                    env=env,
                    capture_output=True,
                    text=True,
                )
                if r.returncode:
                    raise RuntimeError(q + " failed\n" + r.stdout + r.stderr)
                return r.stdout

            out = python(name)
            if name == "appointment_path":
                if (wd / "evidence/appointment_path.json").read_bytes() != (
                    root / "evidence/appointment_path.json"
                ).read_bytes():
                    raise RuntimeError("Appointment certificates changed")
            if name == "rain":
                out = python("check_rain")
                if out != (root / "evidence/rain_check.txt").read_text():
                    raise RuntimeError("Rain verification changed")
            else:
                log = (
                    root
                    / "evidence"
                    / (
                        {"runs": "runs.csv", "check_rain": "rain_check.txt"}.get(
                            name, name + ".txt"
                        )
                    )
                )
                if out != log.read_text():
                    raise RuntimeError(
                        name
                        + " passed assertions but differs from "
                        + str(log)
                        + "\n"
                        + out[:1000]
                    )
            print(f"PASS  {name}  {time.monotonic() - start:.1f}s", flush=True)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(run, targets))
    print("Completed", len(targets), "checks")


if __name__ == "__main__":
    main()
