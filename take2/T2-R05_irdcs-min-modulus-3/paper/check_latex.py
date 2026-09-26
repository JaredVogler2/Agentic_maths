#!/usr/bin/env python3
"""Static syntax checks for main.tex and refs.bib (no TeX installation is available where this draft was written).

Run from this directory:  python3 check_latex.py
Checks:
  1. comments are stripped (unescaped %), verbatim environments are skipped for the checks below;
  2. braces {} balance (ignoring \\{ and \\}), never going negative, per file;
  3. \\begin{...}/\\end{...} nest properly with matching names, and every environment used is known
     (standard LaTeX/amsart/amsmath environments or ones declared with \\newtheorem);
  4. inline math $...$ uses an even number of unescaped $ per paragraph; \\[ \\] and \\( \\) balance;
  5. every \\cite key exists in refs.bib; every bib entry is cited (warning only);
  6. every \\ref/\\eqref/\\pageref target has a \\label; labels are unique;
  7. every control sequence used is either defined in main.tex or on a whitelist of standard macros
     (unknown ones are reported as errors, so typos are caught);
  8. refs.bib: entries parse, braces balance, keys unique, required fields present for each entry type;
  9. the verbatim listing in Appendix A is byte-identical to check_h4.py;
 10. the file is ASCII only.
Exit status 0 if no errors (warnings are printed but do not fail).
"""
import re
import sys

ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


tex = open("main.tex", encoding="ascii", errors="strict").read()
bib = open("refs.bib", encoding="ascii", errors="strict").read()

# ---- 9. verbatim listing equals check_h4.py (done on the raw text)
verb_blocks = re.findall(r"\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}", tex, re.S)
code = open("check_h4.py").read()
if len(verb_blocks) != 1:
    err("expected exactly one verbatim block, found %d" % len(verb_blocks))
elif verb_blocks[0] != code:
    err("the verbatim listing differs from check_h4.py")
if code.count("\n") > 30:
    err("check_h4.py has more than 30 lines")

# ---- 1. strip verbatim and comments, keep line numbers
lines = tex.split("\n")
clean = []
in_verb = False
for i, line in enumerate(lines, 1):
    if in_verb:
        if line.startswith("\\end{verbatim}"):
            in_verb = False
            clean.append((i, "\\end{verbatim}"))
        else:
            clean.append((i, ""))
        continue
    if "\\begin{verbatim}" in line:
        in_verb = True
        clean.append((i, line[: line.index("\\begin{verbatim}") + len("\\begin{verbatim}")]))
        continue
    # strip comment: first % not preceded by a backslash
    out, j = [], 0
    while j < len(line):
        c = line[j]
        if c == "\\" and j + 1 < len(line):
            out.append(line[j:j + 2])
            j += 2
            continue
        if c == "%":
            break
        out.append(c)
        j += 1
    clean.append((i, "".join(out)))
if in_verb:
    err("unterminated verbatim environment")

body = "\n".join(t for _, t in clean)

# ---- 2. braces
depth = 0
for i, t in clean:
    t2 = t.replace("\\\\", "  ").replace("\\{", "  ").replace("\\}", "  ")
    for c in t2:
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                err("line %d: unmatched }" % i)
                depth = 0
if depth != 0:
    err("unbalanced braces at end of file: depth %d" % depth)

# ---- 3. environments
known_env = {"document", "abstract", "center", "quote", "itemize", "enumerate", "proof", "verbatim",
             "minipage", "align", "align*", "equation", "equation*", "cases", "tabular", "flushleft",
             "description", "gather", "gather*", "multline", "multline*", "split", "array"}
for name in re.findall(r"\\newtheorem\*?\{([^}]+)\}", body):
    known_env.add(name)
stack = []
for i, t in clean:
    for kind, name in re.findall(r"\\(begin|end)\{([^}]+)\}", t):
        if kind == "begin":
            if name not in known_env:
                err("line %d: unknown environment %s" % (i, name))
            stack.append((name, i))
        else:
            if not stack:
                err("line %d: \\end{%s} without \\begin" % (i, name))
            elif stack[-1][0] != name:
                err("line %d: \\end{%s} closes \\begin{%s} of line %d" % (i, name, stack[-1][0], stack[-1][1]))
                stack.pop()
            else:
                stack.pop()
for name, i in stack:
    err("\\begin{%s} of line %d is never closed" % (name, i))

