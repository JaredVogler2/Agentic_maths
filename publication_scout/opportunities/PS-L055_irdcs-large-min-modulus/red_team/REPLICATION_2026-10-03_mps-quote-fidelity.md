# Red-team replication: the MPS manuscript quotation (PS-L055), 2026-10-03

**Claim attacked.** The MPS 2009 author manuscript (Curtin figshare file 62384035, md5
`3d9f464f8244f0c62603b9cfb547b199`), p. 10, §5, reads "(1) Do there exist IRDCS with all moduli odd? Can the smallest
modulus of an IRDCS be arbitrarily large?"

**Verdict: reproduced. Not refuted.** The quotation is verbatim, the page and section are correct, and the file
hash matches. I found no misreading of the definition. Caveats are in §4.

Code and logs: `red_team/replication_2026-10-03/`, with `irdcs_check.c`, `run_all.sh`, `run_all.log`,
`raw_pdf_text.py` and `source_extraction.log`. I did not import, run or copy any discovery-agent code.

## 1. Source retrieval (independent)
* I located the record through the figshare search API: article 31494919, "Incongruent restricted disjoint covering
  systems", Curtin. Its citation reads "Myerson, Poon, Simpson (2009) … Discrete Mathematics 309, 4428–4434,
  doi:10.1016/j.disc.2009.02.002". It has one file, id 62384035 (`135103_135103.pdf`, 142484 bytes), with supplied md5
  = computed md5 = `3d9f464f8244f0c62603b9cfb547b199`.
* I downloaded the file from `ndownloader.figshare.com/files/62384035`. Local md5 is `3d9f464f…b547b199` (match).
  Local sha256 is `57b15428…2a74`, which matches the prefix and suffix that STATEMENT_FIDELITY records.

## 2. Text check, two independent extraction routes
1. poppler `pdftotext -layout`, page 10. The running head is "10 GERRY MYERSON, JACKY POON, AND JAMIE SIMPSON",
   followed by "5. Open Problems", "We end with some open problems." and "(1) Do there exist IRDCS with all moduli odd?
   Can the smallest modulus of an IRDCS be arbitrarily large?"
2. `raw_pdf_text.py` inflates the FlateDecode content streams with zlib and reads the Tj/TJ string operands, with no
   poppler involved. It gives the same word sequence, preceded by the same running head "10 … 5. Open Problems".
* Count: the phrase "Can the smallest modulus" occurs exactly once in the PDF (page 10). "arbitrarily large" occurs
  3 times: p. 1 §1 (b), about classical incongruent covers; p. 4 §2 (IRDCS); p. 10 §5 (1).
* PDF page 10 is also printed page 10, and the PDF has 11 pages.

## 3. Definition / reading checks
* The definition (p. 1, abstract and §1) is a set of congruence classes S(m, a) such that every integer of [1, n] lies
  in exactly one class, every class contains at least 2 members of [1, n], and the moduli are distinct
  ("incongruent"). "Smallest modulus of an IRDCS" carries no constraint on n. Read in context, the question in (1) is
  existential in the bound, as p. 4 shows: "whether they exist with the least modulus arbitrarily large … best
  example … least modulus is 10". STATEMENT_FIDELITY reads it the same way. "IRDCS" means *incongruent restricted
  disjoint*, not "irredundant", as STATEMENT_FIDELITY notes.
* I wrote an independent checker in C (`irdcs_check.c`). It uses exact integer arithmetic, rebuilds each class's
  trace from (m, a mod m), counts hits per point, and tests that moduli are distinct, that m > 1 and that each class
  has at least 2 points. To confirm that my reading of the definition agrees with the authors' usage, I ran it on the
  manuscript's own printed examples. **21/21 expected outcomes, 0 unexpected** (`run_all.log`):
  * PASS: p. 10 first length-43 IRDCS (7 classes); repo certificates `certificate_K61_t5.json` (n = 305, 140
    classes, min modulus 78) and `certificate_K65_t5.json` (n = 325, 145 classes, min modulus 83), read as data in
    [first, modulus] format.
  * Negative and boundary controls, all FAIL as expected (12): repeated modulus, modulus 1, a one-point class, an
    overlap, a shifted residue, wrong n (3 cases), and for each certificate a shifted residue and n + 1.
* **New finding: typos in the source's examples.** These do not affect the quoted sentence. The manuscript's examples
  do not verify as printed:
  * p. 4 "length 47 IRDCS" (min modulus 10) lists 16 classes and leaves 15 and 46 uncovered. Adding S(31, 15) makes
    it a valid IRDCS with min modulus 10 (PASS).
  * p. 10 second length-43 example: the last class "S(2, 1)" collides with S(25, 1), etc. Replacing it with S(19, 18)
    gives a valid IRDCS (PASS; then moduli disjoint from the first example, as the text says).
  * p. 10 ×3 construction as printed, S(3m_i, 3a_i + 1), S(3n_i, 3b_i + 2), S(3, 0), is off by an interval shift on
    [1, 3n] (FAIL as printed). With residues 3a − 2, 3b − 1, 0 it PASSES on [1, 129].
  Both examples printed with S(...) arrive at these results through pdftotext. A text-extraction artefact is possible
  but unlikely, because the same strings appear in both routes. These errors suggest that the manuscript was not the
  final corrected text. That supports the fidelity file's own caution (O1) that the published DM version may differ.

## 4. Caveats / hidden assumptions
1. **Label "2009 author manuscript".** The PDF metadata says "TeX output 2007.05.22", CreationDate 2007-05-22 and
   ModDate 2010-10-04. So this is a May 2007 preprint deposited under the 2009 DM record. It may not be the accepted
   manuscript. Emanuel 2011 cites a "Conjecture 5.1 [23]" that is absent here, and the example typos in §3 point the
   same way: the published text differs. The claim names the file precisely by id and md5, so it is correct as
   worded. A write-up should say "2007 preprint, Curtin repository copy of the DM 2009 paper", and the published §5
   wording and numbering still need checking against the published version (owner action O1). I could not read the
   published version either.
2. Problem (1) is compound (odd moduli / large smallest modulus). The claim quotes both sentences correctly.
3. This replication checks the quotation and the definition only. It does not re-verify Theorem M for general t,
   beyond the two t = 5 certificates, which pass.

## 5. Correlation statement
I am the same model family as the discovery agent and the earlier reconstruction. Our agreement is correlated
evidence. The text match itself is mechanical (hash plus two extraction routes), so it is low-risk. A human should
still read page 10 and the published DM §5.

Compute: under 1 CPU-minute, 1 core.
