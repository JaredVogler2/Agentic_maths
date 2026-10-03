# PS-L044 deep dive: five identical point vortices (brief §8.1, §8.2, §12)

Written 2026-10-03 (run claude/jolly-faraday-ajtslt, high-ceiling probe steps 1-2 of §8.5). All checking was done by
one model family, so the evidence is correlated.

## 1. Frozen statement

**Source.** W. Kim, "Classification of Stationary Configurations of Four Identical Point Vortices",
arXiv:2609.15090v2 [math.DS], 19 Sep 2026 (v1 dated 14 Sep 2026). Full text read via arxiv.org/html, 2026-10-03.

**Remark 1.5, verbatim (v2):**
> Remark 1.5 (Conjecture on five-vortex system).
> It is natural to expect that the two configurations that Mayer found on five magnets are the only stable
> configurations in the five-vortex system.
> The stability of the regular pentagon is well known, as we can see in the result of the Kurakin and Yodovich [6].
> The square with a center configuration belongs to the family consisting of a regular $n$-gon together with a
> central vortex, whose relative equilibria and stability were analyzed by Cabral and Schmidt [2].
> In particular, the square with a center configuration is a stable relative equilibrium of the five-vortex system.
> There may be other relative equilibria of the five-vortex system such as collinear configurations, but they are
> expected to be unstable saddle points.

So the two "Mayer" configurations are the **regular pentagon** and the **square with a central vortex** (Kim names
both in the Remark; the Mayer 1878 paper itself was not re-read: UNVERIFIED_FROM_MEMORY that Mayer's five-magnet
table shows exactly these two).

