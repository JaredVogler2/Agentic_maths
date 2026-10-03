# PS-L071 statement-fidelity review (brief §9.6), 2026-10-03

Role: statement-fidelity reviewer. I did not take part in discovery. Every quote below was copied from the local
full-text extracts in `literature/src/` (pdftotext of the arXiv PDFs; the SHA256 values are in
`literature/src/SHA256SUMS_local_copies.md`). Line numbers refer to those `.txt` files. I did not use WebFetch:
all four sources were available locally in full.

Instance reviewed: `work/A3_discriminant_search/certificate_params.json`
(sha256 f1b747d66c55843390963bc7ded3dc9158be65f80c7d719b8728d2bf4396494a).

    b12 = 202981/50000, b13 = 81819/20000, b14 = 16307/4000,
    b23 = 102587/25000, b24 = 81327/20000, b34 = 102439/25000          (all > 0, all ~ 4.08)
    P1 = -7/50000, P2 = -49/25000, P3 = 213/100000, P4 = -(P1+P2+P3) = -3/100000
    convention: P_i = sum_{k != i} b_ik sin(theta_i - theta_k), theta_4 = 0

## 0. Re-verification of the instance (task item (c))

I reran every check myself on 2026-10-03, using 1 core each. The outputs are in
`red_team/statement_fidelity_2026-10-03/`.

| check | tool | result |
|---|---|---|
| A. `verification/exact_count.py --json certificate_params.json` | sympy Groebner over Q, then flint charpoly, then Sturm | D = 20; chi squarefree; **20 real roots**. Two separating forms (seeds 1 and 2) agree. Runtime 4.8 s. |
| B/C. `verification/krawczyk_angles.py certificate_params.json` | interval Krawczyk + arb root isolation | 20 disjoint boxes, each Krawczyk-certified; arb: 20 simple roots, **0 certified non-real**, 20 balls meeting the real axis. |
| D. own msolve run (independent input generator `indep.py`, which does not use exact_count.py) | msolve F4 + real root isolation | dimension 0; rational parametrisation of degree 20; **20 real solution boxes**. |
| sign / sum checks (exact Fractions, `indep.py`) | python | all six b_ik > 0: **True**. P4 = -3/100000, so sum_i P_i = 0 exactly; every P_i is nonzero. |

How this certifies the count:

- D = 20 is the dimension of Q[x,y]/I. Together with a squarefree characteristic polynomial of a linear form, it
  gives exactly 20 distinct complex solutions. The ideal is radical and zero-dimensional, so **all solutions are
  isolated and simple** (multiplicity 1).
- 20 is the Baillieul-Byrnes bound C(6,3), so no solutions are lost at infinity.
- All 20 are real (method A upper and lower, B lower, D independent).
- A real solution with x_i^2 + y_i^2 = 1 is a point of the torus T^3 = T^4 / S^1, using the gauge theta_4 = 0.

**Verdict on (c): CONFIRMED.** The instance has exactly 20 complex solutions, all simple, and all 20 are real. All
couplings are positive.

Extra fact, certified by the same methods A/B/C and newly computed here: **with the same b and P = 0**, the system
has D = 20, is squarefree, and has only **12 real** solutions (8 are non-real, certified by arb). Files:
`P0.exact_count.out` and `P0.krawczyk.out`. So the nonzero injections are essential for this instance. They are not a
small perturbation of a 20-real configuration at P = 0.

## 1. Sign-convention map (task item (b))

- Kuramoto (NNA eq. (25)): theta_i' = omega_i - sum_j k_ij sin(theta_i - theta_j). An equilibrium satisfies
  omega_i = sum_j k_ij sin(theta_i - theta_j).
- Ours: P_i = sum_k b_ik sin(theta_i - theta_k).

The two formulations are identical under **omega_i = P_i, k_ij = b_ij**, with no sign flip. Positive b is therefore
attractive (synchronising) Kuramoto coupling.

Necessary condition: summing the equilibrium equations over i, the antisymmetry of sin and k_ij = k_ji give
sum_i omega_i = 0. This is Coss et al. IC1, quoted in §4. It holds here exactly: omega_4 = P4 = -(P1+P2+P3). The
fourth equation (i = 4) is implied by the other three for the same reason, so imposing only i = 1, 2, 3 (as
exact_count.py does) is complete.

