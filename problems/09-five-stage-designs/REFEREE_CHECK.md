# The cost of omitting an optimal observation calendar

[Main manuscript](calendars.pdf) · [Verification guide](CALENDAR_REVIEW.md) · [Standalone check](scripts/referee.py) · [Exact results](results/referee.txt) · [Second calculation](scripts/referee_cross.py)

**28 December 2026 UTC · Mathematical supplement for external review.** The four mixtures in Table 2 of the manuscript uniquely minimize expected size under the null. Here we quantify how much worse a feasible procedure must be if it never selects one of the three optimal calendars. The difference can be as small as **0.000000300179 expected observations**. The distinction is mathematically sharp and may matter very little in practice.

## Statement and witnesses

Keep the manuscript's hypotheses, preassigned dates, one to five looks, terminal-only rejection, and unconditional limits of 0.10 on each error. Decisions may use ordered histories and additional randomization. For a given case write v for the optimal expected size, wᵢ for the optimal probability on its ith calendar, and pᵢ for the probability any other procedure assigns to those same dates, regardless of the decisions it uses. The three pᵢ can sum to less than one. An omitted calendar has pᵢ = 0.

**Proposition.** For each of the four cases, every feasible procedure with null expected size e satisfies all three inequalities

    e ≥ v + δ(1 − pᵢ/wᵢ),      i = 1, 2, 3.

The minimum over all feasible procedures omitting at least one listed calendar is exactly v + δ. Its unique mixture, up to changes on unreachable histories, replaces the indicated row and reweights the three policies. In particular, **every feasible procedure using at most two calendars has e strictly greater than v + δ**. Its exact optimum remains open here.

| Null probability | Cap | Row replaced | New cumulative cutoff/time pairs | δ in expected observations |
|---|---:|---:|---|---:|
| .30 | 68 | 3 | 6/30, 10/40, 14/49, 18/58, 24/67 | 0.000083977972879 |
| .30 | 69 | 2 | 4/22, 8/32, 13/45, 18/57, 24/68 | 0.000152293447830 |
| .50 | 71 | 3 | 16/39, 22/48, 29/58, 35/65, 40/71 | 0.000000300178906 |
| .50 | 72 | 3 | 10/25, 16/35, 24/48, 31/59, 40/71 | 0.000006983260115 |

The numbers in the last column are rounded. For an exact definition, replace the indicated row of Table 2. Use the manuscript's rule for both interim and terminal decisions. Solve for the three weights by requiring total probability one, rejection probability 0.10 under the null and acceptance probability 0.10 under the alternative. Subtract v from the resulting null expected size to get δ. The [exact record](results/referee.txt) gives each fraction. In all four cases the new weights are strictly positive and uniquely determined. The cap 71 replacement, for example, gives weights approximately (0.456163, 0.272407, 0.271431).

Thus every procedure within δ/2 of the optimum assigns each listed calendar at least half of its original probability. The computed δ concerns the objective at **fixed error budgets**. Section 7 of the paper varies the budgets instead.

## Proof by changing the multipliers

For a pure procedure write a = α − 0.10, b = β − 0.10 and

    L(A,B) = e + A a + B b.

Use the original positive multipliers A,B from the manuscript. Each of the three policies has L(A,B) = v and their mixture satisfies Σwⱼ(aⱼ,bⱼ) = (0,0). For a fixed index i choose new multipliers U,V by solving the two equations

    (U − A)aⱼ + (V − B)bⱼ = δ     for j ≠ i.

The other two error vectors are linearly independent since the three error pairs are affinely independent and the zero vector has strictly positive barycentric coordinates. The weighted sum of the changes vanishes. Consequently the ith policy has L(U,V) = v + δ − δ/wᵢ. The checks below establish U,V > 0 and, for every pure procedure,

    L(U,V) ≥ v + δ − (δ/wᵢ) 1{its calendar is i}.                 (1)

Equality holds just on the original three calendars with their original decisions, plus the replacement policy when i is the replaced index. Strict action checks cover all counts at each scheduled time. They imply uniqueness of the optimal decisions on reachable histories for each equality case.

Average (1) over the random seed. The left side is at most e for a feasible procedure. This gives the three inequalities and the lower bound for omission. The displayed replacement construction attains that bound. At equality with pᵢ = 0, positivity of both multipliers forces both errors to equal their limits. Every component of positive weight must attain (1). If i differs from the replaced index, the only remaining candidates are two original policies, whose errors cannot attain both limits. Otherwise exactly the two surviving originals and the replacement are available. Their unique weights are all positive. This proves both uniqueness and the strict two-calendar bound.

## How to check (1)

### A finite search that includes shorter calendars directly