**Model and normalisation (Kim, Def. 1.1-1.3, §3).** Positions $z_i\in\mathbb C$, circulations $\Gamma_i=\Gamma\neq0$,
Hamiltonian $W=-\frac{1}{2\pi}\sum_{i<j}\Gamma_i\Gamma_j\log|z_i-z_j|$, Kirchhoff equations
$\Gamma_i\dot x_i=\partial W/\partial y_i$, $\Gamma_i\dot y_i=-\partial W/\partial x_i$. Centre
$\bar z=\frac1N\sum z_i$, impulse $I=\sum|z_i-\bar z|^2$. Stationary configuration (O'Neil 1987):
$\dot z_i-\dot z_j=\omega(z_i-z_j)$, $\omega\in\mathbb C$; relative equilibrium: $\dot z_i=i\omega(z_i-z_0)$,
$0\neq\omega\in\mathbb R$. For identical circulations every stationary configuration is a relative equilibrium
(O'Neil's necessary conditions; Kim Prop. 2.1). Relative equilibria = critical points of $W$ on
$\mathcal Z=\{\sum z_i=0,\ I=1,\ \text{no collisions}\}$; with $G_i=\sum_{j\ne i}(z_i-z_j)/|z_i-z_j|^2$ the
equation is $G_i=\mu z_i$, and $\sum_i z_i\cdot G_i=\binom N2$ gives, for general N (same derivation as Kim's
Lemma 3.1, which states N = 4: $\omega=3\Gamma/(\pi I)$), $\omega=N(N-1)\Gamma/(4\pi I)$, i.e. **$\omega=5\Gamma/(\pi I)$
for N = 5** (derived here, not stated by Kim).

**What "stable" means in Kim.** Kim never defines it. In the N = 4 paper "stable" is used for "global (hence local)
minimiser of $W$ on $\mathcal Z$" (abstract: "the square configuration is the global minimizer of the Hamiltonian,
whereas the other two configurations are saddle points. In particular, the square is the unique stable
configuration"). The cited sources use: Kurakin-Yudovich 2002 = nonlinear (Lyapunov, modulo rotation) stability of
the regular n-gon, n <= 7 (Kim §1.3: "proved nonlinear stability for the regular $n$-gon with identical circulations
when $n\leq 7$"); Cabral-Schmidt 2000 = "Lyapunov stability" (Kim §1.3). The precise target used here: **stable =
Lyapunov stable modulo rotation in the co-rotating frame (orbital stability of the relative-equilibrium circle)**.
For positive identical circulations Roberts (SIADS 2013, arXiv:1301.6194, abstract read) proved: linearly stable
<=> nondegenerate minimum of H on a level set of the angular impulse (mod rotation), and linear stability implies
nonlinear stability (Dirichlet criterion); Roberts (ARMA 2018, arXiv:1709.01242, abstract read): Morse index = number
of pairs of real eigenvalues. So for identical vortices all notions (variational min, linear, nonlinear) coincide
except possibly at degenerate critical points.

**Precise mathematical target.** (a) List all solutions of
$\sum_{j\ne i}\frac{1}{z_i-z_j}=\lambda\,\overline{z_i}$, $\lambda>0$, $i=1..5$, $z_i$ distinct, modulo translation,
rotation, positive scaling and permutation (Wang's normalisation: $\lambda=2$, $\sum|z_i|^2=5$). (b) For each, decide
whether it is a nondegenerate local minimum of $W$ (equivalently a nondegenerate local maximum of
$\Delta_5=\prod_{i<j}|z_i-z_j|^2$) on the shape space; Kim's conjecture asserts exactly the pentagon and centred square.

## 2. Prior-art audit (§12; openness check, ~35 min, 2026-10-03)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | O'Neil 1987 (via Kim's summary only); Campbell-Ziff 1978/79 catalogue and Aref et al. 2003 "Vortex crystals" (not accessible: IDEALS PDF returned HTML, other copies paywalled) | numerical N <= 30 catalogue of stable configurations exists (Dirksen 2012 thesis, p. ~3: "The Catalog list all stable configurations for N = 1, ..., 30"); the N = 5 table entries themselves were NOT read |
| strongest current work | yes | Wang, arXiv:2610.00358 (full text html, read §1, §2, §5, §7.3, refs); Faugère-Svartz ISSAC 2012 (abstract via OpenAlex; project site polsys.lip6.fr/~jcf/vortices returned 503) | **collision**: exact classification of N = 5 identical-vortex relative equilibria published twice |
| papers citing the strongest work | partly | Semantic Scholar citations of 2609.15090: 0 (2026-10-03); of 2610.00358: 0; of 1812.07279: 17 listed, none on vortices; OpenAlex/Semantic Scholar for Faugère-Svartz: rate-limited (HTTP 429), OpenAlex reports cited_by_count 22, list not retrieved | nothing found that addresses Kim's Remark 1.5 |
| exact equations / distinctive numbers searched | yes | "five identical vortices", "Faugère Svartz", quartic $10H^4-65H^3+140H^2-97H+6$ context | led to Wang 2026 |
| equivalent formulations / older terminology | yes | Mordell/Birch discriminant problem (max of $\prod|z_i-z_j|^2$ on $\sum|z_i|^2=n$) = Fekete points with Gaussian weight = Ginibre mode = identical-vortex RE (Wang §2, §7) | the equivalent formulation is how the N = 5 case got solved |
| recent preprints (last 24 months) | yes | arXiv abs pages for 2609.15090, 2610.00358, 2601.01165 (Moczurad-Zgliczynski unequal-mass Newtonian, not vortices), 2103.11975 (Yu-Zhu finiteness five-vortex), 1905.05297 | see table below |
| theses / dissertations | partly | T. Dirksen, MSc thesis DTU 2012 (PDF text; figures not readable as text) | N = 5 relative-equilibrium figures exist (App. A.4); stability numbers not extracted |
| code and data repositories | yes | Wang's script wangjie212.github.io/jiewang/codes/n5_complete_verification.py downloaded (sha256 24e0b1e4...3757), copied to `literature/`, read for imports, **run: 6.4 s, "ALL EXACT CHECKS PASSED"**, output `literature/wang2026_verification_run.txt` | reproduces five shapes and discriminants |
| author pages / errata | no | — | — |
| negative results that could rule out the idea | yes | Roberts 2013 theorem (abstract) | makes the stability part a short corollary |
| source that poses the question verbatim | yes | Kim Remark 1.5 (quoted in §1) | posed 2026-09-14/19 |
| competition | yes | Wang 2026-09-30 is itself AI-assisted ("GPT-6 Astra" acknowledged); Kim acknowledges "Claude Fable 5" | very active, AI-assisted area |
| "assume it is already solved" | yes | Wang 2026 read in the relevant sections; Faugère-Svartz abstract | it is solved (classification); stability = corollary |

**Sources table**

| # | authors | year | title | venue | URL | accessed | inspection | relevance |
|---|---|---|---|---|---|---|---|---|
| S1 | W. Kim | 2026 | Classification of Stationary Configurations of Four Identical Point Vortices | arXiv:2609.15090v2 | https://arxiv.org/abs/2609.15090 | 2026-10-03 | full text (html) | poses Remark 1.5; N = 4 classification |
| S2 | J. Wang | 2026 | The Five-Point Case of Mordell's Discriminant Inequality | arXiv:2610.00358 (2026-09-30) | https://arxiv.org/abs/2610.00358 | 2026-10-03 | full text of §1-2, §5, §7.3, refs; script run | **exact N = 5 classification (Thm 5.4, Cor. 7.3)**: pentagon, centred square, collinear, E-, E+ |
| S3 | J.-C. Faugère, J. Svartz | 2012 | Solving polynomial systems globally invariant under an action of the symmetric group and application to the equilibria of N vortices in the plane | ISSAC 2012, pp. 170-178, doi:10.1145/2442829.2442856 | https://doi.org/10.1145/2442829.2442856 | 2026-10-03 | abstract (OpenAlex) + secondary description (S2 §1: "Their method reduces the N=5 polynomial system from 2060 complex solutions to a symmetric system with 17 solutions"); site https://polsys.lip6.fr/~jcf/vortices/ returned 503 | exact algebraic solution for N = 5, 6, 7 (N = 7 univariate polynomial of degree 521 per search snippet, UNVERIFIED) |
| S4 | G. E. Roberts | 2013 | Stability of Relative Equilibria in the Planar N-Vortex Problem | SIAM J. Appl. Dyn. Syst. (arXiv:1301.6194) | https://arxiv.org/abs/1301.6194 | 2026-10-03 | abstract | linear stability <=> nondegenerate min; implies nonlinear stability (positive circulations) |
| S5 | G. E. Roberts | 2018 | Morse Theory and Relative Equilibria in the Planar n-Vortex Problem | ARMA (arXiv:1709.01242) | https://arxiv.org/abs/1709.01242 | 2026-10-03 | abstract | Morse index = # real eigenvalue pairs; no accumulation on collisions |
| S6 | X. Yu, S. Zhu | 2021/2025 | On Finiteness of Stationary Configurations of the Planar Five-vortex Problem | arXiv:2103.11975 | https://arxiv.org/abs/2103.11975 | 2026-10-03 | abstract | finiteness for same-sign vorticities (N = 5) |
| S7 | M. Moczurad, P. Zgliczyński | 2019 | Central configurations in planar n-body problem with equal masses for n = 5, 6, 7 | Celest. Mech. Dyn. Astr. (arXiv:1812.07279) | https://arxiv.org/abs/1812.07279 | 2026-10-03 | abstract | CAP method (Newtonian only); 17 forward citations, none vortex |
| S8 | M. Moczurad, P. Zgliczyński | 2026 | Central Configurations with Unequal Masses: Finiteness in Several Exceptional Cases of Five Bodies | arXiv:2601.01165 | https://arxiv.org/abs/2601.01165 | 2026-10-03 | abstract + html grep (no "vortex") | not vortices |
| S9 | X. Hu, A. Portaluri, Q. Xing | 2019 | Morse index and stability of the planar N-vortex problem | arXiv:1905.05297 | https://arxiv.org/abs/1905.05297 | 2026-10-03 | abstract | stability via inertia indices; applications N = 3, 4 only |
| S10 | M. Hampton, G. E. Roberts, M. Santoprete | 2014 | Relative Equilibria in the Four-Vortex Problem with Two Pairs of Equal Vorticities | J. Nonlinear Sci. 24 (arXiv:1208.4204) | https://arxiv.org/abs/1208.4204 | 2026-10-03 | abstract | N = 4 (identical case: 3 shapes) |
| S11 | T. Dirksen | 2012 | MSc thesis (DTU; vortex crystals, continuation, stability) | thesis | https://ross.aoe.vt.edu/papers/dirksen-2012-thesis.pdf | 2026-10-03 | text extraction, figures unreadable | numerical N = 5 RE figures; Campbell-Ziff catalogue description |
| S12 | T. Dirksen, H. Aref | 2011 | Close pairs of relative equilibria for identical point vortices | Phys. Fluids 23, 051706 | https://vtechworks.lib.vt.edu/handle/10919/24393 | 2026-10-03 | search snippet | cited by S2 for "related five-vortex configurations and their stability" (not read) |
| S13 | H. Aref, P. K. Newton, M. A. Stremler, T. Tokieda, D. L. Vainchtein | 2003 | Vortex crystals | Adv. Appl. Mech. 39, 1-79 | (IDEALS copy returned HTML) | 2026-10-03 | blocked / not read | expected to contain N = 5 table with stability (UNVERIFIED_FROM_MEMORY) |
| S14 | L. G. Kurakin, V. I. Yudovich | 2002 | The stability of stationary rotation of a regular vortex polygon | Chaos 12, 574-595 | — | — | via S1 only | pentagon nonlinearly stable |
| S15 | H. E. Cabral, D. S. Schmidt | 2000 | Stability of relative equilibria in the problem of N+1 vortices | SIAM J. Math. Anal. 31, 231-250 | — | — | via S1 only | centred square stable (per S1) |

Blocked or not retrieved: polsys.lip6.fr (503), IDEALS "Vortex crystals" PDF (HTML instead of PDF), Semantic Scholar
(429 after first calls), OpenAlex citing-works list (empty response). Campbell-Ziff 1978 LANL catalogue not searched
for a copy.

**Openness label: `PRIOR_ART_COLLISION`** for the classification (N = 5, and N = 6, 7 by Faugère-Svartz).
Stability: pentagon and centred square published (S14, S15 via S1); stability of collinear, E-, E+ is most likely in
the numerical catalogues (S12, S13, Campbell-Ziff), not verified here. A rigorous statement "exactly the pentagon
and the centred square are stable" was not found in print as of 2026-10-03, but it follows from S2 + S4 plus a Hessian
sign check at five explicit algebraic points (float pilot in §3), so its residual novelty is negligible.

## 3. Feasibility pilot (float only, not a result)

`work/A0_pilot_stability/pilot_stability_float.py` (output `pilot_output.txt`, < 1 s): Newton-polishes Wang's five
configurations (normalisation $\sum_{j\ne i}1/(z_i-z_j)=2\bar z_i$, $\sum|z_i|^2=5$), computes the Hessian of
$\log\Delta_5-2\sum|z_i|^2$ restricted to the 6-dimensional shape tangent space (orthogonal to translations, scaling
and rotation), and the eigenvalues of the linearised flow. Checked 5 configurations.

| shape | $\Delta_5$ (Wang, exact/decimal) | $-\log\Delta_5=4\pi W/\Gamma^2$ at $I=5$ | Morse index of W (pilot) | max Re(lin. eig) (pilot) |
|---|---|---|---|---|
| regular pentagon | 3125 | -8.04719 | 0 (shape-Hessian eigs -6,-6,-4,-4,-2,-2) | 0 |
| centred square | 5^10/2^12 = 2384.18579 | -7.77661 | 0 (smallest |eig| 0.4223, double) | 0 |
| E- (one real point + 2 conjugate pairs, $H_-\approx0.0683951289$) | 2347.83817 | -7.76125 | 1 | 2.40 |
| E+ ($H_+\approx1.2141127776$) | 801.55958 | -6.68656 | 2 | 8.27 |
| collinear (roots 0, ±sqrt((5±sqrt10)/4)) | 84375/1024 = 82.39746 | -4.41155 | 3 | 15.49 |

Angular velocity for every N = 5 identical relative equilibrium: $\omega=5\Gamma/(\pi I)$ (derived, §1). The pilot
agrees with Kim's conjecture: exactly the pentagon and the centred square are (nondegenerate) minima.

## 4. Scores (0-5)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 0-1 | S2 (2026-09-30) and S3 (2012) already give the exact classification; only the stability corollary is unwritten. |
| Significance | 1 | Answers a remark posed in S1, but as a corollary of S2 + S4. |
| Agent comparative advantage | 1 | Exact algebra already done in 6.4 s by S2's script; CAP adds nothing. |
| Verification strength | 5 | Exact/ball checks at five algebraic points are trivial. |
| Compute feasibility | 5 | Seconds. |
| Data accessibility | 5 | None needed. |
| Time to first falsifiable result | 5 | Done (pilot). |
| Path to minimum publishable unit | 1 | At most a short note/comment; likely not accepted alone. |
| Prior-art saturation risk | 0 | Two independent exact classifications plus numerical catalogues. |
| Venue fit | 1 | Comment-level only. |
| Reproducibility | 5 | Scripts run in seconds. |
| Human-expert dependency | 4 | Low. |

## 5. Decision (recommendation to orchestrator)

**STOP** (recommend PARK or KILL; orchestrator decides). Optional zero-cost closure before parking: certify the five
Morse indices in arb ball arithmetic (one finding, label CERTIFIED_COROLLARY or similar), noting that, with S2 and S4,
it settles Kim's Remark 1.5 in the affirmative. N = 6, 7 extensions: Faugère-Svartz already solved the systems
(S3), so the same collision applies unless their real-solution counts turn out to be unpublished (not checked: site
down).
