"""Build the pre-submission review packet. Requires the cited prior Git tree."""
import argparse
import hashlib
import io
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "fa398c08c10159ba1c4cfd3ff2e2eb90634621fd"
PREFIX = "problems/08-six-state-phylogenies/"
OLD = {
    "MANUSCRIPT.md": "490ab190385adc0f1a083de943487fc78e5b4d31c5acae469a859e9e58a5820a",
    "phylogenetics.pdf": "cac075edad7a84467682c98b8df2236e9ce55fe4460516f17aad208c0ae75989",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive(files):
    buf = io.BytesIO()
    sums = "".join(f"{digest(data)}  {p}\n" for p, data in sorted(files.items()))
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in sorted({**files, "SHA256SUMS": sums.encode()}.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 28, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def supplement():
    files = {"replay.sh": (HERE / "replay.sh").read_bytes(),
             "CLADE_CHECK.txt": (ROOT / "CLADE_CHECK.md").read_bytes()}
    for name in ("equitable", "test_equitable", "verify_equitable", "four_fitch", "clade_count"):
        path = f"scripts/{name}.cjs"
        files[path] = (ROOT / path).read_bytes()
    for folder in ("examples", "results"):
        for r in (4, 5):
            path = f"{folder}/equitable_18_r{r}.json"
            files[path] = (ROOT / path).read_bytes()
    for name in ("equitable.csv", "four_fitch.csv", "clade_count.txt"):
        path = "results/" + name
        files[path] = (ROOT / path).read_bytes()
    intro = """Equitable defining characters and the critical leaf number of binary phylogenetic trees

Computational supplement. All inputs are synthetic.
Use Bash, diff and Node.js (tested with 24.22.3). No packages or internet required.
From this directory run 'sha256sum -c SHA256SUMS' and 'bash replay.sh'.

The examples and matching JSON results give the Figure 2 trees and their partitions.
equitable.cjs constructs them. verify_equitable.cjs propagates splits in the
archived outputs and test_equitable.cjs runs the larger construction suite.
four_fitch.cjs uses unordered parsimony. clade_count.cjs counts binary realizations
as described in CLADE_CHECK.txt. The other result files record the expected output.

Files
"""
    files["CONTENTS.txt"] = (intro + "\n".join(sorted([*files, "CONTENTS.txt", "SHA256SUMS"])) + "\n").encode()
    return archive(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path, help="Directory of the two earlier files from fa398c0")
    args = parser.parse_args()
    files = {"supplement.zip": supplement()}
    for name in ("phylogenetics.pdf", "phylogenetics.tex", "SUBMISSION.md", "SOURCES.md"):
        files[name] = (ROOT / name).read_bytes()
    for name in ("COVER_LETTER.md", "PORTAL.txt", "SMindex.html"):
        files[name] = (HERE / name).read_bytes()
    for name, expected in OLD.items():
        if args.previous:
            data = (args.previous / name).read_bytes()
        else:
            data = subprocess.check_output(["git", "show", f"{BASE}:{PREFIX}{name}"], cwd=ROOT)
        if digest(data) != expected:
            raise ValueError(f"Prior version differs for {name}")
        files[f"prior/{name}"] = data
    files["START.txt"] = f"""Internal review packet for SIAM Journal on Discrete Mathematics
28 December 2026. No submission has been made. Do not upload this entire packet.

Read SUBMISSION.md for review questions, build instructions and remaining steps.
The Markdown records use repository-relative links. See the current project at
https://github.com/JaredVogler2/Agentic_maths/tree/main/{PREFIX}
for other linked documents. The PDF and LaTeX source stand alone.

phylogenetics.pdf is a review copy. Add verified authorship and revise its
disclosures only after human review and clarification of the journal's AI policy.
COVER_LETTER.md and PORTAL.txt are drafts. Keep personal details private.
prior/ contains the earlier drafts present at {BASE}.
Check the journal's prior-version rules before uploading those separately.
supplement.zip is the computational snapshot. Extract it separately to run.
SMindex.html supplies index content to transfer to the journal template.
Run 'sha256sum -c SHA256SUMS' from this directory to verify packet contents.
""".encode()
    packet = archive(files)
    with args.output.open("xb") as stream:
        stream.write(packet)
    print(digest(packet), args.output)


if __name__ == "__main__":
    main()
