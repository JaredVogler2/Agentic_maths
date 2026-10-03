# PS-L022 openness / statement-fidelity audit (2026-10-03)

Scope: obtain legal access to S1 (B. Kim, Queueing Syst. 100 (2022) 209-211) and S4 (Kim-Kim-Kim, ORL 41 (2013)
454-456), recover the wording of the 2022 open problem, and run the §12 novelty steps for M = 3 and M = 4.
Author of this audit: PS-L022 literature sub-agent (Claude). All accesses on 2026-10-03. No copyrighted full text
was downloaded or stored; only metadata, abstracts and search-engine snippets are quoted below.

**Verdict: OPEN_CONFIRMED_AS_OF_20261003** - at *snippet* level for S1 (full text still unread), with a
statement-fidelity finding that changes how F03/F04 must be framed (section 3). No PRIOR_ART_COLLISION found.

## 1. Access attempts for S1 and S4 (what is blocked)

| route | S1 (doi:10.1007/s11134-022-09779-2) | S4 (doi:10.1016/j.orl.2013.05.007, PII S0167637713000655) |
|---|---|---|
| Publisher | link.springer.com: subscription ("USD 39.95 for PDF"); landing page via WebFetch shows metadata, no abstract; curl gets a JS "Client Challenge" | ScienceDirect abs page: HTTP 403 (tried PII S0167637713000758, a wrong guess, and the Crossref PII S0167637713000655) |
| OA status | Unpaywall: is_oa false, oa_status "closed", no repository copy; OpenAlex W4225777148: closed, any_repository_has_fulltext false; Semantic Scholar: CLOSED, abstract elided by publisher | OpenAlex W2093669613: closed; Semantic Scholar: CLOSED, abstract and references elided; Elsevier abstract API (no key): openaccess "0" |
| Author / institution repository | Korea Univ. ScholarWorks item 0d1f1510-...: "[No abstract available]", Document Type "Editorial Material", no file attached | Korea Univ. ScholarWorks handle 2021.sw.korea/102318: abstract only, no file; pure.uos.ac.kr (Univ. of Seoul Pure): abstract + keywords only |
| RePEc / IDEAS | ideas.repec.org/a/spr/queues/v100y2022i3d10.1007_s11134-022-09779-2.html: "No abstract is available for this item." | - |
| ProQuest openview efe4f6649914c0839ac0aab3955c2544 | metadata only, no preview text | - |
| Google Scholar | **snippets readable** (cluster 14001910529257353619, 8 versions, none flagged [PDF]; versions: Springer, EBSCO x2, EconPapers, ACM DL, ProQuest, Korea Univ. Pure, IDEAS) | snippets readable (cluster 12365400184295609056), little content beyond the abstract |
| Author homepage | none found for Bara Kim (search returned only a 2016 TU/e visitor page, irrelevant) | same |

Blocked: full text of both S1 and S4. No legal open copy exists per Unpaywall/OpenAlex/Semantic Scholar/Scholar.

## 2. S1 wording recovered from Google Scholar snippets (inspection level: snippet)

Method: Google Scholar queries of the form `"Monotonicity of the mean queue size" "<phrase>"` return a
query-dependent excerpt of the indexed full text. Each excerpt below was returned by Scholar and transcribed by the
WebFetch summariser (a small model) - so a transcription error is possible; LaTeX shown as returned. "..." / "…"
are Scholar's own elisions. These are short quotations for identification, not a copy of the paper.

Q1 (setting) "We consider a queueing system where jobs of K classes are served according to a discriminatory
processor sharing (DPS) discipline. Under the DPS discipline with the weights gj, j= 1,..., K, all jobs present in
the system are served simultaneously as follows. If there are ni class i jobs, i= 1,..., K in the system, then each
class i job receives a fraction gi∑ K j= 1 nj gj of the processor capacity. Note that if all gi are equal, then the
DPS discipline is the same as the egalitarian processor sharing (PS) discipline."

