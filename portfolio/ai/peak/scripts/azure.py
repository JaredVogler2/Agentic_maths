"""Reproduce the ordered Azure length extract with attribution in SOURCES.md."""
import csv
import hashlib
import io
import sys
from pathlib import Path

REV = "77ed9f007086c68a9780a2091a1259523fef508d"
ROOT = "https://raw.githubusercontent.com/Azure/AzurePublicDataset/" + REV + "/data/"
DIGESTS = {
    "code": "54e9a6d2a4bd06ba1e060304b900abbc74cbea53de96506e60fe5bb4f2277fb6",
    "conv": "2f1e5b666d4e3055fdbba98598ce2ec307767b9064e03e2fa46676dbcc7d0bf8",
}
HERE = Path(__file__).resolve().parents[1]
ARCHIVE = HERE / "evidence" / "azure_lengths.csv"


def extract(folder=None):
    out = io.StringIO()
    write = csv.writer(out, lineterminator="\n").writerow
    write(["trace", "prompt", "generated"])
    for trace, expected in DIGESTS.items():
        name = "AzureLLMInferenceTrace_" + trace + ".csv"
        if folder is None:
            from urllib.request import urlopen
            with urlopen(ROOT + name, timeout=60) as f:
                data = f.read(2_000_000)
        else:
            data = (Path(folder) / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Check source bytes for " + name)
        rows = csv.reader(io.StringIO(data.decode("utf-8")))
        if next(rows) != ["TIMESTAMP", "ContextTokens", "GeneratedTokens"]:
            raise ValueError("Unexpected Azure schema")
        for _, p, g in rows:
            write([trace, int(p), int(g)])
    return out.getvalue()


if __name__ == "__main__":
    regenerated = extract(sys.argv[1] if len(sys.argv) > 1 else None)
    if regenerated != ARCHIVE.read_text(encoding="utf-8"):
        raise ValueError("Extract differs from frozen input")
    print("Azure source checksums and ordered token pairs match.")
