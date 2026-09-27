# PS-L029 — Exact integrality gap of the 2-edge-connected subgraph LP (2EC) for n = 11, 12 (+ half-integral to n = 18), with companion PS-L030 (1,2-TSP 10/9 re-verification)

**Deep dive written:** 2026-09-27 by a deep-dive auditor subagent (publication_scout program). **Status of this file:** in progress (written incrementally).
**Lead records:** `raw_leads.json` PS-L029 (scout S3-02) and PS-L030 (scout S3-03); scout notes `LITERATURE/scout_reliability_combopt.md`.
**Pilot code:** `DEEP_DIVES/pilots/PS-L029/` (see §3).

---

## 1. Frozen statement

**Objects.** `K_n = (V, E)`, `|V| = n`. For a cost vector `c ∈ R^E_{>=0}, c ≠ 0`:

* **2EC** (Alexander–Boyd–Elliott-Magwood (ABEM) 2006, eq. (1)–(4)): `opt(2EC_n, c) = min { c·x : x(δ(S)) >= 2 for all ∅ ≠ S ⊊ V, x ∈ Z^E_{>=0} }`
  (multi-subgraphs allowed; `x_e` = number of copies of edge `e`).
* **2ECLP**: the same without integrality.
* **SEP_n** (subtour polytope, what Cook–Hougardy–Petrich (CHP) call `S^n`): `{x ∈ R^E_{>=0} : x(δ(v)) = 2 ∀v, x(δ(S)) >= 2 ∀S}`.
* **Integrality gap** `α^{2EC}_n = max_{c >= 0, c ≠ 0} opt(2EC_n, c) / opt(2ECLP_n, c)`.

**Reduction that makes the question finite (verified in ABEM full text, §2, 2026-09-27).** For every `n >= 3`:
(i) `c` may be replaced by its metric completion (multi-edges allowed), so `α^{2EC}_n = α^{2EC,metric}_n`;
(ii) for metric `c`, `opt(2ECLP) = opt(SEP)` (parsimonious property, Goemans–Bertsimas; Williamson 1990 thesis);
(iii) Lemma 3–4 of ABEM: for metric `c` some optimal 2EC solution is a *simple*, edge-minimal, 2-vertex-connected subgraph.
Hence, with `{x^1, …, x^k}` the vertices of `SEP_n` (one per isomorphism class suffices, the gap being invariant under relabelling):

`1/α^{2EC}_n = min_i V_i`, where `V_i := min { c·x^i : c >= 0, c_ik <= c_ij + c_jk ∀ i,j,k, c(H) >= 1 for every 2-edge-connected spanning subgraph H of K_n }`.

(The ABEM LP (11) additionally imposes "x^i is SEP-optimal for c"; dropping it changes individual `V_i` but not `min_i V_i` — same argument
as CHP's `gap+` LP for the TSP, where tours replace 2EC subgraphs. This is our own two-line argument, to be written into the paper.)

**Questions frozen for this candidate.**

| id | question | what counts as a result |
|---|---|---|
| Q1 (main) | exact `α^{2EC}_11` and `α^{2EC}_12` over **all** vertices of `SEP_n` (complete CHP lists: 4,973 and 68,342 isomorphism classes) | the exact rational value, the attaining vertex/vertices with an explicit metric `c` (lower-bound certificate), and a rational dual certificate for **every** vertex (upper-bound certificate) |
| Q2 | exact `α^{2EC}_13` over all 1,050,837 vertex classes | same; compute-risky (see §3) |
| Q3 | half-integral restriction: `α^{2EC,1/2}_n` for n = 13, 14 (re-check of ABEM Table 2, whose n = 13, 14 lists missed 5 + 18 vertices per CHP) and new values for n = 15–18 (CHP half-integral lists: 1.11M, 6.78M, 42.1M, 266M classes) | exact values with the same certificates; n = 17, 18 compute-risky |
| Q4 (companion, PS-L030) | 1,2-TSP: `max {opt(TSP,c)/opt(SEP,c) : c ∈ {1,2}^E}` for n = 11, 12 with complete lists (Qian–Schalekamp–Williamson–van Zuylen verified `<= 10/9` for n <= 12, before the lists were known to be incomplete), then n = 13 (+) | a certified per-vertex bound `<= 10/9` (or a counterexample), plus the list of attaining vertices |

**Partial results that count.** (a) Exact `α^{2EC}_11` alone (the one-vertex correction of n = 11 is not enough by itself, but the general n = 11 value was never computed — ABEM did n = 11 only over half-integral vertices). (b) A corrected/confirmed ABEM Table 2 for n = 13, 14. (c) Half-integral values for n = 15, 16 (the ABEM family already gives `13/11 > 7/6` at n = 16, so the half-integral n = 16 value is at least `13/11`).
**Not a result:** re-deriving the TSP values (CHP did that to n = 16).

