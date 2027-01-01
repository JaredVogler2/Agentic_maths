# The sharp coefficient for a list of possible linkages

[Theorem D](QUOTAS.md) gives the exact worst-case cost for a specified matching spectrum and the order of the cost at a specified total $S$. Here we identify the leading constant. The reciprocals of the integer increments matter even asymptotically.

A list has $h$ entries. A pure entry specifies one hidden linkage. A mixed entry specifies a distribution over linkages. After seeing the price one chooses an entry. If it is mixed, the linkage is then drawn and revealed before optimizing the gate. Thus a mixed entry has value $\mathbb E_\pi D_w(\eta)$. The list uses the smallest entry value at each price. Its regret is the maximum of this value minus $D^-(\eta)$ over the price interval. Let $W_h(S)$ and $\bar W_h(S)$ be the largest possible minimum regret for pure and mixed lists respectively among the matroid panels in [Theorem A](QUOTAS.md) with total increment $S$.

### A finite constant within one unit of the pure answer

For $h\ge1$ set

$$
\Gamma_h=\min_{2\le b_1<\cdots<b_h}
\left\{\frac{b_1}{b_1-1}+\sum_{i=1}^{h-1}
\frac{4b_i b_{i+1}}{b_{i+1}-b_i}+b_h\right\}.
\tag{6}
$$

All $b_i$ are integers. The minimum exists since the expression dominates $b_h$. For example $\Gamma_1=4$, $\Gamma_2=20$ at $(2,6)$, $\Gamma_3=53$ at $(2,3,9)$ and $\Gamma_4=101$ at $(2,3,5,15)$.

**Theorem E.** For every $h\ge1$ and integer $S\ge0$,

$$
\frac{S}{\Gamma_h}-1\ \le\ \bar W_h(S)\ \le\
\frac{S}{\Gamma_h},
\qquad
\bar W_h(S)\ \le\ W_h(S)\ \le\ \bar W_h(S)+1 .
\tag{7}
$$

For each fixed $h$, equality $\bar W_h(S)=S/\Gamma_h$ occurs at infinitely many positive integer totals. The examples need only two burdens and independent cell quotas.

**Proof.** Subtract the baseline $d$. Represent an increment $a$ by a horizontal interval of length $a$ with height $1/a$. Concatenate intervals in order of nondecreasing $a$ to give a nonincreasing step function $x$ on $[0,S]$. Write

$$
f(\eta)=D^-(\eta)-d=\int_0^S\min(x(t),\eta)\,dt,\qquad
L_z(\eta)=\eta z+\int_z^S x(t)\,dt,\quad 0\le z\le S .
$$

At each cumulative increment $z=C_j$ the line $L_z$ is exactly $\ell_j-d$ from Theorem D. Interpolation in $z$ between consecutive cumulative increments is linear. It corresponds to randomizing between the two completions extending the associated matchings, giving an expected value bounded above by this line after subtracting $d$. Conversely in the sharp example of Theorem B, each pure completion is bounded below by one of these lines. Because $L_z(\eta)$ is convex in $z$, any mix of such completions is bounded below by the line at the mean $z$. Consequently the worst mixed-list problem at each spectrum is exactly the problem of choosing $h$ arbitrary positions $z$ to approximate $f$ from above by the lower envelope of their lines.

For increasing choices $z_1,\ldots,z_h$, discarding duplicates, the two endpoint errors are

$$
\int_0^{z_1}(1-x),\qquad \int_{z_h}^S x .
$$

The interior errors to check are the switch errors, given on $I=[z_i,z_{i+1}]$ by

$$
E(I)=\frac12\int_I|x(t)-\bar x_I|\,dt
\le\frac{|I|}{4}\big(\sup_I x-\inf_I x\big),
\tag{8}
$$

where $\bar x_I$ is the mean. Extremes here ignore individual endpoints. The switch is at $\eta=\bar x_I$ since this equates the two lines. These switches occur in decreasing order, and the error is convex between them, just as in (D3). The integral in (8) is half the absolute deviation since the positive and negative deviations have equal integrals. The bound follows by comparison to the standard deviation.

