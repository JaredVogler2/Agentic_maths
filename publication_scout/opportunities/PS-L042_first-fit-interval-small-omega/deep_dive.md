# PS-L042 deep dive: First-Fit on interval graphs, small clique number

Written 2026-10-03 (second session on this lead; the first session was cut off before writing any status files).

## 1. Frozen statement

For an interval graph G and an ordering (presentation order) of its vertices, First-Fit (FF) gives each interval, in
order, the least positive integer not used by an earlier neighbour. Following Li-Wu (S2, slide 4 wording "FF(k)"):

> FF(w) := the maximum, over all interval graphs G with clique number omega(G) <= w and all presentation orders, of the
> number of colours First-Fit uses.

Known (literature, `literature/SOURCES.md`): FF(1) = 1; FF(2) = 4; KST 2016 Figs. 3 and 5 give FF(2) >= 4 and
FF(3) >= 7; Li-Wu 2012 slides state "FF(3) = 12 - 5 = 7" and "FF(4) >= 16 - 5 = 11" (slides 15-16) and the general
bounds 4k - 5 <= FF(k) <= 8k - 9; Narayanaswamy-Babu 2008 FF(k) <= 8k - 3; 5 <= lim FF(k)/k <= 8 (KST 2016, S1).

Question attacked: exact small values. Specifically (a) a certified proof of FF(3) <= 7 (the slides state equality
without a proof we could find), (b) FF(4) in {11, ..., 23}: is FF(4) >= 12?

A solution = a proof (here: a lemma + finite certified computation) of an exact value.

## 2. Prior-art audit (§12), dated 2026-10-03

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Gyarfas-Lehel 1988 (S8, metadata), Chrobak-Slusarek 1988 (S6, UNVERIFIED_FROM_MEMORY via S1) | walls; R >= 4 |
| strongest current work | yes | KST 2016 / arXiv:1506.00192 (S1, full text of sections 1-2 read by the first session) | ratio >= 5; small cases only as figures |
| papers citing the strongest work | partial | OpenAlex/Semantic Scholar rate-limited in session 1; WebSearch 2026-10-03 (session 2) | nothing on exact small values found |
| exact equations / distinctive numbers | yes | "FF(3)", "FF(4)", "seven colors", "clique size 4" + first-fit interval (WebSearch, 2026-10-03, two sessions) | only Li-Wu slides |
| equivalent formulations | yes | "Grundy number" interval graphs clique (WebSearch 2026-10-03) | general Grundy-colouring papers, no small exact values for interval graphs |
| recent preprints (24 months) | yes | arXiv API abs:"first-fit" AND abs:"interval graphs" (session 1); arXiv:2412.17193 (Curbelo 2024, 2-count interval graphs, snippet); arXiv:2608.29603 (Ye et al., Aug 2026, random order FirstFit; abstract read 2026-10-03) | neither gives FF(3), FF(4) |
| theses | partial | Smith 2010 ASU thesis (S9): PDF URL returns 404 (tried again 2026-10-03) | NOT INSPECTED; residual risk |
| code / data | no | - | - |
| author pages | yes | Trotter research problems page (S5); Li-Wu talk slides (S2) | Trotter's page lists no small exact values |
| negative results | - | - | - |
| source posing the question | yes | Li-Wu slides state FF(3)=7, FF(4)>=11 (S2) | the slide title "FF(4) >= 11" indicates the authors did not know FF(4) in June 2012 |
| competition | yes | arXiv listing searches above | none seen |
| assume already solved | partial | most likely place: a Li-Wu journal paper (not located via Crossref/WebSearch) or Smith's thesis (not readable) | residual risk recorded |

Openness label for "FF(4) exact": `OPEN_CONFIRMED_AS_OF_20261003` in the weak sense "no source found"; Smith 2010 and a
possible later Li-Wu paper are unread and must be checked by a human with library access before any novelty claim.

## 3. Method and completeness lemma (the reduction that makes the finite search a proof)