MNMH eq. (3) and LZBL eq. (1) use the same convention, P_i = sum |V_i||V_k| b_ik sin(theta_i - theta_k), with
|V| = 1 (LZBL with g = 0). So the map to the power-flow papers is also the identity.

The count is invariant under a global sign change: (b, P) -> (-b, P) via theta -> -theta. So "positive" versus
"negative" sign conventions for susceptance cannot change any count discussed here.

## 2. Source-by-source fidelity

### 2.1 Lindberg-Zachariah-Boston-Lesieutre, arXiv:2010.03069v1 (local `lzbl.txt`), Sec. IV-B

Verbatim (lines 1149-1166; the binomial is garbled by pdftotext and is reconstructed as C(2n-2, n-1)):

> "A major open question for this family of graphs is the following:
> Question 1. What is the maximum number of real solutions for a complete n−node network?
> We can use the Ballieul and Byrnes bound [1] to get an upper bound of C(2n−2, n−1). For n = 3 this bound is
> achievable as we see instances of 6 real solutions. For n = 4, this bound says we have at most 20 real solutions
> but so far we have only found examples of at most 18 real solutions. It is open as to whether or not this bound is
> tight for any case n ≥ 4."

Model in force. Sec. II-B, lines 154-160 and 171-183:

> "B. Assumption: Lossless and Zero Power Injections ... we assume that the power network is lossless, meaning
> gkm = 0 for all branches. In addition, we will assume zero power injections, i.e. Pk = 0 for all nodes vk. The
> assumption of zero power injections is made because this condition typically admits the most real-valued
> solutions [footnote 1] ... Without loss of generality we assume Vk = 1 for each k. ... Therefore, the only
> parameters of the system are the susceptances, bkm."

Footnote 1 (line 164): "Certain rare examples have been found where this fails to be true [11]". Here [11] is
Zachariah, Charles, Boston, Lesieutre, ISCAS 2018.

Other model details:

- **Equation and sign:** P_k = sum_m V_k V_m (g_km cos(theta_k - theta_m) + b_km sin(theta_k - theta_m)), eq. (1).
  This is the same as ours.
- **Free parameters:** b_km only (P = 0, V = 1, g = 0).
- **Coupling sign:** not restricted. Lines 199-202 say susceptances are drawn "uniformly at random from the unit
  sphere", which gives signed values.
- **Counting:** slack theta_0 = 0, in variables (x_k, y_k) on unit circles, so counts are modulo global rotation on
  the torus.
- **Trivial solutions:** with P = 0 there are 2^{n-1} = 8 "trivial" real solutions (y_k = 0). The tables count
  *nontrivial* solutions. Table XII (K4) has maximum 10 nontrivial, at frequency 4e-6, so 8 + 10 = 18 in total, which
  matches "at most 18".
- **Wording:** Question 1 and the "at most 20 real solutions" sentence count all solutions, trivial ones included.
- Corollary 1 (line 324) mentions nonzero injections only in an irreducibility argument. All experiments and the
  question sit inside the P = 0 standing assumption.

**Finding (a): CONFIRMED.** LZBL pose Question 1 and the "open ... tight for any case n >= 4" sentence inside a model
with zero injections (P = 0), which the paper declares for "the rest of this paper". Our instance has P != 0.

- **It does NOT answer LZBL's literal question.** Whether 20 real solutions occur at P = 0 for K4 remains open.
- Internal evidence suggests 20 may be impossible at P = 0:
  - A2 (`work/A2_p0_exact/README.md`) has an exact reduction: #real = 8 + 2 N_c.
  - A2 states an *observed, unproved* Conjecture C (N_c - N_h <= 4), which would cap P = 0 at 18. Screening found
    N_c = 6 never (300 000 samples plus 180 000 hill-climb evaluations).
  - F02 certifies 18 at P = 0. This matches LZBL's numerical maximum.
  - The same b as our certificate gives only 12 at P = 0 (§0).
- If Conjecture C were proved, the P = 0 version would have answer 18 < 20, the opposite of the general-P answer.
- **It does answer the underlying bound question that LZBL cite**, namely tightness of the Baillieul-Byrnes bound
  C(6,3) = 20 for the lossless complete 4-node PV network, once injections are allowed to be nonzero. The bound
  itself (LZBL line 366: "for complete graphs Kn ... with real-valued power injections") is stated for general P.