# ---- 4. math delimiters (per paragraph for $, globally for \[ \] and \( \))
for para_no, para in enumerate(re.split(r"\n\s*\n", body)):
    p2 = para.replace("\\$", "")
    if p2.count("$") % 2:
        first = para.strip().split("\n")[0][:70]
        err("odd number of $ in the paragraph starting: %r" % first)
if body.count("\\[") != body.count("\\]"):
    err("\\[ and \\] do not balance: %d vs %d" % (body.count("\\["), body.count("\\]")))
if body.count("\\(") != body.count("\\)"):
    err("\\( and \\) do not balance")

# ---- 8. bib parsing
entries = {}
pos = 0
for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", bib):
    etype, key = m.group(1).lower(), m.group(2)
    # find the matching closing brace of the entry
    d, j = 0, m.start() + bib[m.start():].index("{")
    start = j
    while j < len(bib):
        if bib[j] == "{":
            d += 1
        elif bib[j] == "}":
            d -= 1
            if d == 0:
                break
        j += 1
    if d != 0:
        err("bib entry %s: unbalanced braces" % key)
        continue
    content = bib[start + 1:j]
    if key in entries:
        err("duplicate bib key %s" % key)
    fields = {f.lower() for f in re.findall(r"(?m)^\s*(\w+)\s*=", content)}
    entries[key] = (etype, fields)
required = {"article": {"author", "title", "journal", "year", "volume", "pages"},
            "inproceedings": {"author", "title", "booktitle", "year", "pages"},
            "incollection": {"author", "title", "booktitle", "publisher", "year", "pages"},
            "phdthesis": {"author", "title", "school", "year"},
            "misc": {"title", "howpublished"}}
for key, (etype, fields) in entries.items():
    if etype not in required:
        err("bib entry %s: unexpected type %s" % (key, etype))
        continue
    miss = required[etype] - fields
    if miss:
        err("bib entry %s (%s): missing fields %s" % (key, etype, sorted(miss)))

# ---- 5. citations
cited = []
for m in re.finditer(r"\\cite(?:\[[^\]]*\])?\{([^}]*)\}", body):
    cited += [k.strip() for k in m.group(1).split(",") if k.strip()]
for k in sorted(set(cited)):
    if k not in entries:
        err("\\cite key %s not in refs.bib" % k)
for k in entries:
    if k not in cited:
        warn("bib entry %s is never cited" % k)

# ---- 6. labels and references
labels = re.findall(r"\\label\{([^}]+)\}", body)
for l in sorted(set(labels)):
    if labels.count(l) > 1:
        err("label %s defined %d times" % (l, labels.count(l)))
for m in re.finditer(r"\\(ref|eqref|pageref)\{([^}]+)\}", body):
    if m.group(2) not in labels:
        err("\\%s{%s} has no \\label" % (m.group(1), m.group(2)))
for l in labels:
    if not re.search(r"\\(ref|eqref|pageref)\{%s\}" % re.escape(l), body):
        warn("label %s is never referenced" % l)

# ---- 7. control sequences
defined = set(re.findall(r"\\newcommand\{\\(\w+)\}", body))
standard = set("""
documentclass usepackage newtheorem theoremstyle newcommand begin end title author address email date subjclass
keywords maketitle section subsection subsubsection label ref eqref pageref cite bibliographystyle bibliography
appendix emph textbf textup texttt textit small footnotesize scriptsize normalsize large noindent item quad qquad
fbox parbox textwidth linewidth dots ldots cdots cdot le ge ne leq geq in notin subseteq subset cup cap setminus
mid nmid equiv pmod bmod mod mapsto to times lfloor rfloor lceil rceil bigl bigr Bigl Bigr left right mathcal
mathbb mathrm operatorname varphi phi Lambda lambda ell emptyset url path H frac sum prod infty neq colon hfill
vspace hspace medskip smallskip bigskip newline linebreak allowbreak nobreak
""".split())
for m in re.finditer(r"\\([A-Za-z]+)", body):
    name = m.group(1)
    if name not in defined and name not in standard:
        err("unknown control sequence \\%s (not defined in main.tex and not whitelisted)" % name)

# ---- 10. ASCII (already enforced by strict decoding above)

print("main.tex: %d lines, %d \\cite keys used (%d distinct), %d labels, %d bib entries"
      % (len(lines), len(cited), len(set(cited)), len(labels), len(entries)))
for w in WARN:
    print("WARNING:", w)
for e in ERR:
    print("ERROR:", e)
print("RESULT:", "OK" if not ERR else "%d error(s)" % len(ERR))
sys.exit(1 if ERR else 0)