**Upper bound.** If $S>0$, put $e=S/\Gamma_h$. Choose $z_1$ as far right as possible with first endpoint error at most $e$. Successively choose $z_{i+1}$ as far right as possible with switch error at most $e$. The errors are continuous in the moving endpoint, with zero switch error on a zero-width interval. Reaching $S$ early finishes the construction. Otherwise the first endpoint and all $h-1$ switches have error exactly $e$.

Suppose the final endpoint error exceeds $e$. Let $u_i=x(z_i+)$ be the height immediately to the right. Then $1>u_1>\cdots>u_h>0$, since a positive error requires a genuine decrease on every switch interval, and the initial interval has positive error. Every $u_i$ is a reciprocal $1/b_i$. The initial width is at least $e/(1-u_1)$, the switch intervals have widths at least $4e/(u_i-u_{i+1})$ by (8), and the final width is greater than $e/u_h$. Summing gives

$$
S>e\left(\frac{1}{1-u_1}+
\sum_{i=1}^{h-1}\frac4{u_i-u_{i+1}}+\frac1{u_h}\right)
\ge e\Gamma_h=S ,
$$

a contradiction. The case $S=0$ is immediate.

Rounding each arbitrary $z$ left to the preceding cumulative increment increases its line by at most one everywhere. Indeed inside an interval of length $a$ the increase is at most the width times $1/a$. Applying this to an optimal mixed envelope at each spectrum and using the sharp construction for that spectrum proves the last inequality of (7).

**Lower bound.** Take a minimizer in (6) and set $u_i=1/b_i$. Use $h+1$ test prices $t_0=1$, $t_h=0$, and $t_i=(u_i+u_{i+1})/2$ for $0<i<h$. Assign total width at height $u_i$ at least

$$
e\,w_i,\qquad w_i=\frac1{t_{i-1}-u_i}+\frac1{u_i-t_i}.
\tag{9}
$$

Then $\sum_i w_i=\Gamma_h$. A single line cannot have error strictly less than $e$ at two different test prices. Indeed pick a height $u_i$ strictly between the two prices. If the line includes width $y$ of this height in its initial segment $[0,z]$, the higher price costs at least $y(t_{i-1}-u_i)$ in error. The lower price costs at least $(e w_i-y)(u_i-t_i)$ when this is positive. Both being less than $e$ would contradict (9). Thus $h$ lines require regret at least $e$.

Choose any positive rational $e$ clearing all the denominators so $e w_i$ is an integer multiple of $b_i$ for every $i$. Repeating such choices gives infinitely many totals $S=e\Gamma_h$. For arbitrary $S>\Gamma_h$, put $e=S/\Gamma_h-1$ and round each width up to a multiple of $b_i$. This adds less than $\sum_i b_i\le\Gamma_h$, by (6). Fill the leftover integer total with unit increments. The height argument still applies. Smaller $S$ already has a nonpositive lower bound in (7). $\square$

### The asymptotic coefficient retains an integer effect

**Theorem F.** With
$$
A=\sum_{j=1}^\infty \frac1{\sqrt{j(j+1)(2j+1)}},
$$
we have
$$
\lim_{h\to\infty}\frac{\Gamma_h}{h^3}=\frac4{3A^2}.
$$

In particular, whenever $h\to\infty$ and $S/h^3\to\infty$, both $\bar W_h(S)$ and $W_h(S)$ are asymptotic to $(3A^2/4) S/h^3$, where $3A^2/4$ is about $1.48424$. This joint limit concerns a growing-error regime. The zero-error boundary and small absolute errors are addressed in Theorem D.

**Proof.** We first solve a continuous allocation problem whose allowed densities still form the discrete set $\{0,1,1/2,1/3,\ldots\}$. For a measurable density $v(t)$ on $[0,\infty)$ with values in this set and integral one, the minimum of

$$
\int_0^\infty 4t^2v(t)^2\,dt
$$