- **Scope ambiguity:** "for any case n >= 4" can be read as "for some n >= 4" or "for each n >= 4". Our instance
  addresses n = 4 only. Under the second reading, n >= 5 remains open in any case.
- Our P = 0 versus P != 0 contrast (12 versus 20 at the same b) is an extreme instance of LZBL's own footnote 1:
  zero injections do not always maximise the real count.
- The journal version (IEEE TPWRS 38(2), 2023, DOI 10.1109/TPWRS.2022.3170232) was not read (paywalled). Wording
  there: UNVERIFIED. This is owner task T2 in the NOVELTY_AUDIT.

### 2.2 Bates-Breiding-Chen-Hauenstein-Leykin-Sottile, arXiv:2302.08585v2 (local `nna.txt`), §6.1 "The Kuramoto model"

Verbatim, model (lines 1625-1634, eq. (25)):

> "θ̇i = ωi − Σ_{j∼i} kij sin(θi − θj) for i = 0, . . . , n.
> Here, θ0 , . . . , θn ∈ [0, 2π) are the phases of the oscillators, ωi are their natural frequencies, kij = kji are
> coupling coefficients, and j ∼ i is adjacency in the graph G underlying the network."

Verbatim, open statement (lines 1651-1656):

> "In the 1980s, Baillieul and Byrnes [2] showed that a complete network of three oscillators has at most six
> complex equilibria, and all may be real. For a complete network of four oscillators, they constructed 14 real
> equilibria. There are 20 complex equilibria. In the 2010s, Molzahn, et al. [74] showed there could be 16 real
> equilibria and in 2020, Lindberg et al. [71] improved this to 18. It remains unknown if all 20 complex equilibria
> can be real."

Context (lines 1636-1640): equilibria are described as frequency-synchronised configurations, "the oscillators are all
tuned to their mean frequency". Line 1660: the bound is "attained for generic parameters {ωi} and {kij} whose network
is a complete graph".

Model details:

- **Equation:** NNA eq. (25), the same as ours with omega = P and k = b.
- **Free parameters:** omega_i and k_ij, both arbitrary real.
- **Frequencies:** omega_i are not set to zero.
- **Coupling sign:** k_ij = k_ji, with no sign restriction stated.
- **Counting:** "equilibria", against a complex count of 20 = C(6,3) for 4 oscillators. That is the gauge-fixed
  (modulo rotation) count, since T^4 itself has no isolated equilibria.
- The cited 18 (Lindberg et al.) is at P = 0, but the open sentence is not restricted to omega = 0.

**Verdict: ANSWERED EXACTLY.** Our instance is a complete network of four oscillators in NNA's model (25). It has
k_ij = k_ji > 0, natural frequencies omega_i summing to zero (so these are literal equilibria, not only frequency-
synchronised states in a rotating frame), exactly 20 complex equilibria, and all 20 real. This settles "It remains
unknown if all 20 complex equilibria can be real" affirmatively. Positive coupling makes it the Kuramoto model in the
physically standard (attractive) sense, which is stronger than NNA require.

### 2.3 Coss-Hauenstein-Hong-Molzahn, arXiv:1705.06568v2 (local `coss.txt`), Sec. 1

Verbatim (lines 181-193; the binomial is garbled by pdftotext and reconstructed):

> "Counting equilibria: The second problem is to determine the maximum number of equilibria (up to trivial shifts –
> see Section 2). Existing upper bounds on the number of equilibria are based on bounds for the number of complex
> solutions to (4). In [2], an upper bound on the number of equilibria of the Kuramoto model with an arbitrary
> coupling matrix κ ∈ R^{n×n}, i.e., the equilibria satisfy
> ων = (1/n) Σ_{µ=1}^{n} κνµ sin(θν − θµ), for ν = 1, . . . , n, (5)
> is C(2n−2, n−1). This bound is sharp for n = 2 and n = 3. It is an open question (first posed in [2, Question 5.1])
> whether the upper bound of C(2n−2, n−1) can be achieved for n ≥ 4."

Here [2] is Baillieul and Byrnes, IEEE TCS 29(11), 1982 (line 2464).

Section 2 conventions (lines 270-286):

