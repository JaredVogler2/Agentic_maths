"""Build self-contained external-review packages from a checkout or verified snapshot."""
from pathlib import Path
import argparse
from hashlib import sha256
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent.parent
PACKETS = {
    "09-five-stage-designs": (
        "calendars",
        ["CALENDAR_REVIEW.md", "REFEREE_CHECK.md", "MIXTURES.md"],
        ["mixture.py", "mixture_scan.cpp", "calendar_checks.py",
         "referee.py", "referee_cross.py", "tilt_scan.py"],
        ["mixture.txt", "mixture_scan.txt", "calendar_checks.txt",
         "referee.txt", "referee_cross.txt", "tilt_scan.txt"]),
    "10-neural-operator-transfer": (
        "selection",
        ["REVIEW.md", "UNCERTAINTY.md", "POLYTOPES.md"],
        ["uncertain.py", "reduced.py", "polytope_audit.py", "three_systems.py",
         "check_uncertain.py"],
        ["uncertain.json", "panel.csv", "reduced.txt", "polytope_audit.txt",
         "three_systems.txt", "uncertain.txt", "check_uncertain.txt"]),
    "11-crystal-grid": (
        "crystal",
        ["GLOBAL.md", "PLANES.md", "TUBES.md", "LOCAL_PACKING.md",
         "SLABS.md", "MANUSCRIPT.md", "ROBUSTNESS.md"],
        ["cluster_audit.py", "local_packing.py", "check_slabs.py", "primitive.py",
         "blocks.py", "verify_tubes.py", "verify_planes.py", "verify_global.py",
         "global_boxes.cpp", "ewald2.py", "field_audit.py", "search_global.py",
         "search_tubes.py"],
        ["global.json", "planes.json", "global_nodes.txt", "global.txt", "planes.txt",
         "cluster_audit.txt", "local_packing.txt", "contacts.txt", "blocks.txt",
         "primitive.txt", "field_audit.txt"]),
}


def build(directory, name, stem, docs, scripts, results):
    base = ROOT / name
    prefix = name[:2]+"-"+stem+"-review"
    members = [stem+".pdf", stem+".tex", "SOURCES.md", "external/START.md",
               "external/REPORT.pdf", "external/replay.sh", *docs]
    members += ["scripts/"+p for p in scripts]+["results/"+p for p in results]
    files = {p: (base / p).read_bytes() for p in members}
    files["OPEN_FIRST.txt"] = (
        "External review copy | 28 December 2026\n\n"
        f"Read {stem}.pdf and external/START.md. The latter lists the review questions.\n"
        "An optional fillable response sheet is in external/REPORT.pdf.\n"
        "For the complete offline check, run bash external/replay.sh here.\n"
        "The checksums apply to the unchanged package. Save any responses separately.\n"
        "Historical links outside these files refer to the full public repository at\n"
        f"https://github.com/JaredVogler2/Agentic_maths/tree/main/problems/{name}\n"
        "The packet includes the manuscript evidence. Earlier studies and upstream\n"
        "source downloads are available separately through the repository.\n"
    ).encode()
    files["SHA256SUMS"] = "".join(f"{sha256(b).hexdigest()}  {p}\n"
                                  for p, b in sorted(files.items())).encode()
    target = directory / (prefix+".zip")
    with ZipFile(target, "x") as z:
        for p, data in sorted(files.items()):
            info = ZipInfo(prefix+"/"+p, (2026, 12, 28, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if p.endswith(".sh") else 0o100644) << 16
            z.writestr(info, data)
    print(target.name, len(files), sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    out = parser.parse_args().directory
    out.mkdir(parents=True, exist_ok=True)
    for folder, spec in PACKETS.items():
        build(out, folder, *spec)
