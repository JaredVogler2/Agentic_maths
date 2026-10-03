# PS-L022 deep dive: Kim-Kim monotonicity conjecture for M/M/1 DPS

Written 2026-10-03. Sections 1-2 were written before any computation (brief §8.1, novelty before compute).
Sources are listed with inspection levels in `literature/SOURCES.md` (S1-S8).

## 1. Frozen statement

**Model.** One server of unit capacity, M job classes. Class k arrives as a Poisson process of rate lambda_k and
needs an exponential amount of work with mean 1/mu_k; rho = sum_k lambda_k/mu_k < 1. Under DPS with weight vector
g = (g_1, ..., g_M), g_k > 0, each class-k job present is served at rate g_k / sum_j g_j N_j (S2 §1, S3 eq. (15)).
Only the ratios of the weights matter.

**Performance measure.** T^DPS(g) = sum_k (lambda_k/lambda) T_k(g), the arrival-rate-weighted mean sojourn time
(S2 §2), where T_k solves the Fayolle-Mitrani-Iasnogorodski (FMI 1980) linear system, quoted from S2 eq. (1):

    T_k (1 - sum_j lambda_j g_j/(mu_j g_j + mu_k g_k)) - sum_j lambda_j g_j T_j/(mu_j g_j + mu_k g_k) = 1/mu_k.

By Little's law E[N](g) = sum_k lambda_k T_k(g) = lambda T^DPS(g), so for fixed (lambda, mu) "mean sojourn time"
(S2) and "mean queue size = mean number in system" (title of S1) define the same order.

**Conjecture KK (primary, frozen from S2 Theorem 1 minus its restriction (5)).** Quote (S2, p. 5): "Let the job
size distribution for every class be exponential with mean mu_i [sic; S2 §2 defines the mean as 1/mu_k], i = 1, ...,
M and we enumerate them in the following way mu_1 >= mu_2 >= ... >= mu_M. Let us consider two different weight
policies for the DPS system, which we denote as alpha and beta. Let alpha, beta in G, or alpha_1 >= alpha_2 >= ... >=
alpha_M, beta_1 >= beta_2 >= ... >= beta_M. The expected sojourn time of the DPS policies with weight vectors alpha
and beta satisfies T^DPS(alpha) <= T^DPS(beta), (3) if the weights alpha and beta are such that: alpha_{i+1}/alpha_i
<= beta_{i+1}/beta_i, i = 1, ..., M - 1, (4) and the following restriction is satisfied: mu_{j+1}/mu_j <= 1 - rho
(5)". S2 (Introduction) attributes the unrestricted statement to Kim and Kim [10] = Kim-Kim, IEEE Commun. Lett. 10
(2006) 558-560 (S5): "Also in [10] the authors formulate a conjecture about the monotonicity of the expected sojourn
time of the DPS policy." Conjecture KK = Theorem 1 of S2 with restriction (5) deleted, for every M >= 2, every
lambda > 0, every mu ordered as above with rho < 1.

**Equivalent local form (used for the search, proved equivalent in `work/A0_reformulation.md`).** Put
x_i = log(g_{i+1}/g_i) <= 0. The admissible set is the box x in (-inf, 0]^{M-1} and condition (4) is x^alpha <=
x^beta coordinatewise, so KK holds iff F(x) := E[N] is non-decreasing in each x_i separately on the box. Moving x_i
alone means multiplying the weights of the "slow block" {i+1, ..., M} by a common factor.

**Variant V2 (secondary, not the frozen claim).** The same order (4) without requiring alpha, beta non-increasing;
this is the steady-state, c = 1 specialisation of Verloop-Ayesta-Borst Conjecture 6.2 (S3), whose full (holding cost
c, transient, all t) form was disproved by Kim-Kim-Kim 2013 (S4). A V2 violation with unordered weights says nothing
about KK.

**Ambiguities, recorded.**
1. The 2022 open-problem note S1 (the most authoritative statement) could not be read: Springer returns a bot
   challenge, the note is closed access and has no abstract. Its precise wording (ordered weights or not; mean number
   vs mean sojourn time; general M) is therefore OPENNESS_UNCONFIRMED at full-text level. Its title says "mean queue
   size", its reference list (via Crossref) contains FMI 1980, Kim-Kim 2004/2006, Kim-Kim-Kim 2013, VAB 2010 and
   Avrachenkov et al. 2005, and not Osipova 2008.
2. Mean sojourn time vs mean number: equivalent only for the arrival-rate-weighted mean (Little); the unweighted
   sum_k T_k is a different functional and is not the conjecture.
3. Ordered vs unordered weights: KK (S2) requires both vectors non-increasing; VAB 6.2 (S3) does not. Both tested.
4. M = 2 versus general M: KK is stated for general M. For M = 2 it is a published theorem (S3 Prop. 6.1 eq. (19),
   K = 2, c = 1: monotone in phi_1 over the whole range, transient and hence steady state).
