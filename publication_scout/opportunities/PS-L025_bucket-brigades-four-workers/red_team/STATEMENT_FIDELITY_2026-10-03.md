# PS-L025 statement-fidelity check (brief §9.6 / §11 / §12)

Date: 2026-10-03 (UTC). Run: `claude/jolly-faraday-ajtslt`. Reviewer: a separate agent that has **not** read the proofs
of Theorem A / A′ (only the statements, the model section, Sec. 2 Prop. 2.1 statement, the orbit closed forms, Sec. 8A
statement, Sec. 10 and Sec. 11 of the write-up, and findings F03, F06, F07).

**Correlated evidence.** The write-up, its referee, its blind reconstruction and this reviewer are all AI agents of one
model family. Agreement here is not independent confirmation. No human has checked this report.

## 0. Source as re-read today

- arXiv:2604.17127v1, "Bucket Brigades: Uniqueness of the Fixed Point and Three-Worker Asymptotics", Y. Alghouass,
  A. Driouch, M. Lagmah, F. Meunier. Abs page: "[Submitted on 18 Apr 2026]", math.DS. Fetched today from arxiv.org
  (abs, html and pdf; 10 pages). pdf sha256 = `cff74e21776344bfa4d7d3cb2b5aedf1246af8a6203d127b848ca8639c147924`,
  which matches `literature/SOURCES.md` (`cff74e21...c147924`). The formulas for θ, φ were cross-checked against the
  html (LaTeX alttext), because pdftotext garbles them.

Exact wording (from the pdf text; line breaks removed):

**Sec. 1.2.1 (no-station setting).** "The state of the system can be represented as a vector x = (x1, x2, ..., xn),
with 0 ⩽ x1 ⩽ x2 ⩽ ··· ⩽ xn ⩽ 1. The quantity xi represents the position of workers i along the production line
identified with the interval [0, 1]. Each worker i comes with a function vi : [0, 1] → R>0 : when worker i has not
caught up worker i + 1, his velocity at position x is vi(x). Otherwise, his velocity is equal to the velocity of worker
i + 1. [...] Finally, the workers are assumed to move backward at an infinite velocity. This means that when worker n
reaches the end of the production line, then at the same instant, worker n takes over from worker n − 1, who takes over
from worker n − 2, and so on, and worker 1 are sent back to the start of the production line to begin a new item. This
corresponds to a reset."

**Sec. 1.2.2 (equations; "for completeness only, and not used elsewhere in the paper").** "Denote by x(0) the initial
position of the workers (after the 0th reset), and by x(k) their position just after the kth reset. [...] while
xn(t) < 1, the following relations hold: ẋn = vn(xn) and ẋi = vi(xi) if xi < xi+1, min(vi(xi), ẋi+1) if xi = xi+1, for
i ∈ [n − 1]. (Note that when xi = xi+1, if the minimum is attained only by the first term, this equality can hold only
instantaneously, since it immediately ceases to be valid.) [...] the time t(k) elapsed between the kth and (k + 1)th
resets: it is the smallest t such that xn(t) = 1. From this, the reset can be expressed as x(k+1)_{i+1} = xi(t(k)) for
i ∈ [n − 1] and x(k+1)_1 = 0."

**Sec. 1.2.3 (reset function).** "Let △ := {(x2, x3, ..., xn) : 0 ⩽ x2 ⩽ x3 ⩽ ··· ⩽ xn ⩽ 1}. [...] The reset function
is the self-map of △ mapping (x2, x3, ..., xn) to (x′2, x′3, ..., x′n). It is continuous [3, Appendix A.1]."

**Constant speeds, fixed point (p. 3).** "[...] the unique fixed point of the reset function is
(1/Σ_{i=1}^n vi)(v1, v1 + v2, ..., v1 + v2 + ··· + vn−1)".

