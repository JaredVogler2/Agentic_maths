# Editable technical note

The local file main.tex contains this study's complete typeset review copy, including the synopsis, source links and research record. Where used, the supplied figures are vector PDFs. Numbering follows the research archive. This is AI-generated material for evaluation. Verify every argument, reference and permission independently. The prospective human authors should write their own submission and follow the intended journal's disclosure rules.

## Rebuild offline

First use the original packet for verification. Copy the source folder elsewhere for editing. From that copy run both commands to resolve the internal links.

    pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode main.tex
    pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode main.tex

Use a TeX Live installation with pdfLaTeX, mathpazo, amsmath, amssymb, helvet, titlesec, microtype, hyperref, fancyhdr, booktabs, enumitem and the other packages listed in the preamble. No Python or Pandoc is needed to typeset this copy. Different PDF metadata, fonts or TeX versions can affect binary identity and line breaks.

Edit the LaTeX copy for a standalone build. Keep the packet identifier and maintain a separate revision history. The original checksums apply only to the material received.