is $c=4/(3A^2)$. To see this let $y_0=0$ and
$y_j=A^{-1}\sqrt{j(j+1)/(2j+1)}$. Use $v=1/j$ on $[y_{j-1},y_j)$. At each $t$ this minimizes $4t^2v^2-4v/A^2$ over the discrete choices. Adjacent values tie at $y_j$, the thresholds increase, and zero is the limit of the remaining choices. The integral and cost are

$$
\sum_{j\ge1}\frac{y_j-y_{j-1}}j
=\sum_{j\ge1}\frac{y_j}{j(j+1)}=1,
\qquad
\frac43\sum_{j\ge1}\frac{y_j^3-y_{j-1}^3}{j^2}
=\frac43\sum_{j\ge1}\frac{y_j^3(2j+1)}{j^2(j+1)^2}
=\frac4{3A^2}.
$$

The summation boundary terms vanish since $y_j=O(\sqrt j)$. Integrating the pointwise minimum and using the common integral proves optimality. Rescaling the horizontal axis shows that prescribed integral $m>0$ has minimum $cm^3$.

For an integer step from $a$ to $b>a$, use constant density $1/(b-a)$ on $[a,b]$. Its integral is one, and

$$
\int_a^b\frac{4t^2}{(b-a)^2}\,dt
=\frac{4ab}{b-a}+\frac43(b-a).
\tag{10}
$$

For the lower limit take a minimizing sequence in (6) at each $h$. Consecutive integers starting at 2 give $\Gamma_h=O(h^3)$, and $\sum_i b_i\le\Gamma_h$. Discard the last $\lceil\sqrt h\rceil$ heights and put $k=h-\lceil\sqrt h\rceil$. Then $b_k=O(h^{5/2})$ by monotonicity. The density from the first $k-1$ steps, zero elsewhere, has integral $k-1$. By (10),

$$
\Gamma_h\ge c(k-1)^3-\frac43(b_k-b_1)=c h^3-o(h^3).
$$

For the upper limit truncate the minimizing density at $y_J$ for any fixed $J$. Its mass $m_J$ increases to one. Starting at 2 choose $h-1$ integer steps, using length $j$ a number of times within one of

$$
(h-1)\frac{y_j-y_{j-1}}{j m_J},\quad 1\le j\le J,
$$

in increasing order of length. The counts can be rounded to sum to $h-1$ since their unrounded sum is that integer. Divide the horizontal coordinate by $h-1$. Each of the finitely many intervals of density $1/j$ now has limiting length $(y_j-y_{j-1})/m_J$. The endpoint costs and the total correction in (10) are $O_J(h)$. Thus the limsup of $\Gamma_h/h^3$ is at most the cost of the truncated density divided by $m_J^3$. Sending $J$ to infinity gives $c$. $\square$

## Exact checks and interpretation

Run from the study directory with standard Python 3.10 or later, without optimization.

    python -B scripts/lists.py

The [script](scripts/lists.py) computes (6) for $h=1,\ldots,16$. To see why the integer search is finite, fix a prefix ending at $b_k=a$. The remaining reciprocal gaps including the final gap down to zero sum to $1/a$. Cauchy–Schwarz bounds the remaining cost from below by $(2(h-k)+1)^2a$. This disposes of large next integers using any feasible upper bound. For the final step from $a$ to $b$ its cost including the endpoint is $5a+4a^2/(b-a)+(b-a)$, minimized at $b=3a$.

The script also enumerates all potentially improving tuples through $h=3$, checks the implied one-unit bound on the small pure-envelope data, and checks 32 examples attaining the mixed coefficient using exact rational line intersections and separated prices. For instance when $h=2$ the repeated spectrum has four copies of 2 and two copies of 6. Its total is 20 and two mixed choices still require regret one. The [record](evidence/lists.json) gives the knots and equality scales. An integer square-root calculation for 100,000 terms with integral tail bounds puts $3A^2/4$ between 1.4842426 and 1.4842428.

These constants concern the greatest possible regret over panels with the same increment budget. They are not lower bounds on every panel. See the [prior-work discussion](QUOTAS.md) for the distinction from general min–max–min optimization and selected sets of alternatives.