Q2 (model) "Class i jobs arrive according to a Poisson process with intensity \(\lambda _i\) and have exponentially
distributed required service times with mean \(\frac{1}{\mu _i}\), \(i=1,\ldots ,K\)."  Also: "We assume the
stability condition \(\sum ^K_{i=1}\frac{\…".

Q3 (property (1), Kim-Kim 2006 = [4]) "It is intuitive that the mean number of jobs in the system becomes smaller if
larger weights are given to the classes with smaller mean service times. Consistent with this intuition, …";
"… [1] showed, under a certain condition, that the mean number of jobs in the system is smaller under DPS than under
PS, when the DPS gives preferential treatments to the classes with …"; "… treatments to the classes with small mean
service times. That is, …"; "where \(N_i^{DPS(\mathbf{g})}\) is the number of class i jobs … ^{PS}\) is the number
of class i jobs at the steady state under …"; "Then, property (1) was completely proved by Kim and Kim [4]."
([1] = Avrachenkov-Ayesta-Brown-Nunez-Queija 2005 per the Crossref reference list.)

Q4 (the comparison set-up preceding Conjecture 1) "We compare the mean queue sizes of two DPS systems with different
weight vectors \(\mathbf{g}=(g_1,\ldots ,g_K)\) and \(\mathbf{g}'=(g_1',\ldots ,g_K')\). Suppose \(\mu _1\ge \mu
_2\ge …"; "Suppose \(\mu _1\ge \mu _2\ge \cdots \ge \mu _K\). Then, note that if \(\frac{g_1}{g_1'}\ge
\frac{g_2}{g_2'}\cdots \ge \frac{g_K}{g_K'}\), then larger weights are given to the classes with smaller mean
service times".

Q5 (Conjecture 1 attribution and status) "By generalizing property (1), Kim and Kim [4] made the following
conjecture, which remains …"; "Note that Conjecture 1 holds for \(K=2\) since (3) is true for \(K=2\). However,
Conjecture 1 is still open".

Q6 (why hard) "If we solve the system of linear equations, we may obtain an explicit expression for
\(\sum ^K_…"; "… [2] or (9) of Kim and Kim [3]. If we solve the system of linear equations, we may obtain an …";
"However, the expression is very complicated even for \(K=3\). It seems to be hard to prove Conjecture 1 by using
this approach, even for \(K=3\)." ([2] = FMI 1980, [3] = Kim-Kim 2004 Perf. Eval.)

Q7 (VAB conjecture, inequality (3)) "[6] made a conjecture that giving relatively more weight to classes with high
\(c_i \mu _i\) will decrease the mean holding cost. That is, if \(c_1 \mu _1\ge c_2\mu _2\ge \cdots \ge c_K\mu …";
"That is, if \(c_1 \mu _1\ge c_2\mu _2\ge \cdots \ge c_K\mu _K\) and \(\frac{g_1}{g_1'}\ge \frac{…";
"where \(N_i^{DPS(\mathbf{g})}(t)\) and \(N_i^{DPS(\mathbf{g}')}(t)\) are the number of class i jobs at time t under
the DPS discipline with weight vectors \(\mathbf{g}=(g_1,\ldots ,g_K)\)"; "Note that this conjecture is stronger
than Conjecture 1 since \(\mathbb {E}\big [N_i^{DPS(\mathbf{g})}(t)\big ]\) and \( \mathbb {E}\big
[N_i^{DPS(\mathbf{g}')}(t) \big ]\) converge to \(\…". ([6] = Verloop-Ayesta-Borst 2010.) Also: "When \(c_i\) is
the holding cost rate of a class i job, \(i=1,\ldots ,K\), the \(c\mu \)-rule, which gives priority to the class
with the highest \(c_i\mu _i\), minimizes the mean holding cost …".

Q8 (GPS) "Similar conjectures were made for the monotonicity of the mean queue size in GPS systems. The same
inequality as (3) for GPS disciplines instead of DPS disciplines was also suggested by Verloop et al. [6]. As for DPS
disciplines, the GPS counterpart of (3) is true for \(K=2\); see Proposition 6.1 of Verloop et al. [6]. However, there
is a counterexample showing that the GPS counterpart of (3) is not true in general for \(K\ge 3\); see Kim …
[et al. [5]]. Also, the GPS counterpart of Conjecture 1 can be given as follows: …" (assembled from three overlapping
snippets; [5] = Kim-Kim-Kim 2013 = S4). "Suppose that jobs are served by the GPS discipline with weights
\(g_1,\ldots ,g_K\). If there …".

Not recovered: the displayed formula of Conjecture 1 itself and of (3), and whether S1 states a separate problem
for the GPS counterpart only. Probes for "g_1\ge g_2", "\ge g_K", "Conjecture 1 If", "restriction",
"assumption", "special case" returned nothing matching or only the generic snippet.

### Reading of S1 (inference from the snippets, not from the full text)
* Conjecture 1 is S1's problem; attributed to Kim-Kim 2006 [4]; steady-state mean queue size (total number,
  c_i = 1, "mean queue size"), exponential service, mu_1 >= ... >= mu_K, weight condition
  g_1/g_1' >= g_2/g_2' >= ... >= g_K/g_K' (Q4), conclusion E[N^{DPS(g)}] <= E[N^{DPS(g')}] (by the title and Q3/Q4).
  The ratio chain is equivalent to g_{i+1}/g_i <= g'_{i+1}/g'_i, i.e. Osipova's condition (4).
* **No snippet shows a requirement that g and g' themselves be non-increasing.** Q4's set-up introduces only
  mu-ordering and the ratio chain, and property (1) is the case g' = (1,...,1), where the ratio chain is exactly
  g_1 >= ... >= g_K; a "generalization" therefore most naturally drops weight ordering. Independent support:
  Verloop-Ayesta-Nunez-Queija 2011 (S10) Remark 7.5 (full text read) describes the Kim-Kim 2006 conjecture as "a
  result similar to Proposition 7.4", and Prop. 7.4 has no weight-ordering hypothesis. So S1's Conjecture 1 is most
  likely the deep_dive's **Variant V2** (unordered weights), which is *stronger* than the frozen statement KK
  (Osipova's Theorem 1 minus (5), ordered weights). UNCONFIRMED until the displayed formula is read.
* Status in 2022: "Conjecture 1 is still open"; holds for K = 2 (via VAB Prop. 6.1); author finds the FMI
  explicit-solution route "very complicated even for K = 3". The GPS counterpart of the holding-cost inequality (3)
  is false for K >= 3 (S4).
* S4's role (inferred from Q7/Q8 + S4 snippets): S4 refutes VAB's conjectures (holding cost c_i, transient E N(t),
  which S1 explicitly calls *stronger* than Conjecture 1) for GPS, K >= 3, and presumably for DPS (S4's title says
  "conjectures on DPS and GPS"). Since S1 (2022, same first author, cites S4) still calls Conjecture 1 open, S4 does
  not refute Conjecture 1. S4 snippets read: "We further define N i π ( ∞ ) , i = 1 , … , K , as random variables
  with corresponding steady-state distributions, … We consider the holding cost, ∑ i = 1 K c i N i π ( t ) , where c i
  is an arbitrary nonnegative cost associated with class i"; "For a given policy π, denote by N_i^π(t) the number of
  class-i jobs in the system at time t..." (paraphrase-level; the summariser could not reproduce it exactly).

## 3. Consequences for PS-L022 findings (fidelity)
* F03 (M = 3) and F04 (M = 4) prove the case where theta = mu*g is non-increasing for both vectors (covers KK with
  ordered weights). If S1's Conjecture 1 is V2 (likely), F03/F04 settle only a **sub-case** of the K = 3 / K = 4
  open conjecture, not the K = 3 case itself. F05 records V2 float evidence for M = 3 (889,756 samples, no
  negative derivative, but margin -> 0.0376 and an inconclusive degenerate drift) - V2 is a real risk area.
* Novelty class (provisional): "new result, special case of a published open question" stands; the title of the
  opportunity should not say "Kim-Kim conjecture for M = 3" without the qualifier "ordered weights (theta ordered)"
  until Conjecture 1's display is read.
* Owner action still needed: read S1 p. 209-210 (3 pages) to (a) confirm the displayed Conjecture 1 and whether
  weights are ordered, (b) check whether S1 lists any partial results (Osipova 2008 is not in its reference list).

## 4. §12 novelty steps for M = 3 and M = 4 (2026-10-03)

| step | searched / read | result |
|---|---|---|
| citers of S1 | Crossref is-referenced-by-count 1; Semantic Scholar: 1 citer; Google Scholar "Cited by 1"; OpenAlex citer query blocked (daily budget exhausted, HTTP 429) | only Fiems-Prabhu 2025 (Perf. Eval., two-class DPS routing equilibria; abstract/snippet) - no resolution |
| citers of S4 | Semantic Scholar: 1 citer (= S1); OpenAlex cited_by_count 1 | none beyond S1 |
| citers of Kim-Kim 2006 (S5) | Semantic Scholar list (14 rows); Google Scholar since 2014 (3 rows) | VAB-Nunez-Queija 2011 OR (Remark 7.5, heavy traffic), Somashekar et al. 2022 MASCOTS / 2023 Perf. Eval. (truncation; cite S5 only for DPS < PS, full text grep of the NSF-PAR/author PDF), Kim-Kim-Luh 2019 AOR (feedback queue), S1, S4 - none proves K >= 3 |
| citers of Osipova 2008 (S2) | Semantic Scholar: 1 citer (Osipova PhD thesis 2009, not retrieved) | nothing new |
| citers of VAB 2010 (S3) | Semantic Scholar does not resolve this DOI; Crossref has no cited-by without membership | gap (blocked) |
| arXiv | API: abs "discriminatory processor sharing" (8 hits, all years, newest 2601.15103 on 5G slicing); abs DPS AND monotone (1 hit = S2); "weighted processor sharing" AND monotonicity (0); "processor sharing" AND "c mu" (0) | nothing on the conjecture |
| HAL | API query "discriminatory processor sharing" (14 records, newest 2025 Fiems-Prabhu) | nothing on the conjecture; HAL file downloads blocked by an Anubis bot wall |
| web search | queries: exact titles of S1/S4; "Kim and Kim" conjecture DPS proved; "Conjecture 1 is still open" DPS; DPS monotone weights three classes proof 2023-2026; VAB conjecture steady state open | nothing resolving Conjecture 1 or KK for K = 3 or 4 |
| Google Scholar | "discriminatory processor sharing" monotonicity weights conjecture since 2022 (1 result = S1) | nothing new |
| Ayesta-group papers (author PDFs on irit.fr) | 2011-DPS_HT.pdf (full text grep + §7.2 read), tompecs2015.pdf (§4.3 read), 2011-PER.pdf (grep) | heavy-traffic monotonicity only (Prop. 7.4) and monotonicity of an *approximation*; no exact K >= 3 result |

No published or preprinted proof of the K = 3 or K = 4 case (ordered or unordered weights) was found.
Limitations: OpenAlex citation queries blocked today; HAL and ScienceDirect full texts blocked; Google Scholar
coverage of snippets is partial and passes through an automatic summariser.

## 5. Source register (new or updated; numbering continues SOURCES.md)

| # | authors, year, title, venue, DOI | URL(s) | accessed | inspection level | relevance |
|---|---|---|---|---|---|
| S1 (upd.) | B. Kim, 2022, "Monotonicity of the mean queue size in DPS systems", Queueing Syst. 100(3-4) 209-211, doi:10.1007/s11134-022-09779-2 | link.springer.com/article/10.1007/s11134-022-09779-2; scholar.google.com cluster 14001910529257353619; scholar.korea.ac.kr/item/0d1f1510-3962-4bee-815d-0eb3aa78f31b; ideas.repec.org (above); proquest openview efe4f6649914c0839ac0aab3955c2544 | 2026-10-03 | **snippet** (Google Scholar excerpts, section 2) + metadata; full text NOT read | Poses Conjecture 1, "still open" (2022); likely unordered-weight form |
| S4 (upd.) | B. Kim, J. Kim, J. Kim, 2013, "Counterexamples to conjectures on discriminatory processor sharing and generalized processor sharing systems", Oper. Res. Lett. 41(5) 454-456, doi:10.1016/j.orl.2013.05.007 (PII S0167637713000655) | pure.uos.ac.kr/en/publications/counterexamples-to-conjectures-on-discriminatory-processor-sharin/; scholar.korea.ac.kr/handle/2021.sw.korea/102318?mode=full; scholar.google.com cluster 12365400184295609056 | 2026-10-03 | abstract + snippet | Refutes VAB conjectures (holding-cost, transient; GPS for K >= 3); per S1 does not refute Conjecture 1. Crossref refs: Altman et al. 2006 survey, AABN 2005, Kim-Kim 2006, Parekh-Gallager 1993, van Uitert thesis 2003, VAB 2010 |
| S9 | M. Boon, O. Boxma, S. Foss, 2022, "Editorial introduction to '100 views on queues'", Queueing Syst. 100 167-168, doi:10.1007/s11134-022-09846-8 | link.springer.com/article/10.1007/s11134-022-09846-8 (bronze OA per Unpaywall) | 2026-10-03 | full text (via WebFetch summary; no mention of Kim/DPS) | Confirms format (100 short open-problem notes); no follow-up/solutions listed |
| S10 | I.M. Verloop, U. Ayesta, R. Nunez-Queija, 2011, "Heavy-traffic analysis of a multiple-phase network with discriminatory processor sharing", Oper. Res. 59(3) 648-660, doi:10.1287/opre.1110.0914 | www.irit.fr/~Urtzi.Ayesta/argi/2011-DPS_HT.pdf (author version) | 2026-10-03 | full text (grep; §7.2 Prop. 7.4 and Remarks 7.5 read) | Heavy-traffic limit: weighted holding cost stochastically monotone in the weight-ratio order, no weight ordering needed. Verbatim: "Remark 7.5 In Kim and Kim (2006) it was conjectured that, in the case of exponentially distributed service requirements, a result similar to Proposition 7.4 holds outside heavy traffic, see also (Verloop et al. 2009, Section 6.1)." Also: "Although the monotonicity of the weight structure in Proposition 7.4 is only proved in the heavy-traffic limit, it is actually a good rule of thumb for systems operating close to saturation as well." |
| S11 | D. Fiems, B.J. Prabhu, 2025, "User equilibria in heterogeneous discriminatory processor sharing queues", Perform. Eval. 170, 102510, doi:10.1016/j.peva.2025.102510; conference version "Strategic Routing in Heterogeneous Discriminatory Processor Sharing Queues" (NetGCooP 2024, HAL hal-05333786) | netgcoop2024.univ-avignon.fr/wp-content/uploads/sites/27/2024/09/16.pdf (conference PDF, grep: no "Kim"/"conjecture"); HAL hal-05333820 (blocked) | 2026-10-03 | abstract (journal) + full-text grep (conference version) | Only citer of S1; two-class equilibria; no bearing on K >= 3 |
| S12 | G. Somashekar, M. Delasay, A. Gandhi, 2022/2023, "Truncating multi-dimensional Markov chains with accuracy guarantee" (MASCOTS 2022, doi:10.1109/MASCOTS56607.2022.00024) and "Efficient and accurate Lyapunov function-based truncation technique ..." (Perform. Eval. 162 (2023) 102356, doi:10.1016/j.peva.2023.102356; authors per Crossref) | par.nsf.gov/servlets/purl/10419970; you.stonybrook.edu/mohammaddelasay/files/2023/03/Truncating_Multi-Dimensional_Markov_Chains_With_Accuracy_Guarantee.pdf | 2026-10-03 | full text grep (MASCOTS version); Perf. Eval. version metadata | Cite Kim-Kim 2006 only for "DPS outperforms PS"; irrelevant to the conjecture |
| S13 | A. Izagirre, U. Ayesta, I.M. Verloop, "Sojourn time approximations for a discriminatory-processor-sharing queue" (author PDF file named tompecs2015; venue/year from file name only, UNVERIFIED; HAL hal-01089833 dated 2016-03) | www.irit.fr/~Urtzi.Ayesta/argi/tompecs2015.pdf | 2026-10-03 | full text grep (§4.3) | Monotonicity in weights of an *approximation* only |
| S14 | U. Ayesta, A. Izagirre, I.M. Verloop, 2011, "Heavy-traffic analysis of the discriminatory random-order-of-service discipline", PER | www.irit.fr/~Urtzi.Ayesta/argi/2011-PER.pdf | 2026-10-03 | full text grep | no relevant statement |
| S15 | arXiv 1704.01722 (multiclass PS vs random order; Ayesta et al.), arXiv 1308.3756 (DPS stationary probabilities asymptotics) | arxiv.org/pdf/1704.01722, arxiv.org/pdf/1308.3756 | 2026-10-03 | full text grep | no mention of the conjecture |
| S16 | N. Osipova, 2009, PhD thesis "Improving resource sharing in computer networks with stochastic scheduling" (Jyväskylä / Nice) | mathgenealogy.org id 145510 | 2026-10-03 | metadata | not retrieved; predates S1/S4; low risk |

## 6. Caveats
* All S1 wording is snippet-level and passed through an automatic summariser; it must be re-checked against the
  printed note before any manuscript quotes it.
* The agent writing this audit is from the same model family as the agents that produced F03-F06; agreement between
  them is correlated evidence.
* One metadata request in this session (Unpaywall for S1) was sent with the account email as the required `email`
  parameter; later Unpaywall calls used a placeholder address. No other personal data was sent.
