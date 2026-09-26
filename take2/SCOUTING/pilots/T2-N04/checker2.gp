\\ checker2.gp -- independent (n,r)-arc checker in PG(2,q), q prime (PARI/GP; shares no code with pg2.py).
\\ Usage: define q and P (a vector of integer triples), then call arccheck(q,P).
\\ Returns [n, max points on a line, number of lines enumerated, spectrum vector t_0..t_{q+1}].
\\ Lines are enumerated here from scratch as all normalised triples [a,b,c] (first nonzero coordinate 1),
\\ and incidence is tested as a*x+b*y+c*z == 0 mod q. Points are normalised the same way; duplicates -> error.
arccheck(q, P) =
{
  my(n = #P, N, mx = 0, nl = 0, spec = vector(q + 2), c, k);
  if (!isprime(q), error("q must be prime"));
  N = vector(n, i, my(v = Mod(P[i], q), j = 1); while (j <= 3 && v[j] == 0, j++);
             if (j > 3, error("zero point")); lift(v / v[j]));
  if (#Set(N) != n, error("duplicate points"));
  forvec(L = vector(3, i, [0, q - 1]),
    k = 1; while (k <= 3 && L[k] == 0, k++);
    if (k <= 3 && L[k] == 1,
      nl++;
      c = sum(i = 1, n, (L[1]*N[i][1] + L[2]*N[i][2] + L[3]*N[i][3]) % q == 0);
      spec[c + 1]++; mx = max(mx, c)));
  if (nl != q^2 + q + 1, error("wrong number of lines"));
  [n, mx, nl, spec];
}