5. S2's theorem statement says "exponential with mean mu_i"; its §2 defines the mean as 1/mu_k, and the ordering
   mu_1 >= ... >= mu_M "closer to the c mu rule" only makes sense for rates. We read mu as rates.
6. Inequality is non-strict; equality holds e.g. when all mu_k are equal (E[N] = rho/(1 - rho) for every g).

**What counts as a result.** (a) A counterexample: rational (lambda, mu, alpha, beta) satisfying every hypothesis of
KK with E[N](alpha) > E[N](beta), certified in exact rational arithmetic from the FMI system, with the FMI system
itself independently validated (CTMC). (b) Otherwise: a VERIFIED_FINITE_RESULT on an explicitly stated rational grid,
plus whatever structural insight emerges (e.g. new sufficient conditions, light/heavy-traffic or near-equal-mu
limits). A grid check is not a proof.

## 2. Prior-art audit (§12) and openness gate

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Kleinrock 1967 (DPS); FMI 1980 J. ACM 27 (metadata; system quoted via S2 full text); Kim-Kim 2004 Perf. Eval. 58 (metadata) | FMI linear system is the exact tool; no monotonicity claim there |
| strongest current work | yes | S2 Osipova 2008 (full text, 2026-10-03); S3 VAB 2010 (full text of §6, 2026-10-03); Verloop PhD thesis 2009, CWI ir.cwi.nl/pub/14577 (full text grep + §7.5 read) | KK proved under mu_{j+1}/mu_j <= 1 - rho (S2); M = 2 proved (S3 Prop. 6.1); heavy-traffic limit monotone (sentence read in the Verloop thesis §7.5, which cites its own Prop. 2.6.4; Prop. 2.6.4 itself not read) |
| papers citing the strongest work | partial | Semantic Scholar citations of S1 (1 citing paper: Fiems-Prabhu 2025, Perf. Eval. 170, 102510; HAL copy behind a bot wall, not read); OpenAlex daily budget exhausted on this IP (blocked); S2 citations not retrievable today | no resolution found among visible citers; Fiems-Prabhu 2025 is about routing equilibria in two-class DPS (abstract via search snippet) |
| exact equations / distinctive numbers searched | yes | WebSearch on the conjecture wording, "mean queue size" + DPS + weights; arXiv API title/abstract searches "discriminatory processor sharing" (8 hits, newest 2026-01 on 5G slicing) | nothing resolves KK |
| equivalent formulations / older terminology | yes | "priority processor sharing", "weighted processor sharing", "c mu rule DPS weights", GPS analogue (S3, S4) | GPS analogue = part of VAB 6.2 (disproved in general, S4) |
| recent preprints (last 24 months) | yes | arXiv API (2024-2026), Crossref bibliographic search "discriminatory processor sharing" from 2021 (60 rows read) | DPS work since 2023: Fiems (2023 LNCS, revenue management), Fiems-Prabhu (2025 LNCS and Perf. Eval., equilibria); nothing on KK |
| theses / dissertations | partial | Verloop 2009 thesis (full text grep; Conjecture 7.5.2 = VAB 6.2); Osipova 2009 PhD (Jyvaskyla / Nice) not retrieved | Verloop thesis records heavy-traffic validity of the DPS conjecture |
| code and data repositories | yes | WebSearch, arXiv | no code for KK found |
| author pages / errata | partial | Korea Univ. repository records of S1 and S4 (abstract / "no abstract") | S1's reference list mis-states the DOI of Kim-Kim 2006 (cosmetic) |
| negative results that could rule out the idea | partial | S4 abstract only (ScienceDirect 403) | S4 disproves VAB 6.2; which hypothesis its counterexamples violate is not visible. Since S1 (2022, same first author) is titled as a monotonicity question about DPS mean queue size, S4 presumably does not refute KK itself, but this is inference, not reading |
| source that poses the question verbatim | partial | S2 quotes above (full text); S1 blocked | verbatim statement taken from S2; S1 wording unknown |
| competition (date checked 2026-10-03) | yes | arXiv, Crossref 2021-2026, WebSearch; not on any AI-targeted list (not Erdos, not formal-conjectures) | low; no AI-assisted preprint found |
| "assume it is already solved": most likely sources read in full | partial | S2 full, S3 §6 full, Verloop thesis §7.5; S1 and S4 (most likely loci of a resolution) blocked | no resolution visible in what could be read |

Openness label: `OPENNESS_UNCONFIRMED` at the level of the 2022 statement (S1 unread), with KK itself confirmed
unresolved in every source that could be read as of 2026-10-03. The pilot below is justified as a published-claim
check (§5 lever 4): any exact counterexample or verified range is checkable in seconds.

Owner task (at most 10 minutes) if this lead is pursued further: download S1 (doi:10.1007/s11134-022-09779-2, 3
pages) and S4 (doi:10.1016/j.orl.2013.05.007, 3 pages) through an institutional login and drop them (not committed)
or a transcription of the conjecture statements into `HUMAN_INPUT.md`.
