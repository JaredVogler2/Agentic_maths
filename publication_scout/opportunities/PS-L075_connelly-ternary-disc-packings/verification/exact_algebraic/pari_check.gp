\\ Method B (exact, independent implementation in PARI/GP 2.15): competitor packings of cases 78 and 123.
\\ Field: absolute number field Q(theta) built by rnfequation from Q(s); every quantity is an exact polmod.
\\ The real embedding is tracked by a 600-digit value of theta, re-identified among the real roots of each new
\\ absolute polynomial with a separation check. Before adjoining sqrt(e), nffactor tests whether e is already a square.
\\ Checks: tangencies (polmod == 0 exactly), non-overlap of every pair/translate in a provable range (embedding value
\\ > 1e-300 while numerical error is ~1e-500), PARI minpoly of alpha = (3+3s^2)/|det(u,v)|, and equality with the
\\ Method A minimal polynomial (tower_exact.py, read from results_A_minpolys.gp).
\\ Run: gp -q pari_check.gp
default(realprecision, 600);
default(parisize, 1000000000);
default(parisizemax, 4000000000);
default(nbthreads, 2);

emb(z) = subst(lift(z), y, TH);

\\ adjoin sqrt(e) for a polmod e > 0 (in the embedding); returns the positive root; relifts the global list V
adjoin(e) =
{
  my(E = lift(e), R, al, k, b0, rts, newth, Pn, F, j, d, bb, conv);
  if (emb(e) <= 0, error("sqrt of non-positive"));
  F = nffactor(PP, x^2 - E);
  if (#F[,1] == 2,
     my(c1 = Mod(lift(-polcoeff(F[1,1], 0) / polcoeff(F[1,1], 1)), PP));
     my(c2 = Mod(lift(-polcoeff(F[2,1], 0) / polcoeff(F[2,1], 1)), PP));
     NSQ++;
     return(if (emb(c1) > 0, c1, c2)));
  R = rnfequation(PP, x^2 - E, 1);
  Pn = subst(R[1], x, y); al = subst(lift(R[2]), x, y); k = R[3];
  b0 = sqrt(emb(e));
  newth = b0 + k * TH;
  rts = polrootsreal(Pn);
  d = vector(#rts, i, abs(rts[i] - newth)); j = 1;
  for (i = 2, #rts, if (d[i] < d[j], j = i));
  if (d[j] > 10^(-500), error("embedding not found"));
  for (i = 1, #rts, if (i != j && d[i] < 10^(-100), error("embedding not separated")));
  V = vector(#V, i, Mod(subst(lift(V[i]), y, Mod(al, Pn)), Pn));
  PP = Pn; TH = rts[j]; NEXT++;
  bb = Mod(y, Pn) - k * Mod(al, Pn);
  if (abs(emb(bb) - b0) > 10^(-400), error("root sign"));
  bb;
}

\\ V holds: V[1] = s, then for disc i: V[3i+2], V[3i+3], V[3i+4] = x, y, rho  (i = 0..7)
addpt(px, py, pr) = V = concat(V, [px, py, pr]);
PT(i) = [V[3*i+2], V[3*i+3], V[3*i+4]];
\\ centre of the disc of radius r3 tangent to discs i1, i2, to the left of d1 -> d2 (orientation of lower_bound.sage)
stk(i1, i2, r3) =
{
  my(d1, d2, Dx, Dy, l2, a, b, N, H, W, n0);
  \\ store r3 in V so that it is relifted with everything else
  V = concat(V, [r3]); n0 = #V;
  W = adjoin_H(i1, i2, n0);
  d1 = PT(i1); d2 = PT(i2); r3 = V[n0];
  Dx = d2[1] - d1[1]; Dy = d2[2] - d1[2]; l2 = Dx^2 + Dy^2; a = d1[3] + r3; b = d2[3] + r3;
  N = a^2 + l2 - b^2;
  if ((W^2 - (4*a^2*l2 - N^2)) != 0, error("W"));
  V = V[1..n0-1];
  addpt(d1[1] + (N*Dx - W*Dy) / (2*l2), d1[2] + (N*Dy + W*Dx) / (2*l2), r3);
}
adjoin_H(i1, i2, n0) =
{
  my(d1 = PT(i1), d2 = PT(i2), r3 = V[n0], Dx, Dy, l2, a, b, N);
  Dx = d2[1] - d1[1]; Dy = d2[2] - d1[2]; l2 = Dx^2 + Dy^2; a = d1[3] + r3; b = d2[3] + r3;
  N = a^2 + l2 - b^2;
  adjoin(4*a^2*l2 - N^2);
}

run_case(cs, flow, m, s0, mA) =
{
  my(U, W, D, det, g11, g22, g12, lam, dmax, reach, K, nchk, ncont, npos, mingap, alpha, mp, rts, near, one);
  PP = m; TH = s0; NEXT = 0; NSQ = 0;
  V = [Mod(y, PP)];
  if (flow == "r9-r2",
     addpt(Mod(0, PP), Mod(0, PP), Mod(1, PP)); addpt(1 + V[1], Mod(0, PP), V[1]);
     stk(0, 1, V[1]); stk(2, 1, V[1]); stk(2, 3, Mod(1, PP)); stk(3, 1, Mod(1, PP));
     stk(4, 5, Mod(1, PP)); stk(0, 4, Mod(1, PP));
     U = [PT(6)[1] - PT(0)[1], PT(6)[2] - PT(0)[2]]; W = [PT(7)[1] - PT(5)[1], PT(7)[2] - PT(5)[2]];
  ,
     addpt(Mod(0, PP), Mod(0, PP), Mod(1, PP)); addpt(Mod(2, PP), Mod(0, PP), Mod(1, PP));
     stk(0, 1, Mod(1, PP)); stk(2, 1, V[1]); stk(3, 1, V[1]); stk(3, 4, V[1]);
     stk(5, 4, Mod(1, PP)); stk(3, 5, Mod(1, PP));
     U = [PT(6)[1] - PT(2)[1], PT(6)[2] - PT(2)[2]]; W = [PT(7)[1] - PT(0)[1], PT(7)[2] - PT(0)[2]];
  );
  printf("case %d (%s): absolute field degree %d (%d new square roots adjoined, %d found already in the field)\n", cs, flow, poldegree(PP), NEXT, NSQ);
  D = vector(6, i, PT(i-1));
  det = U[1]*W[2] - U[2]*W[1];
  if (emb(det) < 0, det = -det);
  g11 = emb(U[1]^2 + U[2]^2); g22 = emb(W[1]^2 + W[2]^2); g12 = emb(U[1]*W[1] + U[2]*W[2]);
  lam = min(g11, g22) - abs(g12);
  dmax = 0;
  for (i = 1, 6, for (j = 1, 6, dmax = max(dmax, sqrt(emb((D[i][1]-D[j][1])^2 + (D[i][2]-D[j][2])^2)))));
  reach = dmax + 2; K = floor(sqrt(reach^2 / lam)) + 1;
  nchk = 0; ncont = 0; npos = 0; mingap = 10^9;
  for (i = 1, 6, for (j = 1, 6, for (k = -K, K, for (l = -K, K,
     if (i == j && k == 0 && l == 0, next);
     if ((k^2 + l^2) * lam > reach^2 + 10^(-50), next);
     my(dx = D[j][1] + k*U[1] + l*W[1] - D[i][1], dy = D[j][2] + k*U[2] + l*W[2] - D[i][2]);
     my(g = dx^2 + dy^2 - (D[i][3] + D[j][3])^2);
     nchk++;
     if (g == 0, ncont++,
        my(ge = emb(g)); if (ge <= 10^(-300), error(Str("pair not certified ", [i,j,k,l], " ", ge)));
        npos++; mingap = min(mingap, ge));
  ))));
  printf("  packing: %d ordered (i,j,w) checked (|k|,|l| <= %d), %d exact contacts (polmod == 0) = %d per cell, %d positive (min squared gap %.4e), 0 overlaps\n", nchk, K, ncont, ncont/2, npos, mingap);
  alpha = (3 + 3*V[1]^2) / det;
  mp = charpoly(alpha);   \\ char poly over Q of the field element; if irreducible it is the minimal polynomial
  if (!polisirreducible(mp), mp = minpoly(alpha));
  mp = mp / content(mp); if (pollead(mp) < 0, mp = -mp);
  printf("  alpha = density/pi = %.45g\n", emb(alpha));
  printf("  PARI charpoly/minpoly(alpha): degree %d, polisirreducible %d\n", poldegree(mp), polisirreducible(mp));
  mA = mA / content(mA); if (pollead(mA) < 0, mA = -mA);
  printf("  identical to the Method A minimal polynomial: %d\n", mp == mA);
  rts = polrootsreal(mp); near = 0;
  for (i = 1, #rts, if (abs(rts[i] - emb(alpha)) < 10^(-500), near++));
  printf("  real roots of the minpoly: %d; within 1e-500 of alpha: %d\n", #rts, near);
  printf("  density = pi*alpha = %.40g\n", Pi * emb(alpha));
  printf("  cell area |det(u,v)| = %.40g, charpoly degree %d\n", emb(det), poldegree(charpoly(det)));
  [poldegree(mp), nchk, ncont/2, mp == mA];
}

read("results_A_minpolys.gp");
m78 = subst(9*s^4 - 108*s^3 + 390*s^2 - 492*s + 169, s, y);
s78 = polrootsreal(m78); s78 = s78[1]; for (i = 1, #polrootsreal(m78), if (abs(polrootsreal(m78)[i] - 0.5450691269) < 1e-6, s78 = polrootsreal(m78)[i]));
m123 = subst(s^11 + 39*s^10 + 164*s^9 + 540*s^8 + 1390*s^7 + 2450*s^6 + 2884*s^5 + 1644*s^4 + 89*s^3 - 769*s^2 - 176*s - 64, s, y);
r123 = polrootsreal(m123); s123 = 0; for (i = 1, #r123, if (abs(r123[i] - 0.5454801092) < 1e-6, s123 = r123[i]));
A = run_case(78, "r9-r2", m78, s78, subst(MA78, X, x));
B = run_case(123, "r2-1", m123, s123, subst(MA123, X, x));
printf("checked 2 competitor packings; all minpolys identical to Method A: %d\n", A[4] && B[4]);
quit;