> "so that equilibria can only exist when Σ ων = 0. ... IC1: ω1 + · · · + ωn = 0. If θ = (θ1, . . . , θn) is a solution
> of (3), then shifting all angles by φ ... is also a solution. Thus, we want to both compute and count equilibria
> modulo shift."

IC2 (lines 301-310) excludes omega = 0 because of positive-dimensional sets in the uniform case.

Model details:

- **Equation:** eq. (5), with a 1/n factor. Our instance corresponds to kappa = n b = 4 b and omega = P, with the same
  sign.
- **Free parameters:** omega and kappa.
- **Coupling:** kappa is an "arbitrary coupling matrix". Symmetry is not stated in the sentence; BB's bound is for the
  symmetric lossless case. No sign restriction.
- **Frequencies:** must sum to zero (IC1).
- **Counting:** "up to trivial shifts" (modulo global rotation), real equilibria against the complex count of (4).

**Verdict: ANSWERED EXACTLY for n = 4, with a scope caveat.**

- The instance is a symmetric, positive kappa (a special case of "arbitrary"), satisfies IC1, and has omega != 0
  (IC2). It has C(6,3) = 20 isolated equilibria modulo shift, all real. So "the upper bound ... can be achieved" is
  answered YES for n = 4.
- "for n >= 4" is not settled for n >= 5.
- The Coss sentence is a *paraphrase* of BB Question 5.1. The BB original was not read: its exact wording, and
  whether BB assumed positive susceptances or P = 0, is UNVERIFIED_FROM_MEMORY (NOVELTY_AUDIT owner task T1).
- Do not claim to answer "Baillieul-Byrnes Question 5.1" verbatim until T1 is done. Claim to answer it "as stated by
  Coss et al. (2018)".

### 2.4 Molzahn-Niemerg-Mehta-Hauenstein, arXiv:1603.05908v1 (local `mnmh.txt`), conjecture

Verbatim statements:

- Abstract (lines 27-30): "From this analysis, it is conjectured that the system has at most 16 real solutions, which
  is strictly less than the maximum number of complex solutions, namely 20."
- Sec. I (lines 187-188): "This analysis and computations lead to the conjecture that no choice of parameters will
  produce more than 16 isolated real solutions."
- End of Sec. III (lines 720-722): "we conjecture that the upper bound of 16 real solutions extends to general
  four-bus systems of PV buses."
- Sec. IV (lines 734-736): "the conjecture that the power flow equations for a lossless, four-bus system of PV buses
  has no more than 16 real solutions."

Model (Sec. II-B, lines 255 and 263-268, eq. (3)):

> "lossless, four-bus system of PV buses connected by lines with arbitrary susceptances ... the active power
> injection parameters P2, P3, and P4 may be positive, negative, or zero. The voltage magnitude parameters |Vi| ...
> are positive. The line susceptance parameters may be positive (inductive), negative (capacitive) or zero."
> "Σ_{k≠i} |Vi||Vk| bik sin(θi − θk) = Pi, i = 2, 3, 4 (3)"

Bus 1 is the slack bus (Vd1 = |V1|, Vq1 = 0). MNMH also show that |V| = 1 is without loss of generality (rescale b).

Model details:

- **Equation:** eq. (3), the same as ours with node relabelling (their slack 1 is our 4).
- **Free parameters:** P, |V|, b. P is explicitly allowed nonzero.
- **Coupling sign:** any sign.
- **Counting:** "isolated real solutions" with the slack angle fixed (modulo rotation), against the complex count of
  20.
- What MNMH *proved*, Sec. III, lines 711-718: 16 is the maximum when P = 0 (or near 0) and some b_ik is at or near
  0. Our b_ik are all about 4.08, far from 0, so this proved local statement is not contradicted.

**Verdict: REFUTED EXACTLY.**

- The conjecture explicitly covers nonzero injections and arbitrary-sign susceptances.
- Our instance is a lossless four-bus all-PV system (|V| = 1) with 20 isolated real solutions, which is > 16.
- The conjecture was already contradicted in substance by LZBL's 18 (numerical, P = 0, no parameters printed) and
  by internal F02 (certified 18 at P = 0). The NOVELTY_AUDIT notes that no published source says so explicitly.
- Our instance refutes it by the maximal margin. It also shows the gap MNMH predicted ("strictly less than ... 20")
  does not exist for n = 4.

## 3. Summary verdict

