# Review and submission record

**28 December 2026 · Internal draft.** [PDF draft](phylogenetics.pdf) · [LaTeX source](phylogenetics.tex) · [Previous draft](MANUSCRIPT.md) · [Literature record](SOURCES.md) · [Separate quartet note](QUARTET_CLOSURE.md)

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

The draft was checked with pdfTeX 1.40.26. The nine pages rendered in Poppler. We disabled the build-directory-dependent PDF trailer ID. Two independent builds in different directories produced identical bytes under this toolchain. All 49 internal PDF links resolved. The optional EPS converter reports disabled shell escape and is unused. The six source identifiers and the public code link are embedded as external links. Rendering does not establish that every remote endpoint remains available.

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

## Before submitting

1. Obtain responsible human verification of each proof and the cited records. Record substantive contributions, confirm authorship, order, contact information and affiliations, and obtain approval of the exact draft. No author names have been inferred from repository ownership.
2. Check later preprints, citations and full texts for prior constructions or equivalent results. Keep the [source record](SOURCES.md) current. The draft takes “r-state” to mean at most r states, as in [Li and Long v1](https://arxiv.org/abs/2606.06905v1). [Long and Wang v1](https://arxiv.org/abs/2508.15533v1) define it differently in Section 3.1.
3. Choose a venue and apply its requirements for AI disclosure, anonymity, conflicts, funding, data availability, licensing and prior dissemination. AI agents developed and checked mathematical arguments, wrote and ran programs, and prepared the text and figures. The [public evidence history](../records/README.md) includes an [earlier argument and implementation](https://github.com/JaredVogler2/Agentic_maths/tree/a94d224bbda11820359ca7b1e26daed3f6d96f47/problems/08-six-state-phylogenies). Account for this history and check rights before further dissemination. The archive link may reveal identity during anonymous review.
4. Rebuild the approved version, test the exact source package, and update disclosures to reflect the human review actually performed. There has been no external review or submission as part of this preparation.
