# PS-L048 lead record

Verbatim copy of the raw lead (publication_scout/raw_leads.json, lead_id PS-L048; scout S5-06, tier C):

```json
{
 "scout_id": "S5-06",
 "title": "Klarner's constant (polyomino growth): push the rigorous upper bound 4.5238 down (true value about 4.06)",
 "field": "Computational physics (rigorous numerics) / lattice animals",
 "subfield": "Polyomino growth constant; Klarner–Rivest twig method; convolution recurrences",
 "tier": "C",
 "question": "Lower the rigorous upper bound on Klarner's constant lambda (growth rate of polyominoes), currently 4.5238 (Bui 2025/2026, improving Barequet–Shalah's 4.5252), towards the estimated 4.06, by combining Bui's convolution-recurrence framework with deeper Klarner–Rivest-type local-neighbourhood enumeration.",
 "sources": [
  {
   "authors": "Vuong Bui",
   "year": 2025,
   "title": "A convolutional approach to bounding the number of polyominoes",
   "venue": "arXiv preprint (v2 May 2026)",
   "url": "https://arxiv.org/abs/2511.00461",
   "doi_or_arxiv": "arXiv:2511.00461",
   "accessed": "2026-09-27",
   "inspection": "abstract",
   "peer_reviewed": false,
   "relevance": "Current upper bound 4.5238 via a one-page recurrence system."
  },
  {
   "authors": "Vuong Bui",
   "year": 2024,
   "title": "Bounding Klarner's constant from above using a simple recurrence",
   "venue": "arXiv preprint",
   "url": "https://arxiv.org/abs/2412.20143",
   "doi_or_arxiv": "arXiv:2412.20143",
   "accessed": "2026-09-27",
   "inspection": "abstract",
   "peer_reviewed": false,
   "relevance": "Earlier 2+2*sqrt(2) < 4.83 bound; shows Bui's program is active."
  },
  {
   "authors": "G. Barequet, G. Shalah",
   "year": 2019,
   "title": "Improved Upper Bounds on the Growth Constants of Polyominoes and Polycubes",
   "venue": "LATIN 2020 / arXiv:1906.11447",
   "url": "https://arxiv.org/abs/1906.11447",
   "doi_or_arxiv": "arXiv:1906.11447",
   "accessed": "2026-09-27",
   "inspection": "snippet",
   "peer_reviewed": true,
   "relevance": "Previous bound 4.5252 (first improvement in almost 50 years), via massive computation extending Klarner–Rivest."
  }
 ],
 "strongest_known_result": "Lower bound about 4.0025 (Barequet–Rote–Shalah 2016; UNVERIFIED_FROM_MEMORY value) and upper bound 4.5238 (Bui); numerical estimate about 4.06.",
 "why_maybe_unresolved": "Upper bound gap ~0.46 is huge relative to the lower-bound gap; Bui's abstract stresses the method replaces 'trillions of configurations' with a concise system, suggesting room when combined with more computation.",
 "minimal_publishable_improvement": "A certified upper bound below about 4.50 (clearly beyond Bui) with an exactly checkable certificate (root of an explicit generating-function inequality).",
 "public_data_or_benchmarks": "Polyomino counts (OEIS A001168, Jensen's enumeration to n = 56+; UNVERIFIED_FROM_MEMORY) for sanity checks.",
 "independent_verification_possible": "Yes: bounds reduce to the radius of convergence of an explicit rational/algebraic generating function; checkable with exact arithmetic.",
 "required_tools": "Enumeration of local neighbourhoods/twigs (C/Rust), generating-function manipulation (sympy/flint), certified root isolation.",
 "compute_scale": "Barequet–Shalah needed very large computations; Bui's approach is light. Days on 4 CPUs for a combined approach (uncertain).",
 "literature_saturation": "Medium: long-studied constant; recent concentrated activity by Bui and Barequet–Shalah.",
 "competition_2024_2026": "High: Bui posted two papers (Dec 2024, Nov 2025, revised May 2026) on exactly this bound.",
 "likely_publication_type": "Journal/conference (Electron. J. Combin., European J. Combin., LATIN/ANALCO).",
 "reasons_to_reject_quickly": "Active single-author program likely to continue; improvements are incremental; method novelty needed.",
 "initial_status": "LEAD",
 "in_existing_repos": false,
 "scout_confidence_open": "high",
 "scout_promise": 2,
 "quotes": [
  "Bui 2024 abstract (as rendered): Klarner's constant \"is at most 2+2√2<4.83\".",
  "Bui 2025 abstract (as rendered): \"lower bounds for the growth rate λ of polyominoes...are already close to the empirically estimated value 4.06\"; the approach replaces \"trillions of configurations with a concise one-page system of recurrences\".",
  "Search snippet (Barequet–Shalah): \"we prove that λ₂ ≤ 4.5252. This is the first improvement of the upper bound on λ₂ in almost half a century.\""
 ],
 "_file": "scout_tierC_sciences.jsonl",
 "lead_id": "PS-L048"
}
```

## Comparative advantage (§5), written 2026-10-04 after the pilot

Levers 2 and 3 ("blocked by tedium or scale", "the computation stopped early") plus lever 1 ("verification is cheap").
Bui's convolution systems (S1) are proved for all n by short hand arguments, but the dominating "hat" sequences are
started from n = 1 only, so they over-count from n = 7 on (ratio hat/exact = 1.15-1.23 at n = 14, see
work/A1_initial_terms/hat_vs_exact_n14.out). Replacing the first N terms by exact occurrence counts of Bui's 19
neighbourhood types -- a plain enumeration job a coding agent does in minutes -- keeps the induction valid and lowers
the growth threshold of the system (float: 4.5235 -> 4.5096 at N = 14). The result is still a rational certificate
checkable in seconds, now together with a short table of exact counts. The counts can be pushed much further
(transfer-matrix counting with a marked local pattern, as in Jensen's polyomino enumeration) and the method composes
with any larger neighbourhood system Bui or others write down. What an agent cannot easily supply is the
hand-derivation of new, richer neighbourhood inequalities (each one needs a human-checkable decomposition argument).
Competition is HIGH: Bui's v1 abstract announces computational extensions of exactly this framework.