**Theorem 1.3 (p. 4)**, with θ := v1(v2 − v3)/(v1v2 − v3²) and φ := v2(v1 − v3)/(v1v2 − v3²), preceded by "Note that it
considers the case when the workers are ordered from the fastest to the slowest.":
"Theorem 1.3. For every choice of constant velocities such that v3 ⩽ v2 < v1, there are initial positions for each of
the following asymptotic behaviors of the system: (i) it remains at the fixed point. (ii) it reaches after finitely many
resets the 3-cycle (0, 1, 1), (0, 0, 1), (0, 0, 0). (iii) it reaches after finitely many resets the 3-cycle (0, φ, φ),
(0, θ, 1), (0, 0, θ). There is no other asymptotic behavior."

**Sec. 3.3 (p. 9), verbatim.** "3.3. Four workers and beyond. Even though we are able to describe quite precisely the
asymptotic behavior of bucket brigades with three workers in many situations, we are far from providing a complete
answer. Describing the asymptotic behavior of bucket brigades for four workers and more (still assuming constant
velocities and instantaneous walk-balks) seem to be a challenging open problem." (sic: "walk-balks", "seem".) The
quotation in the write-up (Sec. 1, "Fidelity") and in `literature/SOURCES.md` matches word for word.

## Reviewer's own sanity checks (independent code, exact rationals)

