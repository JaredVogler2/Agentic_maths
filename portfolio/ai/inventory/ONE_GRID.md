# The complete information and exposure frontier at lead one

Use [the stationary balance polygon](FEEDBACK.md) with $L=1$ and any integer grid size $g$. We can list every vertex without a linear program. Put $a=\alpha$, $t=1-a$, and write $m=\mathbb E w$ for mean stock **in ticks**. See the [independent policy evaluations](FEEDBACK_TESTS.md). The coordinates of (F1) are $(c,z)$ where $c=\Pr(w>0)$ and $z=(1+a)m/g$. In the formulas below one may work equivalently with $(c,m)$.

**Proposition 27b.** For $g\ge2$ there are exactly $2g$ vertices. The first two in boundary order are
$$
 (c,m)=(0,0),\qquad (c,m)=\left(\frac1{1+a},\frac1{1+a}\right).
$$
They use zero ordering and a constant position of one tick respectively. For $k=1,\ldots,g-1$, append two vertices, called $A_k$ then $B_k$. In either rule the order when $w=g$ is zero. For $1\le w<g$ order $\max(1,k+1-w)$ ticks. At $w=0$ order $k$ under $A_k$ or $k+1$ under $B_k$. To compute the coordinates put
$$
 n=g-k,\quad S_n=\sum_{i=0}^{n-1}t^i,\quad E_n=a t^{n-1},\quad
 R_n=S_n-E_n,\qquad
 Z=\begin{cases}
 1+tE_n & A_k,\\
 1-aE_n & B_k .
 \end{cases}
$$
The pair is
$$
 c=1-\frac{tE_n}{Z},\qquad
 m=1+\frac{k-1}{1+a}+\frac{tR_n}{Z}.
 \tag{U1}
$$
The maximum observation rate occurs at $A_1$ and the final vertex $B_{g-1}$ has unit normalized exposure. For $g=1$ there is only the segment between the two initial points.

## 1. Supporting directions

The stationary condition gives $\mathbb E q=a m$ for an order of $q$ ticks. We have
$$
 m/g\le c\le m,\qquad m\le g/(1+a),\qquad c\le t+a^2m .
$$
Indeed a zero order followed by the current unit demand creates zero stock on the next date, so $1-c\ge a\Pr(q=0)\ge a(1-\mathbb E q)$. This last bound is exact for $A_1$, whose orders are zero or one and positive when empty.

These inequalities suffice for all linear objectives except those with both coefficients positive. If the coefficient of $c$ is nonpositive, use $c\ge m/g$ to see that either zero ordering or the full unit position is optimal. If the objective is $c+\gamma m$ with $\gamma\le-1$, zero ordering is optimal. For $-1\le\gamma\le-a^2$, the maximum is attained where $m=t+a^2m$, at the one-tick policy. For $-a^2\le\gamma\le0$, $A_1$ is optimal by interpolating its optimality at the two endpoints, using (F2) at zero. We now treat the remaining directions.

## 2. Positive prices on exposure

Let $\gamma>0$ and put $D=\gamma/(1+a)$. We maximize $c+\gamma m$ using the Bellman operator
$$
 \mathcal T h(w)=\mathbf1_{\{w>0\}}+\gamma w+
   \max_{0\le q\le g-w}\{a h(q)+t h(w+q)\}
$$
over integer $q$. For a proposed rule $A_k$ or $B_k$ set
$$
 b=(R_n\gamma-E_n)/Z .
$$
Use a potential with $h(0)=0$ and consecutive differences $d_i=h(i)-h(i-1)$ given by
$$
 \begin{aligned}
 d_1&=1+\gamma+
 \begin{cases}t b&A_k,\\-a b&B_k,\end{cases}\\
 d_i&=D\qquad (2\le i\le k),\\
 d_g&=\gamma-a d_1,\\
 d_i&=\gamma+t d_{i+1}\qquad(k+1\le i<g).
 \end{aligned}
 \tag{U2}
