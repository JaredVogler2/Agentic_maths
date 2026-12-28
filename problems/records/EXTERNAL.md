# External review materials · 28 December 2026

[09 review questions](../09-five-stage-designs/external/START.md) · [10 review questions](../10-neural-operator-transfer/external/START.md) · [11 review questions](../11-crystal-grid/external/START.md) · [Verification archive](README.md)

Each packet is a standalone copy for a reader. It includes the manuscript, TeX, a fillable response sheet, the study’s verification guide, the new proof supplement, selected earlier notes, scripts, data and expected logs. Reviewers can send comments in any format. These are public, AI-assisted drafts without a human byline. An internal checker named `referee.py` is software. No external referee has endorsed the work and no invitation or submission was sent.

## Rebuild from the repository or complete archive

Use a new output directory. Building the three ZIPs uses only the Python standard library. The manifest of each packet covers all other entries of that packet.

```bash
set -euo pipefail
out=$(mktemp -d)
python3 problems/records/verify.py
python3 problems/records/review_packets.py "$out"
for file in "$out"/*.zip; do unzip -q "$file" -d "$out"; done
for study in "$out"/*-review; do
  (cd "$study" && bash external/replay.sh)
done
```

The [packet builder](review_packets.py) uses a fixed list of files and a fixed ZIP timestamp. For the archived drafts the expected SHA-256 values are

| File | SHA-256 |
|---|---|
| 09-calendars-review.zip | `1583cfdd96e64e1055db1327612a89fdde79fa85925559c57b1a3fe0ee78a296` |
| 10-selection-review.zip | `64bee2bfd5ccb12e936ca028516a49e802dcbabd19038134e426549507188d98` |
| 11-crystal-review.zip | `b945f4ea275ba6a335e539ddda76bf1c2a8656e093d7a1f7a476be1fa6c56461` |

The blank review sheets are already included. For optional regeneration in a working copy use `python3 problems/records/reviewer_forms.py` with ReportLab 4.4.9 and the Liberation fonts at the path specified in [the script](reviewer_forms.py). Generated PDFs may differ across environments. Keep completed forms private and separate from the public evidence archive.

## Suggested invitations

The following drafts are for the project contact to personalize. Use only the matching packet. A reviewer should be free to decline, especially if the topic overlaps current work. Check interests and the intended use of any feedback before quoting it publicly.

### 09 · Sequential analysis and statistical computation

**Subject**  Review request for a five-look Bernoulli test result

Would you be willing to review a mathematical result on optimal futility designs? In four specified cases, a procedure drawing its observation calendar before sampling needs exactly three calendars to minimize expected size under the null. Error control is unconditional over the draw. The paper also measures how little the objective can change if one required calendar is omitted.

I would particularly value a challenge to the proof for ordered response histories, the equality checks, and the distinction from earlier geometric enumerations of grouped tests. The attached public draft was developed with AI assistance. It includes the code, a separate proof supplement and an optional feedback form. A short note on any flaw or closely related theorem would be helpful.

### 10 · Robust optimization and algorithm selection

**Subject**  Review request for a result on performance ratios under score uncertainty

Would you be willing to check a finite reduction for randomized model choice? We compare one lottery against a fixed model selected after the score table is known. Both face the same realized table. For two models two extreme tables suffice, while a single uncertain entry can defeat endpoint testing with three models.

I would particularly value a check of the candidate count, the extension to joint score constraints and the relationship to earlier relative-regret results. The attached public draft was developed with AI assistance. It includes exact certificates and a separate geometric calculation for small cases. Comments on the mathematics, interpretation or prior work would be welcome.

### 11 · Mathematical crystallography and computer-assisted proof

**Subject**  Review request for a periodic crystal energy bound

Would you be willing to examine a proposed proof of a period-independent energy gap for a discrete rigid-ion model of strontium titanate? The result allows simultaneous movement of all species on the stated grid, including oblique periods. It concerns a mathematical model. Predictions of experimental phase stability are outside its scope.

I would particularly value checks of the Ewald convention, the local inequalities, and the interpolation argument near singular or zero modes. Section 8 gives a stability estimate for local changes to the energy. The AI-assisted paper comes with source, tables, executable checks and an optional feedback form. A counterexample, a gap in the bounds or a pointer to closely related work would be especially useful.
