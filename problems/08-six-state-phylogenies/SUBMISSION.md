# Review and submission record

**28 December 2026 · Pre-submission review.** [PDF draft](phylogenetics.pdf) · [LaTeX source](phylogenetics.tex) · [Previous draft](MANUSCRIPT.md) · [Literature record](SOURCES.md) · [Separate quartet note](QUARTET_CLOSURE.md)

## Journal and submission files

The working venue is the [SIAM Journal on Discrete Mathematics](https://www.siam.org/publications/siam-journals/siam-journal-on-discrete-mathematics/). Its [editorial policy](https://sidma.siam.org/html/sidma_editorial_policy.html) explicitly covers discrete methods in computational biology. The journal published the four-character and bounded-state results cited in this paper. The proposed contribution is a construction at every admissible load count m ≥ 4, the exact threshold under a state cap and a limitation on linked quartets.

**Status on 28 December 2026.** Prepared for human review. No submission has been made. The [portal](https://sidma.siam.org/cgi-bin/main.plex) has received no files. No author identity, consent, rights certification or statement of exclusive submission has been inferred from repository ownership.

| File | Use |
|---|---|
| [PDF](phylogenetics.pdf) and [source](phylogenetics.tex) | Nine pages with both figures inline, numbered statements, running title, keywords, MSC codes and alphabetical references. Revise the review label, byline and disclosure after author review. |
| [Draft letter](submission/COVER_LETTER.md) | States the contribution, public history, revisions and AI roles. Obtain approval of the final wording and signature. |
| [Portal text](submission/PORTAL.txt) | Title, running title, abstract, classification and draft declarations. Complete author information privately. |
| [Supplement index](submission/SMindex.html) and [replay](submission/replay.sh) | A single code archive with fixed inputs and expected output. The HTML supplies a description and justification. The linked publisher template could not be retrieved, so transfer the text to the [official template](https://epubs.siam.org/pb-assets/files/SMindex.html) before upload. |
| [Packet builder](submission/pack.py) | Creates a local review ZIP with the above files, a checksummed computational supplement and the two prior drafts present at [fa398c0](https://github.com/JaredVogler2/Agentic_maths/tree/fa398c08c10159ba1c4cfd3ff2e2eb90634621fd/problems/08-six-state-phylogenies). The outer ZIP is a working folder. Upload the appropriate individual files only after approval. |

Use a Git checkout containing the cited revision, Python 3, Bash, unzip, GNU sha256sum, diff and Node.js (tested with 24.22.3). From the problem directory run

```bash
set -euo pipefail
d=$(mktemp -d)
python3 submission/pack.py "$d/review.zip"
unzip -q "$d/review.zip" -d "$d/kit"
(cd "$d/kit" && sha256sum -c SHA256SUMS)
unzip -q "$d/kit/supplement.zip" -d "$d/tests"
(cd "$d/tests" && sha256sum -c SHA256SUMS && bash replay.sh)
```

Outside a checkout, pass `--previous DIRECTORY` with the earlier MANUSCRIPT.md and phylogenetics.pdf from that revision. The builder verifies both by digest. Use a fresh output path. Rebuild after each approved change.

## Build the manuscript

The LaTeX file contains its two vector figures and six bibliography entries. From this directory, run the following in Bash with a TeX Live installation including Latin Modern, AMS, TikZ, microtype, geometry, fancyhdr, booktabs, caption and hyperref. No BibTeX pass or external image files are needed.

```bash
set -eu
out=$(mktemp -d)
export SOURCE_DATE_EPOCH=1798416000 FORCE_SOURCE_DATE=1
for pass in 1 2 3
do
  pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode \
    -output-directory="$out" phylogenetics.tex > "$out/pass-$pass.log"
done
printf '%s\n' "$out/phylogenetics.pdf"
```

The draft was checked with pdfTeX 1.40.26. The nine pages rendered in Poppler. We disabled the build-directory-dependent PDF trailer ID. Two independent builds in different directories produced identical bytes under this toolchain. All 50 internal PDF links resolved. The optional EPS converter reports disabled shell escape and is unused. The six source identifiers and the public code link are embedded as external links. Rendering does not establish that every remote endpoint remains available.

## Mathematical review

| Result | Internal check on 28 December | Outstanding check |
|---|---|---|
| Theorem 1 and Lemma 3 | Each edge has a fixed witness in a competitor. A path in the source need only end in a competitor side. One disjoint pair at each fork starts the argument. The second traversal proves all three sides disjoint before extending towards a parent. | Have a specialist try to break either traversal when adjacent forks have different incoming families. Compare the recovery condition with earlier four-character constructions. |
| Lemma 4 | Restriction retains disjoint spans. The two branches at every marked neighbor contain unmarked leaves. Convexity puts each attachment strictly inside its own pendant path, including in a nonbinary competitor. At remainder m−1 all reduced loads equal q+1. | Review the unsuppressed retained subtree and the distinctness of lifted characters. The separated-cherry technique itself is prior work. |
| Corollary 2 | All nine central edges of the internal snowflake have exactly one distinguishing character by local degree three. This avoids assuming equality in the count. Each rearrangement preserves convexity even if the branch interiors contain other changes. | Check the core argument independently against the known three-character characterization. The full worst-case formula is stated for n ≥ 12 only. |
| Proposition 5 | On the double complete binary tree, each of four adjacent internal edges contributes a distinct branch to the central quartet. Each root-to-leaf path includes h−1 internal edges. | Compare with later versions of Li and Long. The proof uses linkage for every adjacent pair in their Definition 2.1. Connectedness of a graph of selected links alone is weaker. |
| Separate note | The [five-taxon argument](QUARTET_CLOSURE.md) uses sibling palettes, a different coloring from Theorem 1. It states the three inferences in rule (F) and gives elementary packing for n−3 ≥ 17(r−1)+1. | Check the closure convention, the cherry-extension induction and prior quartet results. The note is outside the paper. |

For Figure 2 the edge colors were recovered from the two archived partitions by testing which character has no state across each internal edge. The cuts matched the labels drawn for all 15 edges in each panel. The [split propagation](EQUITABLE_TESTS.md) and [parsimony tests](FOUR_FITCH.md) are checks of the earlier construction. They do not establish the new quartet claims.

A second internal reader found that the induced forest used in counting can also contain pendant edges from singleton states. The revised argument only injects the distinguished internal edges into this forest, which suffices. The reader also checked the application of linkage, cherry lifting and the explicitly stated closure rule. These checks do not constitute independent external review.

For this revision an additional reader checked the split-region argument and both induction passes, the retained marked neighbors and disjoint attachment paths, the snowflake swap and the h = 2 boundary of Proposition 5. No blocking gap emerged in this internal review. The [new direct count](CLADE_CHECK.md) checked 1,926 partition systems plus three larger examples. Each 18-leaf deletion control had multiple realizations. The earlier computational checks and the count do not establish the infinite claims.

## Before submitting

1. Have qualified human authors verify every proof, determine substantive contributions and approve the exact manuscript. Check priority, particularly the full Huber–Moulton–Steel construction. Verify the use of “at most r” in [Li and Long v1](https://arxiv.org/abs/2606.06905v1), since [Long and Wang v1](https://arxiv.org/abs/2508.15533v1) use a different convention. See the [source audit](SOURCES.md).
2. Confirm eligibility with the journal. The journal-specific instructions were accessible, but the full [publisher guidance](https://epubs.siam.org/journal-authors) on AI could not be verified. AI contributed to proof development, implementation, verification, literature searches, figures and writing. Ask the editorial office how it treats these roles, including any required human rewriting and disclosures. Confirm the journal's treatment of the public drafts. The editorial policy requires disclosure of prior publication on page one and in the letter, a summary of changes and copies of prior work. The packet treats the repository drafts conservatively. Add any other relevant history.
3. Follow the [author instructions](https://sidma.siam.org/cgi-bin/main.plex?form_type=display_auth_instructions). Obtain the author order, affiliations, corresponding author, postal addresses, work telephone numbers and emails privately. Confirm current format, competing interests, funding, rights, any fees and other declarations. Check that no concurrent submission or other publication conflicts with journal policy. Suggested editors and reviewers are optional.
4. Follow the [supplementary instructions](https://sidma.siam.org/html/sidma_ejp_tips.htm). Verify the right to publish the code and include the code snapshot and its index with the initial submission. Check the final PDF, figure labels, length, metadata, earlier versions and extracted replay before any author approves files in the portal.
