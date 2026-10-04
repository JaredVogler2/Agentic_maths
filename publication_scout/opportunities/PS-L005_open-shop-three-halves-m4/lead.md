# PS-L005 lead record

From `publication_scout/raw_leads.json` (lead_id PS-L005, scout_id O-05, scout accessed 2026-09-27):

- **Title:** Open shop: prove C* ≤ (3/2) max(Lmax, pmax) for O4‖Cmax (or find the exact worst ratio for m = 4)
- **Field:** Scheduling / open shop, worst-case ratios. Tier A, scout promise 3, literature saturation "low",
  competition 2024–2026 "low".
- **Question:** Open problem 10 (Woeginger 2018; 11.5 in Elements of Scheduling): every instance of Om‖Cmax satisfies
  C* ≤ 3/2 β*, β* = max(Lmax, pmax). Proven for m = 3 with the sharper 4/3 (Sevastyanov–Tchernykh 1998, 200 h computer
  case enumeration). Open for m ≥ 4.
- **Quote (re-checked 2026-10-04 against the STACS PDF, sha256 e5bfe40d…0bd07):** "Open problem 10. Prove that any
  instance of Om‖Cmax satisfies C*max ≤ 3β*/2."
- **Minimal publishable improvement (scout):** exact worst-case ratio for O4 restricted to small n (certified), or a
  computer-assisted proof for m = 4.
- **Reasons to reject quickly (scout):** a full proof for m = 4 likely needs a structural reduction beyond reach;
  small-n results alone may be judged minor.

## Comparative advantage (§5)
The m = 3 case was settled by a 200-hour 1998 computer enumeration that Woeginger judged not to extend to m ≥ 4
(levers 2 and 3: blocked by scale, last computational attack predates modern CP-SAT/MIP). An agent can (i) search
for O4 instances with C*/β* above the best known 4/3, where every candidate is certified in milliseconds by an exact
optimality proof plus a definition-level schedule check (lever 1: discovery expensive, verification cheap), and
(ii) compute exact discretised extremal values M(4, B) = max{C* : integer data, β* = B} by exhaustive enumeration
after elementary reductions (monotonicity, job merging, job addition), each instance certified by a checked
schedule. What an agent cannot easily do is the actual proof of C* ≤ 3β*/2 for m = 4: the 1998 method needed a
problem-specific reduction to finitely many configurations for real-valued data, and nothing in the present
pilot supplies such a reduction for m = 4. So the agent advantage is real for the lower-bound side (finding a
better instance would be a clean, checkable signal) and weak for the upper-bound side.
