# The last die in finite coupon collection

The finite coupon collection problem of [Brody, Diwan, Hellerstein and Lidbetter, Sections 5 and 6](https://arxiv.org/abs/2609.36508v1) asks for a fixed order of independent dice. Each die is rolled at most once. Pay for rolls until all $d$ colors have appeared or every die has been rolled. Their Theorem 7 gives an $O(\log d)$ approximation for unit costs, and Section 6 asks about computational hardness. The same section observes that with $d$ dice and $d$ colors, computing the probability of seeing every color is a permanent calculation. In that example every permutation costs $d$. The issue for **choosing an order** is how to make the last die reveal a hard comparison.

**Additional result.** Computing any optimal permutation for finite coupon collection is $\#\mathrm P$-hard under polynomial-time Turing reductions, even with $d+1$ unit-cost dice on $d$ colors, strictly positive rational probabilities and the number of colors part of the input. Even returning the last die of an optimal order suffices. For each fixed $d$, there is a deterministic polynomial-time approximation scheme with arbitrary positive rational costs.

The hardness is for exact optimization. With just $d+1$ dice, every order gives a factor of at most $1+1/d$. Also, the stopping rule here continues even when collecting all colors has become impossible.

## A comparison between two permanents

With $d+1$ dice an order has expected cost $d+1$ minus the probability of seeing all colors in its first $d$ rolls. Thus only the omitted die matters.

Start with a binary $m\times m$ matrix. Its permanent counts perfect matchings in the associated bipartite graph, a [classical counting problem](https://doi.org/10.1016/0304-3975%2879%2990044-6). If there is no perfect matching return zero. Otherwise permute rows to put one matching on the diagonal. Both steps use polynomial-time bipartite matching. Start at the identity matrix and change one column at a time to its given value. Every intermediate permanent is an integer between one and $m!$. Suppose the current permanent $P$ is known and the next is $Q$. We show how the last-die oracle decides whether $Q>k$ for any integer $0\le k<m!$. This computes each new permanent by binary search.

Write the $m-1$ unchanged columns followed by the old and new column as an $m\times(m+1)$ array. Name the last two columns $a,b$ in that order. Deleting $a$ gives the matrix with permanent $Q$, up to column order. Deleting $b$ gives the one with permanent $P$. Take $m$ independent dice with probabilities obtained by normalizing each row of the array by its sum. Write $L$ for the product of the row sums. Then the probability these dice show all columns except $a$, exactly once each, is $Q/L$. The analogous probability for $b$ is $P/L$.

Add three more colors with one deterministic die each. Now $d=m+4$. Finally add two candidate dice $R,S$. Set
$$
 M=2m!+1,\qquad \xi=\frac{1}{8M^2 L}.
$$
Die $R$ shows $a$ with probability $\alpha=2P\xi$, and $S$ shows $b$ with probability $\beta=(2k+1)\xi$. Each spreads its remaining probability equally among the three extra colors.

- If $S$ is last, the chance of finishing after $d$ rolls is $u=\alpha Q/L$.
- If $R$ is last, that chance is $v=\beta P/L$.

Therefore $u>v$ precisely when $Q>k$, and $|u-v|\ge \xi/L$ by integrality. Set $W=\max(u,v)\ge\xi/L$.

Putting an original row die last requires **both** candidates to hit their designated columns to cover the $m+1$ column colors. The chance of finishing early is at most $\alpha\beta\le M^2\xi^2=\xi/(8L)$. Putting a deterministic die last requires one candidate to show that extra color and the other to hit its column. The chance is
$$
 \frac{(1-\beta)u+(1-\alpha)v}{3}\le \frac{2W}{3}.
$$
Thus there is a unique best last die with advantage at least $\xi/(3L)$ over each competitor.

Mix every die independently with the uniform distribution on all colors, using mixture weight $\gamma=\xi/(12dL)$. This gives strictly positive probabilities. For any fixed last die the chance of covering all colors by roll $d$ changes by at most $d\gamma$, by coupling the original and perturbed dice. Twice this change is smaller than the advantage. The oracle therefore still returns $S$ when $Q>k$ and $R$ otherwise.

The binary lengths of $m!$ and $L\le(m+1)^m$ are polynomial. The probabilities and the number of queries are polynomial in input size as well. Starting at permanent one and iterating computes any binary permanent by a polynomial number of calls to an exact ordering oracle. This proves the stated Turing hardness. It does not rely on the oracle reporting a score or resolving a tie in a specified way.

## Fixed numbers of colors

Use the [short-window construction](SCHEME.md), with one leaf per die. A leaf has one option for each possible first date of rolling, including unused. Impose the final all-dice requirement in the last window. Price classes and the exchange argument are unnecessary here. Each leaf has at most $K+1$ options, and the true reference prefixes are among the combined choices before trimming.

At a date summarize a subtree by the set of colors already seen and a bit saying whether every die in it has been rolled. Combine children by union and logical AND. The leaves use the actual probabilities if rolled, or the empty set and an unset bit otherwise. The number of states is at most $2^{d+1}$. Their probabilities combine by sums of nonnegative products using independence. The unfinished event at the root consists of states missing a color with the bit unset. It decreases under inclusion of tested sets.

For fixed $d$, retain all these probabilities in the same multiplicative bins as in the short-window proof, and use the same integer cost coordinates. The relative errors multiply along subtrees and contribute at most a factor of $1+\delta$ at the root, also after summing over unfinished states. The number of coordinates per date is constant. Probability denominators can be cleared by a product of all input denominators. The cost and shifting bounds from the scheme apply unchanged, proving the positive result. $\square$

## If collection can stop on impossibility

Section 6 of the cited paper also asks about a variant that stops as soon as completing the collection is impossible. With a fixed number of colors the same scheme handles this stopping rule, including inputs with zero probabilities. Keep the observed subset of colors and a family of subsets describing the possible unions from **all** the unrolled dice in the subtree. An unrolled leaf contributes its possible singleton outcomes to the family. A rolled leaf contributes the family consisting only of the empty set. Combine families by forming all unions of one member from each child. The number of states including the observed set is at most $2^{d+2^d}$. A root state is unfinished when the observed set lacks a color and some member of the family can complete it. Once no completion is possible, disclosing another outcome cannot restore that possibility. Thus the unfinished event again decreases under inclusion. All probability merges are sums of nonnegative products. This is an extension of the approximation argument only. The permanent comparison above concerns the original stopping convention.

The [state check](scripts/early_stop.py) exhausts the nonempty support patterns of four three-color dice and compares this recursion with enumeration of the entire outcome space. The [record](evidence/early_stop.json) also counts differences between the two stopping events.

## Exact checks on small instances

The [checker](scripts/coupon_check.py) constructs each comparison using integer probability grids. For every possible last die, a dynamic program counts the mass of paths visiting distinct colors. It solves the ordering step without access to the next matrix's permanent. The program then verifies every recovered permanent independently by summing over all permutations of the matrix columns.

The [record](evidence/coupon_check.json) covers every binary matrix of size at most three with ones on the diagonal and ten larger cases of sizes four and five. Across the 79 matrices and 246 column replacements, the checker makes 844 last-die queries and considers 7,185 choices of last die. Every comparison has the required strict advantage both before and after adding uniform noise. The smallest case also enumerates all 18,750 color strings across the choices of last die. Reproduce these results with

~~~sh
python3 -B scripts/coupon_check.py
~~~
