# Sources of `results/P02/public/` (third-party data)

Everything in `results/P02/public/` restates objects **published by others**. What this repository adds is the
parsing, the canonical keys, the exact verification (both repository verifiers), the derived statistics and the hub
list. None of these objects is a result of this repository, and none may be presented as one. Cite the sources
below when using them.

The lists are built by `python3 -m src.p02.public_known build` (`src/p02/public_known.py`) from the two files of
§1 and §2, whose SHA-256 the build checks.

## 1. Dujella, "Rational Diophantine m-tuples" (`ratio.html`)

| | |
|---|---|
| citation | A. Dujella, *Rational Diophantine m-tuples*, web page (page heading "5. Rational Diophantine m-tuples"; section 5.2 "Rational Diophantine sextuples"), part of his pages on Diophantine m-tuples, Department of Mathematics, University of Zagreb. HTML title "Rational Diophantine m-tuples", meta author "Andrej Dujella" |
| URL | https://web.math.pmf.unizg.hr/~duje/ratio.html |
| server headers | `Last-Modified: Tue, 20 Aug 2024 08:49:52 GMT`, `ETag: "adad4ded-62ae-6201982438c00"`, `Content-Length: 25262` |
| fetched | 2026-09-26 00:32:45 UTC by the prior-art verifier (HTTP `Date` header; `research/P02_ORDER4_PRIOR_ART_2026-09-25.md`); re-fetched 2026-09-26 01:01:49 UTC for this build: byte-identical |
| SHA-256 | `d642042e3a1cc5ee06745e36521434065cc15636929e8aa1f913b0c1d2e86d9b` |
| licence | the page states **no licence and no copyright notice** |
| used | section 5.2 only (between the anchors `5.2` and `5.3`): the 18 statements "{Q} can be extended with x or y" (the page credits 3 to Gibbs 2016 and 15 to Dujella, Kazalicki & Petričević 2018: 12 "with mixed signs", 3 "with positive elements"); the DKP quadruple {11825/2016, 51200/693, 9163/92160, 497/990} with three sextuple extensions; Gibbs's two quadruples with six quintuple extensions; 13 listed sextuples (squared denominators written `q<sup>2</sup>` are read as q²); 4 listed triples (not used) |

## 2. Rathbun, "2001 Diophantine Sextuples of Low Height" (Zenodo)