`scratchpad/sim.py` (session scratchpad; not a project file): an event-driven simulator written from the
Sec. 1.2.1/1.2.2 wording alone (blocked worker speed = min(own, successor's current), worker n at v_n, reset when
x_n = 1 including at t = 0), sharing no code with the project.
- n = 3: 2000/2000 random rational (speeds, state) pairs agree with ADLM's explicit map (Lemma 2.1, cases (1)–(4)).
- n = 3, v = (3, 2, 1): the θ-cycle of Thm 1.3(iii) is reproduced, in the order stated in the theorem,
  (0, 4/5, 4/5) → (0, 3/5, 1) → (0, 0, 3/5) → (0, 4/5, 4/5) (θ = 3/5, φ = 4/5).
- n = 4, v = (4, 3, 2, 1): the five orbits listed in write-up Sec. 9 (fixed point, O_opp, O_adj, O_1, standard cycle)
  close with minimal periods 1, 2, 4, 4, 4 under the reviewer's simulator (5 orbits checked).
- n = 4, v = (2, 1, 1, 1): (0, 0, a, a) is periodic (period dividing 4) for a = j/40, j = 1..39 (39 points checked),
  consistent with the neutral family claimed in Sec. 8A/10.
- 300/300 random strictly decreasing n = 4 rational starts reached the standard cycle within 400 resets [OBSERVED].

These checks confirm the *model* and the *statements* at sample points only. They do not check the proofs.

Side observation (source erratum, not a write-up issue): in the proof of Thm 1.3, ADLM write
"f(0, θ) = (θ, 1), f(θ, 1) = (φ, φ), f(φ, φ) = (0, θ)". The simulator (and ADLM's own Lemma 2.1 map) give the reverse
direction, (φ, φ) → (θ, 1) → (0, θ) → (φ, φ), which is the order in the theorem statement. It is the same 3-cycle, so
Thm 1.3 is unaffected. The write-up does not quote that line.

## (a) Is the model exactly ADLM's?

| item | ADLM [S1] | write-up | match? |
|---|---|---|---|
| line, normalisation | interval [0, 1] | [0, 1] | yes |
| ordering of workers | numbered 1..n by sequence on line; worker 1 starts items at 0, worker n finishes at 1; no overtaking | same | yes |
| speeds | general v_i(x) in 1.2; constant v_i for Thm 1.3 and for the Sec. 3.3 question ("still assuming constant velocities") | constant v_i > 0 | yes (Sec. 3.3 scope) |
| "fastest to slowest" | Thm 1.3: v3 ⩽ v2 < v1, i.e. worker 1 fastest | Theorem A: v1 > v2 > v3 > v4; A′: v1 > v2 ≥ v3 ≥ v4, v2 > v4 | yes, same direction |
| blocking | 1.2.1: caught-up worker has "the velocity of worker i + 1"; 1.2.2: min(v_i, ẋ_{i+1}) | 1.2.2 min rule; proves the two wordings give the same motion when v1 ≥ ... ≥ vn | yes for every speed vector covered by A and A′ (all weakly decreasing). I agree with the equivalence argument as stated: a glued worker i has ẋ_{i+1} ≤ v_{i+1} ≤ v_i. |
| walk-back / hand-off | infinite backward speed; n takes over n−1's item, ..., worker 1 back to 0 | same | yes |
| reset / iteration | reset function = self-map of △ = {(x2..xn)}; inter-reset time = smallest t with x_n(t) = 1 | F on Δ = gap simplex (d1..d4), F(x) = (0, z1..z_{n−1}); same t; s = 0 gives an immediate reset | yes. Δ is △ in gap coordinates (linear bijection). The t = 0 convention is ADLM's: "smallest t" includes t = 0, and Thm 1.3(ii)'s cycle needs it (checked) |
| initial state | 1.2.2: x(0) is the position "after the 0th reset" (x1 = 0); the reset function lives on △ | "For every initial state x ∈ Δ" (x1 = 0) | yes. A 1.2.1 state with x1 > 0 enters Δ after one reset. So only item 2 of Theorem A ("t0 = 0, x = x*") is phrased for post-reset states, as ADLM's Thm 1.3(i) is. |
| fixed point | (v1, v1+v2, ...)/Σv | (0, r1, r1+r2, r1+r2+r3)/(r1+r2+r3+1) | identical after dividing by v4 |
| velocity bounds b < v_i < B, a.e. continuity | assumed | automatic for constants | n/a |

**Differences found: none of substance.** Cosmetic: (1) different coordinates (gaps vs positions); (2) the write-up
fixes the 1.2.2 min rule as primary and shows it agrees with 1.2.1 on its hypothesis class; (3) the write-up's F
includes the coordinate x1 = 0, while ADLM's reset function drops it.

## (b) Quantifiers

ADLM Thm 1.3 has the form: for all v in the class, (classification) every initial position has one of behaviours
(i)–(iii) ("There is no other asymptotic behavior"), and (realisation) each behaviour is attained by some initial
position. There is no genericity, no measure statement and no exceptional set.

Theorem A has the same form. For all v1 > v2 > v3 > v4 > 0 and **every** x ∈ Δ, F^{t0}(x) lies on exactly one of five
periodic orbits. All five exist for every such v ("All five orbits exist for every strictly decreasing speed vector").
It is stated for all initial states with no measure-zero exceptions, and it makes no measure claim ("does not prove that
the exceptional set has Lebesgue measure zero"). ADLM make no measure claim either. Theorem A′ has the same form, with
the realised list depending on whether v3 > v4 (four exceptional orbits) or v3 = v4 (three). The quantifiers match.
Theorem A is stronger than the template in two places: "lands exactly", and the fixed point's basin is {x*}. Both are
consistent with Thm 1.3, where (i) reads "remains at the fixed point".

Count convention: "four exceptional orbits" counts the balanced fixed point as exceptional. In ADLM's n = 3 terms that
would be two exceptional orbits (the fixed point and the θ-cycle). The title and Theorem A′ use this convention
consistently.

## (c) What part of the open problem is answered?

- **n:** n = 4 only. Theorem B (n ≥ 5) is explicitly conditional and is not part of the claim.
- **Orderings:** worker 1 fastest, speeds non-increasing along the line. Theorem A covers the one strict ordering
  v1 > v2 > v3 > v4 out of 24. Theorem A′ adds the ties v1 > v2 ≥ v3 ≥ v4 with v2 > v4, i.e. v2 = v3 > v4 and
  v2 > v3 = v4.
- **Excluded within the fastest-to-slowest class:**
  - v2 = v3 = v4 < v1. Here the analogue of Thm 1.3 is false: there is a continuum of neutral periodic orbits. The
    reviewer independently confirmed 39 sample points at v = (2, 1, 1, 1).
  - v1 = v2. ADLM's Thm 1.3 also excludes this (v2 < v1 strict), so the exclusion is not a gap relative to the template.
- **Strict vs weak:** the template's hypothesis v3 ⩽ v2 < v1 has its natural n = 4 analogue v4 ⩽ v3 ⩽ v2 < v1. A′ covers
  all of it except v2 = v3 = v4. Note the structural difference: at n = 3 the follower tie v2 = v3 *is* covered by
  Thm 1.3 (θ = 0, φ = 1, and the θ-cycle collapses onto the standard cycle). At n = 4 the corresponding all-followers tie
  breaks the conclusion. The write-up reports this honestly (Sec. 8A, Sec. 10).
- **"Asymptotic behaviour":** in ADLM, Thm 1.3 is the model: a list of the eventual periodic orbits of the reset map,
  each realised, cycles reached after finitely many resets, nothing else. Theorem A answers in exactly that sense. It
  gives no basin sizes and no rates. ADLM give neither at n = 3.
- **Form of Thm 1.3:** reproduced. Fixed point ↔ (i), standard n-cycle ↔ (ii), the exceptional cycles ↔ (iii). There
  is one structural novelty: the exceptional set at n = 4 contains a 2-cycle (O_opp), so "periods 1 and n only" does
  not extrapolate. The write-up does **not** re-derive n = 3 (that claim was deleted after the referee report), and
  nothing in the statement depends on it.

## (d) Is "a partial answer to the open problem in ADLM Sec. 3.3" honest?

**Yes**, with these qualifiers stated together:
"a partial answer to the open problem in [ADLM, Sec. 3.3]: for **four** workers in the no-station model with
**constant** speeds and instantaneous walk-back, ordered **from fastest to slowest** (v1 > v2 ≥ v3 ≥ v4, excluding
v2 = v3 = v4, where the analogous statement fails), we give a Theorem-1.3-type classification. It lists all asymptotic
behaviours of the reset map, shows each is realised, and every orbit lands on one of them after finitely many resets.
No measure or rate statements. The other 23 strict speed orderings, the ties v1 = v2 and v2 = v3 = v4, and n ≥ 5 remain open.
The proof has so far been checked only by AI agents of one model family."

Phrases that would **not** be honest: "solves/resolves the four-worker case", "resolves the open problem", "the
fastest-to-slowest case" without the v2 = v3 = v4 exclusion, "generic"/"almost every" (nothing is claimed about
measure), or any claim about n = 3 re-derivation or n ≥ 5. Coverage: **1 of the 24** strict orderings (v1 > v2 > v3 > v4) plus the two tie
families of A′; write-up Sec. 10 item 2 correctly lists the other 23 as open.

## (e) Concrete edits required in the write-up (not applied by this reviewer)

1. **Line 7 and line 111, "resolves".** Replace "Theorem A resolves the *strictly fastest-to-slowest four-worker case*"
   and "**resolves the strictly fastest-to-slowest four-worker case of the question in [S1, Sec. 3.3]**" with "gives a
   complete [S1, Thm 1.3]-type answer for the strictly fastest-to-slowest four-worker case, a partial answer to the
   question in [S1, Sec. 3.3]". "Resolves" is defensible for the stated subcase, but "partial answer" is the safer
   external wording.
2. **Line 639–640 (What remains open).** "Theorems A and A′ resolve only the fastest-to-slowest four-worker case
   (v_1 > v_2 ≥ v_3 ≥ v_4, v_2 > v_4)": the bare phrase "the fastest-to-slowest four-worker case" in ADLM's sense
   (Thm 1.3 allows follower ties) includes v2 = v3 = v4, which is excluded. Reword to "answer the fastest-to-slowest
   four-worker case except the ties v_1 = v_2 and v_2 = v_3 = v_4 (precisely: v_1 > v_2 ≥ v_3 ≥ v_4, v_2 > v_4)".
3. **Line 72, "Throughout, n = 4 and the speeds are strictly decreasing".** This contradicts Sec. 8A (weak inequalities)
   and Prop. 2.1 (arbitrary n and speeds). Change to "In Sections 3–8, n = 4 and ... strictly decreasing (Sec. 8A
   relaxes this)".
4. **Lines 643–644, "[S1, Sec. 3.1] already shows invariant open sets and cycles of length 63,667".** ADLM state the
   63,667 cycle as an experimental observation ("experiments show ... there are initial positions for which the cycle
   is of length 63,667 when the speeds are given by v1 = 1.2, v2 = 3, v3 = 1"). Only the invariant set Σ (open in the
   induced topology on △) is claimed as checkable from the map. Reword to "[S1, Sec. 3.1] exhibits an invariant set Σ,
   open in △, and reports from experiments a cycle of length 63,667 at v = (1.2, 3, 1)".
5. **Line 582, "The exact n = 4 analogue of [S1, Thm 1.3]'s hypothesis".** The analogue is an interpretation. Write
   "The natural n = 4 analogue".
6. **Sec. 1, after "the state space is the standard 3-simplex Δ".** Add one sentence identifying Δ with ADLM's △ via
   d ↦ (x2, x3, x4) = (d1, d1+d2, d1+d2+d3), and saying that, as in [S1, Sec. 1.2.2], initial states are post-reset
   states (x1 = 0); a state with x1 > 0 enters Δ after one reset. This makes item 2 of Theorem A ("x = x*") precise
   for general initial states.
7. **(Optional) Sec. 1 Fidelity paragraph.** Add that at n = 3 Thm 1.3 covers the follower tie v2 = v3 (θ-cycle
   collapses), while at n = 4 the corresponding all-followers tie v2 = v3 = v4 fails. This is already said in Sec. 8A,
   but it belongs next to the fidelity claim.

Finding-file consistency (outside the write-up; for the orchestrator):
8. **F03 FINDING.md is stale relative to the write-up.**
   - It still says "at most four exceptional periodic orbits ... (each exists only if its unique candidate point is
     admissible)"; this is superseded by F06 ("exactly four").
   - It still says "Lemma E_n is proved for n = 3, 4" and "n = 3 (re-derivation of ADLM)". The write-up deleted the
     n = 3 re-derivation claim as unsupported (referee issue 6).
   - Add a "Superseded by F06/F07 and manuscript/THEOREM_A_WRITEUP.md" note, and qualify or delete the n = 3 claim.
     The Eneström–Kakeya step at n = 3 as written needs 1 < r2 < r1 strictly, so it would not cover ADLM's tie v2 = v3
     in any case.
9. F06 and F07 statements match Theorem A / A′ as written (strict vs weak hypotheses, orbit counts, the v2 = v3 = v4
   failure). No edit is needed beyond F07's own note that it is "Not yet refereed separately".

## Verdict

**FAITHFUL_WITH_QUALIFIERS.** The model is ADLM's no-station constant-speed model, with no substantive difference. The
quantifiers match Thm 1.3's form (every initial state, each behaviour realised, no measure claims). The result is an
honest partial answer to ADLM Sec. 3.3 when it is described as n = 4 with fastest-to-slowest speeds excluding
v2 = v3 = v4 (and v1 = v2). Edits 2–4 are required wording fixes (scope overstatement in Sec. 10; "Throughout"
conflict; the experimental 63,667 cycle presented as shown). Edits 1 and 5–7 are recommended. All evidence comes from
one model family.