The [standalone program](scripts/referee.py) reads the integer cutoffs and dates of Table 2 directly from [calendars.tex](calendars.tex). The rounded probabilities and errors are used only to check transcription. It imports no project code or saved results. It propagates probability mass forward **one observation at a time** to obtain the witness triples, then solves the two three-by-three systems for w and (A,B,v) over the rationals.

For any multipliers U,V use the manuscript's per-history probabilities W₀(t,j), W₁(t,j). Measure savings against choosing the null immediately. The cost of that hypothetical reference, before centering the error budgets, is V. For an ordered history of j successes in t observations, terminal savings at n and interim savings when s follows t are

    Sₙ(j) = max(0, V W₁(n,j) − U W₀(n,j)),
    Sₜ(j) = max(0, Σₖ binom(s−t,k) Sₛ(j+k) − (s−t) W₀(t,j)).

At the first look t the minimum centered cost is

    V − 0.10(U+V) + t − Σⱼ binom(t,j) Sₜ(j).

The zero choice stops without rejection. The second term of each maximum represents rejection or continued sampling, respectively. Every future ordered history can optimize independently. The saving depends on the past count because each continuation with the same number of successes has the same probability. This establishes the recursion for the full decision class. Each code comparison uses integers after clearing the multipliers' denominators and multiplying by 20 to the power of the cap.

For the original A,B collect calendars whose minimum centered cost is at most v + R. Take R = 1/5 at cap 69 and 1/10 elsewhere. For each terminal date n the program first tests a relaxation that observes all n at sample cost one. Any stopped procedure can be evaluated on the extended observation string and pays for at least one observation. Thus failure of the relaxed test excludes that entire horizon.

Otherwise traverse all increasing prefixes of up to four interim dates. At a prefix of d dates with d ≥ 1, allow the next date to vary with the observed history, with at most 5−d dates left including n. Always allow n as the next date, even when there is room for additional interim looks. Maximizing savings over these choices can only increase savings. Roll this upper bound back through the fixed earlier dates. If the resulting lower bound on cost exceeds v + R, discard the prefix. A prefix ending at t discards exactly binom(n−t−1,k−d) calendars with k interim dates, for d ≤ k ≤ 4. At every surviving prefix, including the empty prefix, evaluate the exact option that goes directly to n. Then recurse on every possible next interim date if space remains.

The accounting totals match binom(M,ℓ) at each length ℓ from one to five. Across the four caps the search covers 52,582,655 calendars, counting repetitions between caps. It keeps 223, 1,360, 121 and 162 respectively. These totals include the three attainments in each original problem. No padding by ignored looks is required.

### Verifying the other calendars without repeating the full search

Each retained calendar is tested directly at each of the three changed pairs U,V. For any calendar outside the retained set every pure procedure has L(A,B) > v + R. Put λ = min(U/A,V/B) > 0 and let m = M when λ ≥ 1 and m = 1 otherwise. The inequalities 1 ≤ e ≤ M and a,b ≥ −0.10 yield

    L(U,V) = λ L(A,B) + (1−λ)e + (U−λA)a + (V−λB)b
           > λ(v+R) + (1−λ)m − 0.10[(U−λA)+(V−λB)].

The final expression is at least v + δ for each tilted pair. The log prints the margin beyond that target. This excludes all remaining calendars strictly. Together the tests establish (1) and its equality cases.

## Reproduction and limits

From this folder with Python 3.10 or later, Bash, GNU diff and assertions enabled, run

```bash
set -euo pipefail
python3 -B scripts/referee.py | diff -u results/referee.txt -
python3 -B scripts/referee_cross.py | diff -u results/referee_cross.txt -
```

The [second calculation](scripts/referee_cross.py) imports only the replacement inputs from the new checker. It uses the [earlier program](scripts/mixture.py) for the original and replacement supports, solves for the changes by a two-by-two determinant formula, and runs the earlier cost recursion from scratch for each of the 12 changed objectives. It uses the manuscript's padding argument for shorter calendars. All [12 equality lists](results/referee_cross.txt) and strict decision tests agreed. A third calculation in the original paper scans all 48,674,094 five-look calendars for the **original** objectives using rounded lower bounds. We also [adapted the scan](scripts/tilt_scan.py) to solve for each multiplier pair directly and pass the same bounded integers to the unpruned search. It retained just the predicted dates across [146,022,282 five-look evaluations](results/tilt_scan.txt). Exact checks establish equality on the surviving dates.

```bash
set -euo pipefail
d=$(mktemp -d)
g++ -O3 -std=c++17 scripts/mixture_scan.cpp -o "$d/scan"
python3 -B scripts/tilt_scan.py "$d/scan" | diff -u results/tilt_scan.txt -
```

These are internal checks with shared assumptions. Independent statistical review and comparison with prior work remain necessary. In particular, tiny positive differences in mean sample size do not support a practical recommendation. The error limits apply after averaging over the initial randomization.
