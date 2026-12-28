# Research data · 28 December 2026

This branch preserves the generated tree, graph and witness files retained from studies [08](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/08-six-state-phylogenies) and [12](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound). [Manuscripts, review packets and study notes](https://github.com/JaredVogler2/Agentic_maths/tree/main/problems/archives/2026-12-28) live on main. The data branch has a separate history to allow a shallow single-branch checkout.

## Contents

| Folder | Included records and provenance |
|---|---|
| [08-six](08-six) | Six-state witnesses for 19–28 leaves. All ten streams match [the census digests](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/08-six-state-phylogenies/results/census.sha256). |
| [08-seven](08-seven) | Seven-state witnesses for 22–33 leaves. All twelve streams match [the archived run](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/08-six-state-phylogenies/results/seven.txt). The counts from 28 onward cover the restricted family in [the proof](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/08-six-state-phylogenies/SEVEN.md). |
| [12-C82](12-C82) | C₈₂ graph stream. The recorded graph digest matches [the census](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/results/covers.txt). |
| [12-C114](12-C114) | Fullgen and buckygen graph streams, the common sorted canonical codes and two sets of covers. The two canonical files were byte-identical. The [canonical comparison](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/results/census114.txt) and [published fullgen cover](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/results/fullgen_covers.txt) hashes match. The original standalone checker accepted both fullproof.bin and alternate.bin for the same 1,008,444 fullgen records. Use fullproof.bin to reproduce the published hash. |
| [12-C124](12-C124) and [12-C126](12-C126) | Graphs and matching witnesses for 2,295,721 and 2,650,866 records respectively. Each pair matches [the archived checksums](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/results/covers.txt). |

The remaining directories preserve exploratory inputs. [08-trials](08-trials) holds two different early assignments and the superseded 25-leaf run. Use the files above for the reported proofs. [12-parents](12-parents) holds small parent streams from the transformation studies. The digests for these exploratory files and alternate.bin were recorded during archiving.

This is the set of retained streams. The studies cover additional orders, with [generation instructions](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/COVERS.md) and [separate checks for 128 and 130](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/WIDE.md). Digest agreement verifies file identity. It cannot establish generator completeness.

## Download and check

The 38 Zstandard files occupy about 701 MiB and expand to about 6.22 GiB. [verify.sh](verify.sh) needs Bash, zstd and sha256sum. Each folder's SHA256SUMS refers to the **uncompressed** bytes. The root SHA256SUMS checks the compressed downloads.

```bash
git clone --depth 1 --single-branch -b research-data-2026-12-28 https://github.com/JaredVogler2/Agentic_maths.git study-data
cd study-data
sha256sum -c SHA256SUMS
bash verify.sh
```

For a single order, download that folder's files and verify it with `bash verify.sh 12-C124`. Use `zstd -d 12-C124/graphs.pc.zst` and `zstd -d 12-C124/witnesses.bin.zst` to recover the input files in that folder. The .bin files are fixed-width vertex labels. The [.pc and witness format](https://github.com/JaredVogler2/Agentic_maths/tree/10dbb042adad12fcb1e94a58824428e07c36d6b5/problems/12-fullerene-clar-bound/COVERS.md#what-the-witness-proves) is documented in study 12.