| | |
|---|---|
| citation | R. Rathbun, *2001 Diophantine Sextuples of Low Height*, dataset, Zenodo, published 2024-08-22, version v0, doi:[10.5281/zenodo.13362704](https://doi.org/10.5281/zenodo.13362704). File `2001.sextuples.txt`; its own header line reads "2001 Diophantine Sextuples of small height", "Creation date of table: 17:24:00 UTC Tuesday 20-Aug-2024". (The workflow brief wrote "… of Small Height"; the record title says "Low Height".) |
| URLs | record https://zenodo.org/records/13362704 · API https://zenodo.org/api/records/13362704 · file https://zenodo.org/api/records/13362704/files/2001.sextuples.txt/content |
| checksums | Zenodo `md5:b9ca181619ea9dc6517f10e20a44a14e` (matches), 255,092 bytes |
| fetched | 2026-09-26 00:34:53 UTC by the prior-art verifier (file time; saved as `zen_sext.txt`); re-fetched 2026-09-26 01:01:50 UTC for this build: byte-identical |
| SHA-256 | `426551f283946c238e0b2ff54b8d2c1454b1717f701dca7862fd8c98892af933` |
| licence as stated on the Zenodo record | **none.** The record has no licence: the legacy API JSON (`zen.json`) has no `license` field, the InvenioRDM JSON (`zen_rdm.json`) has no `metadata.rights`, and the record page (fetched 2026-09-26 01:00 UTC) shows no licence section. Access is "open" (`access_right: open`). Zenodo's policies (https://about.zenodo.org/policies/, read 2026-09-26) say "Users must specify a license for all publicly available files", "Use and re-use is subject to the license under which the data objects were deposited", and "Metadata is licensed under CC0, except for email addresses" |
| attribution in the file | author codes per row: {1} Andrej Dujella, Matija Kazalicki, & Vinko Petričević (arXiv:1903.02805); {2} Andrej Dujella (ratio.html); {3} Phil E Gibbs (ResearchGate survey); {4} Phil E Gibbs (viXra:1610.0016v1); {5} Matija Kazalicki (private communication to Andrej Dujella); {6} Matija Kazalicki & Vinko Petričević (private communication to Andrej Dujella); {7} Tito Piezas (MathOverflow 233538); {8} Vinko Petričević (private communication to Andrej Dujella); {9} Randall L Rathbun. The derived records keep each row's codes |

## 3. Redistribution decision

Neither source states a licence that grants redistribution. Without one, the default is that the authors keep all
rights, so **the two source files are not committed**. They are kept as local copies in this directory for the build
and the tests, and `.gitignore` excludes them. What is committed:

* the **derived, verified lists** (`../almost_septuples_public.jsonl`, `../sextuples_rathbun.jsonl`,
  `../sextuples_ratio.jsonl`, `../quadruples_multi_public.jsonl`). They hold the numbers, as mathematical facts, with
  source attribution (row numbers and author codes, page statement and context), not the text or the annotations of
  the sources;
* the hashes above, which let anyone check a re-download;
* the Zenodo record metadata `zen.json` and `zen_rdm.json`, which are CC0 under Zenodo's policy.

The tests that re-parse the sources skip when the local copies are absent. The tests on the derived lists always run.

## 4. Files in this directory

| file | content | SHA-256 | committed |
|---|---|---|---|
| `ratio.html` | §1, as fetched | `d642042e3a1cc5ee06745e36521434065cc15636929e8aa1f913b0c1d2e86d9b` | no (`.gitignore`) |
| `zen_sext.txt` | §2 `2001.sextuples.txt`, as fetched | `426551f283946c238e0b2ff54b8d2c1454b1717f701dca7862fd8c98892af933` | no (`.gitignore`) |
| `zen.json` | the Zenodo record, legacy JSON (`GET /api/records/13362704`); fetched 00:34:34 UTC by the prior-art verifier, re-fetched 01:01:51 UTC byte-identical | `801401175a56c1fe69c9afe722428fa479f9c6e6c105c1e191577f29e3e38e7f` | yes |
| `zen_rdm.json` | the same record, InvenioRDM JSON (`Accept: application/vnd.inveniordm.v1+json`), fetched 2026-09-26 01:00:39 UTC; `metadata` has no `rights` | `5f32fa9fa449fbfc6916ddabd15ed5c17f584effc78bc53f270736bb14caa768` | yes |

## 5. Re-fetching the sources

```
cd results/P02/public/sources
curl -sS -o ratio.html   https://web.math.pmf.unizg.hr/~duje/ratio.html
curl -sS -L -o zen_sext.txt https://zenodo.org/api/records/13362704/files/2001.sextuples.txt/content
sha256sum ratio.html zen_sext.txt      # must equal the values of section 4
cd ../../../..; python3 -m src.p02.public_known build
```

The build refuses sources whose SHA-256 differs: a changed page must be reviewed before its data are used.

## 6. Conventions of the derived lists

* **Up to global sign.** {a_i} is a Diophantine tuple iff {−a_i} is one, so a set and its negation are one object.
  The key is `corpus.key_of(S)` = min(sorted(S), sorted(−S)) written `p/q,…`, the convention of the corpus stores.
  Each record keeps the published orientation of every source statement (`as_published`, `sign_flipped`).
* **Almost-septuple** (Q; x, y): a quintuple Q with two sextuple extensions x, y, where x·y + 1 is not a square
  (20 of the 21 conditions hold). It is keyed by its 7-set, and Q, x, y are stored in the orientation of the canonical
  7-set with x < y (`corpus.canonical_almost`); the 7-set determines {x, y} as its only non-square pair.
* **Implied** almost-septuples come from grouping the 5-subsets of a sextuple list by `key_of`, each sixth element taken
  in the orientation of the canonical quintuple. Two sextuples that share a quintuple **only up to sign** (one contains
  Q, the other −Q) are therefore grouped. Rathbun's table has four such pairs (§7).
* **Sextuple**: keyed by its 6-set. **Quadruple with extensions**: `corpus.canonical_with_extensions`.

## 7. Counts (details: `../summary.json`; comparison with the prior-art verifier: `../prior_art_scripts/comparison.json`)

* ratio.html: 18 stated almost-septuples, plus 2 implied by the DKP quadruple's three sextuples: **20**.
* Rathbun: 2001 rows, 2001 sextuples up to sign; **37** quintuples with two sextuple extensions, giving 37
  almost-septuples up to sign. The prior-art verifier, and Rathbun's own PDF ("33 pairs of Diophantine sextuples are
  known which share a common quintuple"), count **33**. They match quintuples only as exactly equal sorted sets. The 4
  other pairs share the quintuple up to global sign: rows 462/1746, 1955/174, 1649/1073 and 152/1675. One of them
  (rows 1955/174) is ratio.html's DKP almost-septuple 10.
* Union: **37** almost-septuples up to sign (the prior-art report says 34). All 20 of ratio.html are among Rathbun's
  37. The 3 not in the earlier 34 are implied by rows 462/1746 and 1649/1073 (both credited {8} Petričević) and
  152/1675 ({9} Rathbun). They are consequences of the published table, not new objects of this repository.