### 3.1 Words (walls)
Fix w, k >= 1. A *word* is a finite sequence T_1, ..., T_P (P >= 1) of nonempty subsets of {1..k} with |T_p| <= w.
For a colour c, a *run* of c is a maximal block of consecutive indices p..q with c in T_p, ..., T_q. The word is
*supported* if for every colour c, every run of c and every j < c, some column of that run contains j.
Let A(w, k) := "there is a supported word in which colour k occurs".

**Lemma C (completeness and soundness).** FF(w) >= k  iff  A(w, k).

*Proof of "=>" (completeness; this is the direction used for upper bounds).* Suppose First-Fit, on interval graph G
with omega(G) <= w in some order, uses colour k. Let f be the FF colouring. (i) f is a *Grundy colouring*: f is proper,
and a vertex v of colour c has, for each j < c, a neighbour of colour j (otherwise FF would have given v a colour
< c, since j was free at v's arrival; the neighbour of colour j is even earlier than v). (ii) Restrict to the vertices of
colour <= k: still a Grundy colouring (the condition for colour c only mentions colours < c), clique number still <= w,
colour k still used. (iii) Take a representation by closed real intervals I_v = [l_v, r_v] (every finite interval graph
has one). Let x_1 < ... < x_P be the distinct endpoint values, and T_p := {f(v) : x_p in I_v}. T_p is nonempty (x_p is
an endpoint of some interval). The intervals containing x_p pairwise intersect, so they form a clique; f is proper, so
|T_p| = #{v : x_p in I_v} <= omega(G) <= w. Colour k occurs (at an endpoint of a colour-k interval). (iv) Support: let
p..q be a run of colour c. Every index s in p..q has a colour-c interval I_v containing x_s, and the indices of
sample points in I_v form the block [index(l_v), index(r_v)], contained in the run (all those columns contain c). Take
any such v and j < c. By (i) there is a neighbour u with f(u) = j; I_u and I_v intersect, so
I_u cap I_v = [max(l_u, l_v), min(r_u, r_v)] is nonempty and its left end max(l_u, l_v) is an endpoint, i.e. a sample
point x_s with x_s in I_v (so p <= s <= q) and x_s in I_u (so j in T_s). Hence the run contains j. So the word is
supported and A(w, k) holds.

*Proof of "<=" (soundness; used only to sanity-check lower-bound certificates, which are in any case checked
directly by `verification/check_ff_certificate.py`).* Given a supported word, for each colour c and each run p..q of c
create the interval [p, q] with colour c. Same-coloured intervals are disjoint (runs of one colour are separated by a
column without c), intervals containing the integer point s are exactly those with colours in T_s, so each point is in
<= w intervals and by the Helly property omega <= w; support gives each colour-c interval a neighbour of every colour
j < c. Presenting the intervals in increasing order of colour, FF gives colour c to every colour-c interval (induction:
lower colours are blocked by the supporting neighbours, colour c itself is free because same-coloured intervals are
disjoint and higher colours are not yet presented). So FF uses colour k. QED.

### 3.2 The automaton
Reading a word left to right, define after T_1..T_p the state (F, (c, M_c) for c in T_p) where M_c is the set of
colours j < c seen in the current run of c (columns of the run up to p), and F = [k occurred in T_1..T_p].
* start states: after one column T: M_c = {j in T : j < c}, F = [k in T];
* transition by a nonempty column T (|T| <= w): legal iff every colour c in the current column with c not in T has
  M_c = {1..c-1} (its run ends, so it must be complete); new M_c = (old M_c if c was present, else {}) U {j in T: j<c};
  F' = F or [k in T];
* the word ends legally after T_P iff every current M_c is complete; it witnesses A(w,k) iff moreover F = 1.

The state determines exactly which continuations are legal and whether the word may end, so A(w, k) holds iff an
"accepting" state (F = 1, all M_c complete) is reachable from a start state. The state space is finite (at most
sum_{|S| <= w} prod_{c in S} 2^{c-1} * 2 states), so exhaustive reachability decides A(w, k) with no bound on the length
of the word / number of intervals.

### 3.3 Certificate for "not A(w, k)": an inductive invariant
A set V of states with (I) every start state in V, (II) every legal successor of every state in V is in V, and (III) no
state in V is accepting, proves not A(w, k): by induction on p the state after T_1..T_p of any word lies in V, so no
supported word containing colour k ends. `verification/check_invariant.c` checks (I)-(III) directly over the full
alphabet of all nonempty columns of size <= w (it does not use the incomparability restriction "Lemma L4" mentioned in
`work/A2_automaton/ffauto.cpp`, nor dominance pruning). Hence FF(w) <= k - 1.

### 3.4 What is not used
No bound on the number of intervals, no symmetry reduction, no WLOG on consecutive columns. The only mathematical
input is Lemma C ("=>") plus the definition of the automaton. Lemma C uses only the textbook facts that FF colourings
are Grundy colourings and the Helly property for intervals; it is the standard wall/column reduction (KST 2016 Prop. 1
gives the "<=" direction in their language; the "=>" direction is the routine converse written out above).

## 4. Results (details in findings/)

| claim | evidence | finding |
|---|---|---|
| FF(2) >= 4, FF(3) >= 7, FF(4) >= 11 | interval certificates re-checked by the definition-level checker, negative controls | F01 |
| FF(2) <= 4 and FF(3) <= 7 (so FF(3) = 7) | exhaustive reachability, 3 implementations agree on exact reachable-state counts (66 and 7057), invariant checked | F02 |
| FF(4) <= 11 (so FF(4) = 11) | exhaustive reachability, 4,876,733 states, invariant checked over all transitions, independent C++ re-implementation agrees on the count | F03 |

## 5. Scores (0-5)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | Li-Wu 2012 slides title "FF(4) >= 11" (S2); no later source located; Smith 2010 thesis unread. |
| Significance | 2 | exact small values of a classical on-line colouring quantity; a short note, not a change to the 5-vs-8 ratio question. |
| Agent comparative advantage | 4 | the decision procedure is a 25 s exhaustive computation once the reduction is written down. |
| Verification strength | 4 | inductive-invariant certificate checked by an independent C checker; exact counts agree across 3 implementations. |
| Compute feasibility | 4 | FF(4) needed 4.9M states; FF(5) >= 16 looks out of reach with this naive state space (session 1: >30M states, aborted). |
| Data accessibility | 5 | synthetic. |
| Time to first falsifiable result | 5 | hours (done). |
| Path to MPU | 3 | "FF(3)=7 and FF(4)=11, with a decision procedure" is a short note (e.g. Order, Discrete Math. note, or arXiv). |
| Prior-art saturation risk | 3 | small community; unread thesis is the main risk. |
| Venue fit | 3 | Order / DM / EJC-short notes. |
| Reproducibility | 5 | one g++ compile + 1 minute. |
| Human-expert dependency | 4 | expert check of Lemma C and of the novelty question (Smith thesis, Li-Wu, Kierstead) needed. |

## 6. Decision

**GO** (as a small finishable note; portfolio role: finish candidate). Reason: the upper bounds FF(3) <= 7 and
FF(4) <= 11 are certified by an independently checked inductive invariant over a complete model (Lemma C), which with
the lower-bound certificates gives FF(3) = 7 and FF(4) = 11; the latter appears not to be stated anywhere we could read
(Li-Wu 2012 stated only FF(4) >= 11).

Kill criteria (pre-registered 2026-10-03): (K1) Smith 2010 thesis, a Li-Wu paper, or any other source already states
FF(4) = 11 (with proof) -> relabel F03 as rediscovery, PRIOR_ART_COLLISION, PARK. (K2) a flaw in Lemma C or a
disagreement between implementations -> FALSIFIED / retract F02-F03. (K3) FF(5) extension shows no path in 2 work
blocks -> keep the note at w <= 4 and finish.

Correlated-verification caveat: all code (search, checker, independent re-implementations) and Lemma C were written
by agents of the same model family; a human must read Lemma C and check_invariant.c before the result is reported
outside this repository.
