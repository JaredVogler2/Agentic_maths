# A different audit of the binary training curves

This note reconstructs the curves in [Theorem 20](SAMPLE.md) from an inverse stock recursion. The exact slope result below also identifies the full price interval over which each displayed target is optimal. All settings retain the one-period lead and real orders. The fitted probability is $s$, the deployment probability is $r$, and $t=1-s$, $w=1-r$.

## Exact kinks including the full target

Let $A_j=\sum_{i=0}^j s^i$ and $U_j=(1+t s^j)/A_j$ for $j\ge0$ and $0<s<1$. This includes $U_0=2-s$. For each $0<r<1$ put
$$
 B=\sum_{i<j}w^i A_i,\quad C=1+rt\sum_{i<j}(ws)^i,\quad
 \delta=U_j-U .
$$
Then in a two-sided neighborhood of $U_j$, the stationary clipped stock mean under fitted recursion at true probability $r$ is exactly
$$
 M(U)=\frac{w^j+rUB-\{r w^{2j} A_j/(1+rt(ws)^j)\}\delta^+}{C}. \tag{A}
$$
In particular $M'_+(U_j)=rB/C$ and $M'_-(U_j)=r[B+w^{2j}A_j/(1+rt(ws)^j)]/C$. Set $r=s$ in these slopes and $z=(1+p)s$. The full closed price interval of optimality for $U_j$ is specified by
$$
 zM'_+(U_j)\le 1\le zM'_-(U_j),
$$
with the natural interpretation for $j=0$. The optimizer is unique at strict inequalities and belongs to a nontrivial interval at equality. This follows by target convexity and (A). These intervals do not claim to cover every price.

**Proof.** Take stationary clipped stock $Y$ and let $I$ count preceding consecutive zeros since the last unit. The event $I=i$ has probability $r w^i$. The clipped stock $Y_*$ just before that unit has the stationary law even conditional on this event. At $i<j$ clipping after the unit and zeros is absent, since $U_j A_{j-1}<1$. Here $U_j A_{j-1}=1-s^{2j}/A_j$ for $j\ge1$. For $i>j$ the last $j+1$ zeros alone force saturation because $U_j A_j>1$ and $U_j>t$. Both inequalities remain strict in a neighborhood of $U_j$.

For $I=j$ the shortfall from one is
$$
 (1-Y)=(A_j\delta-ts^j(1-Y_*))^+ .
$$
When $\delta\le0$ this vanishes. For small $\delta>0$, it vanishes whenever the earlier age $I_*$ is below $j$ by the fixed gap above. For $I_*\ge j$ it is strictly positive because $1-Y_*\le A_j\delta$ there and $ts^j<1$. These arguments include $j=0$ with no lower ages. Consequently
$$
 H=\mathbb E[(1-Y)\mathbf 1_{\{I\ge j\}}]
  =r w^j(A_j\delta^+ w^j-ts^j H).
$$
Substituting the solution into
$$
 M=w^j-H+r\sum_{i<j} w^i (U A_i-ts^i M)
$$
gives (A).

## Inverse computation at the kink

For $X$ the untruncated stationary stock, let $e=\mathbb E(X-1)^+$ and $F(u)=\mathbb E(Y-u)^+$. Then $\mathbb E X=U+(s-r)M$ and $e=U-(1-s+r)M$. For $u\in[0,1]$, conditioning on $X'=U+(s-D)Y$ gives
$$
 F(u)+e=
 \begin{cases}
 ws F((u-U)/s), &u\ge U,\\
 \mathbb E X-u+rt F((U-u)/t), &u\le U.
 \end{cases}
$$
At $U=U_j$, start at $u_0=1$ and use the upper line $j$ times. This gives $u_j=U_j-t$, so the next argument on the lower line is one again. Since $F(1)=0$, writing $\lambda=ws$ and $B_k=\sum_{i=0}^k\lambda^i$ with $B_{-1}=0$ yields
$$
 B_j e=\lambda^j(\mathbb E X-U_j+t),\quad
 M(U_j)=\frac{B_j U_j-\lambda^j t}{B_j-(s-r)B_{j-1}}.            \tag{B}
$$
The denominator is positive on $0\le r\le1$ since $s<1$. Formula (B) was used to rebuild every curve in the accompanying script. The number of distinct roots is checked by Sturm sequences on rational polynomials, independent of Descartes signs. All arithmetic uses fractions and integers.

The [cross-check](scripts/sample_cross.py) independently gives the same 24 rational cost values for the two midpoint prices and six deployment probabilities. It also tests the four price endpoints. For $G=R_5-R_4$, multiply by the product of the denominators in (B) across all fitted probabilities, and divide out $rw^3$ exactly. This gives a polynomial affine in $p$. The Sturm checks at the endpoints find the claimed number of distinct roots in the full interval and one in each stated bracket, with no zeros of the derivative anywhere in the brackets. Therefore the endpoint polynomials have identical strict signs outside the brackets and identical strict derivative signs within each bracket. Affine interpolation in $p$ proves the same statements throughout both price bands. For the low-price margins the same method gives no zeros of the cleared $ (20G-R_4)/r$ over either stated closed interval at either endpoint price. All four values on the left endpoints are strictly positive. See [record](evidence/sample_cross.json).