| published statement | model (P / omega; coupling sign) | answered by the certified instance? |
|---|---|---|
| NNA (arXiv:2302.08585v2) §6.1: "It remains unknown if all 20 complex equilibria can be real." | general omega, k_ij = k_ji, no sign restriction | **YES, exactly** (with positive coupling, a stronger form) |
| Coss et al. (arXiv:1705.06568v2) §1: "open question ... whether the upper bound C(2n−2,n−1) can be achieved for n ≥ 4" | general omega with sum = 0, omega != 0; arbitrary kappa | **YES for n = 4**; n >= 5 untouched. BB Q5.1 original UNVERIFIED (T1). |
| MNMH (arXiv:1603.05908v1) conjecture: at most 16 (isolated) real solutions for general lossless 4-bus PV systems | general P, |V|, signed b | **REFUTED exactly** (20 > 16) |
| LZBL (arXiv:2010.03069v1) Question 1 / "open ... tight for any case n ≥ 4" | **P = 0 (zero injections)**, signed b | **NOT answered literally.** Answers only the general-injection version of the BB-bound tightness question at n = 4. The P = 0 case stays open, with internal evidence (A2 Conjecture C, observed only) pointing to a cap of 18. |

## 4. Wording the owner should use

Recommended main claim:

> "We give an explicit rational instance of the Kuramoto model on the complete graph K4 with positive, symmetric
> couplings k_ij and natural frequencies omega_i summing to zero, θ̇_i = ω_i − Σ_j k_ij sin(θ_i − θ_j), whose
> equilibrium system (modulo global phase shift) has exactly 20 = C(6,3) complex solutions, all simple and all real.
> Equivalently, it is a lossless four-bus network of PV buses with unit voltage magnitudes and nonzero active injections
> having 20 real power-flow solutions. This is certified in exact arithmetic (Groebner basis over Q with a squarefree
> eliminant and Sturm count, confirmed independently by msolve and by interval Krawczyk boxes). It shows that the
> Baillieul-Byrnes bound is attained by real equilibria for n = 4, answering the question recorded by Coss et al.
> (2018) and by Bates et al. (Numerical nonlinear algebra), and disproving the conjecture of Molzahn et al. (2016) that
> at most 16 real solutions exist."

Required qualifiers:

1. "**with nonzero natural frequencies / injections**." State explicitly that at zero injections (the setting of
   Lindberg et al.'s Question 1) the question remains open. Report that the same couplings give only 12 real
   solutions at P = 0. Present A2's 18-cap only as an observed conjecture, with no proof.
2. Do **not** write "answers Lindberg et al.'s Question 1" without the P = 0 caveat. Acceptable: "answers, for
   nonzero injections, the tightness question that Lindberg et al. raise for K4 under zero injections".
3. Do **not** write "answers Baillieul-Byrnes Question 5.1" until the 1982 original has been read (T1). Write "the
   question attributed to Baillieul and Byrnes [Question 5.1] by Coss et al."
4. Say "n = 4", not "n >= 4".
5. Disclose that the 20-real region is thin. Rounding to denominator 10^4 drops the count to 16 (A3 README). The
   instance is nonetheless an open condition: all 20 roots are simple, so a neighbourhood also has 20.
6. Provenance caveat: all certifications so far were run in sessions of the same program, which is correlated
   provenance. Before submission, an external rerun is advisable, for example with HomotopyContinuation.jl plus
   certification, or Bertini/alphaCertified.

## 5. Unverified / open items

- BB 1982 Question 5.1 verbatim, and whether it assumes P = 0 or positive b: UNVERIFIED_FROM_MEMORY (T1).
- LZBL TPWRS journal version wording: UNVERIFIED (T2).
- NNA journal venue: not determined (T4).

## Files produced (`red_team/statement_fidelity_2026-10-03/`)

- `certificate.exact_count.rerun.out` and `certificate.krawczyk.rerun.out`: reruns on the certificate.
- `indep.py`: independent msolve input builder plus sign/sum checks. Run it from a scratch directory, because it
  writes `in.ms` and `out.ms` to the working directory.
- `cert_in.ms` and `cert_real.out`: msolve input and real-root output; 20 real.
- `cert_P0.json`, `P0.exact_count.out` and `P0.krawczyk.out`: the same b at P = 0, giving 12 real of 20.