$$
In particular $d_{k+1}=\gamma S_n-E_n d_1=b$.

**Price intervals.** For $A_k$ use the range $-aD/t\le b\le0$, dropping the lower bound when $k=1$. For $B_k$ use $0\le b\le D$. These ranges cover all $\gamma>0$ in the listed order, with nonempty interiors. To verify this, $R_n>0$ and the two expressions for $b$ change sign at the common positive price $E_n/R_n$. On the $B_k$ branch the slope of $b-D$ is positive for $n\ge2$, since
$$
 (1+a)R_n-(1-aE_n)=(1+a)S_n-1-E_n>0.
$$
For $n=1$ this slope is zero, so $B_{g-1}$ continues indefinitely. For $n\ge2$ when $b=D$ the recursion gives $d_{k+2}=(D-\gamma)/t=-aD/t$ and $d_1=1+D$. Thus the same potential is exactly the initial choice for $A_{k+1}$. The function $b+aD/t$ on that new branch is strictly increasing. This proves the interval description.

**Maximizers.** The differences in (U2) are nonincreasing. Indeed $d_1\ge D$ by the price bounds. For $A_1$, even without the lower bound on $b$, $d_1$ starts positive at price zero and increases with slope greater than one. Also $b\le D$ and the sequence starting at $d_{k+1}$ decreases by backward recursion from $d_g<\gamma/a$.

At $w=0$ the best order maximizes $h$, so the claimed orders follow from the sign of $b$. At positive $w$ the increment of the objective when moving from order $j-1$ to $j$ equals $a d_j+t d_{w+j}$. This is nonincreasing in $j$. For $w<k$ the increment at the proposed order $q=k+1-w$ is $aD+t b\ge0$. For $k\le w<g$ the increment at $q=1$ is at least
$$
 a d_1+t d_g=a^2d_1+t\gamma>0.
$$
The next increment after the proposed order, when feasible, is at most
$$
 aD+t d_{k+2}=aD+b-\gamma=b-D\le0.
$$
When $k=g-1$ this next increment is never needed. Thus the policy attains the maximum.

With those actions inserted, the consecutive differences of $\mathcal T h$ are exactly (U2). For example, for $2\le i\le k$ they equal $\gamma-a d_{k+2-i}=D$, since $w+q$ stays fixed there. It follows that
$$
 \mathcal T h-h=\mathcal T h(0)
      =1+\gamma+(k-1)D+t b .
$$
By stationary balance this constant bounds the objective for every feasible pair, and the chosen rule attains it. Its intercept and slope in $\gamma$ give (U1).

At an interior price of each listed interval the maximizing action in each state is unique. From every state $g$ consecutive zeros bring the process to $g$, so each rule has just one recurrent class. Adjacent rules $A_k,B_k$ differ at state zero, visited with positive probability. Adjacent rules $B_k,A_{k+1}$ for $k<g-1$ differ at state one, visited with positive probability under $B_k$ since a unit demand at stock $k+1<g$ leads to one tick. The exposed pairs of adjacent rules are therefore distinct. Since they maximize successive linear functions of the form $c+\gamma m$, their stocks are strictly increasing along this sequence. The initial two points are separately exposed by the negative-price arguments. Every linear objective has a listed maximizer, so their convex hull is the full polygon. $\square$

## 3. A sharp constant in the spare capacity requirement

The additive lower constant in (F8) cannot be increased at lead one uniformly over the grid and reading probability. Take $k=1$ and let $g\to\infty$. Then $n=g-1$ and $A_1$ has $1-c=a t^n/(1+a t^n)$. By (U1)
$$
 g(1-z)=g-(1+a)m=n-\frac1a+O_a(t^n).
$$
At the required rate $c$ the lower bound in (F8) is
$$
 \frac{\log(a/(1-c))}{|\log t|}-\frac1a
   =n-\frac1a+O_a(t^n).
$$
Thus this feasible point approaches the lower bound to within a vanishing number of ticks.
