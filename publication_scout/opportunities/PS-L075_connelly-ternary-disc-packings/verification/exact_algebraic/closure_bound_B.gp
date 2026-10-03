\\ Method B (PARI/GP, exact number-field arithmetic) for: r in Q(s) (nfroots), exact closure of the special coronas,
\\ minimal polynomial of beta = B/pi (bundle bound), equality with Method A (closure_bound_A.py) and with the csv
\\ 'minpoly density' (case 123). Independent of the python tower code.
\\ Run: gp -q closure_bound_B.gp
default(realprecision, 600);
default(parisize, 1000000000);
default(parisizemax, 4000000000);
default(nbthreads, 2);

emb(z) = subst(lift(z), y, TH);
adjoin(e) =
{
  my(E = lift(e), R, al, k, b0, rts, newth, Pn, F, j, d, bb);
  if (emb(e) <= 0, error("sqrt of non-positive"));
  F = nffactor(PP, x^2 - E);
  if (#F[,1] == 2,
     my(c1 = Mod(lift(-polcoeff(F[1,1], 0) / polcoeff(F[1,1], 1)), PP));
     my(c2 = Mod(lift(-polcoeff(F[2,1], 0) / polcoeff(F[2,1], 1)), PP));
     return(if (emb(c1) > 0, c1, c2)));
  R = rnfequation(PP, x^2 - E, 1);
  Pn = subst(R[1], x, y); al = subst(lift(R[2]), x, y); k = R[3];
  b0 = sqrt(emb(e)); newth = b0 + k * TH;
  rts = polrootsreal(Pn);
  d = vector(#rts, i, abs(rts[i] - newth)); j = 1;
  for (i = 2, #rts, if (d[i] < d[j], j = i));
  if (d[j] > 10^(-500), error("embedding not found"));
  for (i = 1, #rts, if (i != j && d[i] < 10^(-100), error("embedding not separated")));
  V = vector(#V, i, Mod(subst(lift(V[i]), y, Mod(al, Pn)), Pn));
  PP = Pn; TH = rts[j];
  bb = Mod(y, Pn) - k * Mod(al, Pn);
  if (abs(emb(bb) - b0) > 10^(-400), error("root sign"));
  bb;
}
\\ V = [1, r, s, H(...)...]: index of radius letter
ix(c) = if (c == "1", 1, if (c == "r", 2, 3));
\\ Heron root for triangle type (string of 3 letters, sorted 1<r<s); stored in V at HPOS[type]
HN = Map();
heron(t) =
{
  my(v = Vec(t), w, key);
  w = vecsort(v, (a, b) -> ix(a) - ix(b)); key = concat(w);
  if (mapisdefined(HN, key), return(V[mapget(HN, key)]));
  my(a = V[ix(w[1])], b = V[ix(w[2])], c = V[ix(w[3])]);
  my(h = adjoin(a*b*c*(a + b + c)));
  V = concat(V, [h]); mapput(HN, key, #V);
  h;
}

run_case(cs, ms, mr, s0, r0, special, tri, discs, mA, mcsv) =
{
  my(lc = pollead(ms), d = poldegree(ms), P0, sm, rr, cand, beta, num, den, mp, F, rts, near, ok = 1);
  HN = Map();
  \\ monic model: s = y / lc, P0(y) = lc^(d-1) ms(y/lc)
  P0 = lc^(d-1) * subst(ms, x, y / lc);
  PP = P0; TH = s0 * lc;
  sm = Mod(y / lc, PP);
  cand = nfroots(PP, mr);
  rr = 0; for (i = 1, #cand, if (abs(emb(Mod(lift(cand[i]), PP)) - r0) < 10^(-100), rr = Mod(lift(cand[i]), PP)));
  if (rr == 0, error("r not in Q(s)"));
  printf("case %d: r in Q(s): r = %s (s = y/%d)\n", cs, lift(rr), lc);
  V = [Mod(1, PP), rr, sm];
  \\ adjoin every Heron root first (later adjunctions would invalidate local polmods)
  for (q = 1, #special, for (j = 1, #special[q][2], heron(concat([special[q][1], special[q][2][j][1], special[q][2][j][2]]))));
  for (i = 1, #tri, heron(tri[i][1]));
  \\ closure of special coronas: product of (cos + i sin) over the count vector
  for (q = 1, #special,
     my(xc = special[q][1], cv = special[q][2], C = Mod(1, PP), S = Mod(0, PP), ang = 0.);
     for (j = 1, #cv,
        my(a = cv[j][1], b = cv[j][2], k = cv[j][3]);
        my(h = heron(concat([xc, a, b])));
        my(X = V[ix(xc)], A = V[ix(a)], B = V[ix(b)]);
        my(dd = (X + A) * (X + B), c = 1 - 2*A*B/dd, sn = 2*h/dd);
        ang += k * acos(emb(c));
        for (u = 1, k, [C, S] = [C*c - S*sn, C*sn + S*c]);
     );
     my(okc = (C == 1 && S == 0 && abs(ang - 2*Pi) < 1));
     ok = ok && okc;
     printf("  special %s-corona: product of e^(i theta) == 1 exactly: %d ; angle sum %.30g\n", xc, (C == 1 && S == 0), ang);
  );
  num = sum(i = 1, #discs, discs[i][2] * V[ix(discs[i][1])]^2);
  den = sum(i = 1, #tri, tri[i][2] * heron(tri[i][1]));
  beta = num / den;
  F = factor(charpoly(beta));
  mp = 0;
  for (i = 1, #F[,1], if (abs(subst(F[i,1], x, emb(beta))) < 10^(-300), if (mp != 0, error("two factors")); mp = F[i,1]));
  mp = mp / content(mp); if (pollead(mp) < 0, mp = -mp);
  printf("  absolute field degree %d; beta = B/pi = %.40g ; B = %.30g\n", poldegree(PP), emb(beta), Pi*emb(beta));
  printf("  minimal polynomial of beta: degree %d: %s\n", poldegree(mp), if (poldegree(mp) <= 4, Str(mp), "(see closure_bound_A results)"));
  mA = mA / content(mA); if (pollead(mA) < 0, mA = -mA);
  mcsv = mcsv / content(mcsv); if (pollead(mcsv) < 0, mcsv = -mcsv);
  printf("  identical to Method A: %d ; identical to csv 'minpoly density' (delta_T/pi): %d\n", mp == mA, mp == mcsv);
  [ok, mp == mA];
}

read("results_closure_A_minpolys.gp");
m78s = 9*x^4 - 108*x^3 + 390*x^2 - 492*x + 169; m78r = 9*x^4 - 180*x^3 + 174*x^2 - 36*x + 1;
m123s = x^11 + 39*x^10 + 164*x^9 + 540*x^8 + 1390*x^7 + 2450*x^6 + 2884*x^5 + 1644*x^4 + 89*x^3 - 769*x^2 - 176*x - 64;
m123r = 8*x^11 + 67*x^10 + 160*x^9 + 40*x^8 - 104*x^7 + 78*x^6 - 256*x^5 + 496*x^3 - 633*x^2 + 336*x - 64;
pick(p, a) = my(v = polrootsreal(p), b = v[1]); for (i = 1, #v, if (abs(v[i] - a) < abs(b - a), b = v[i])); b;
csv78 = 446224*x^4 + 43842816*x^3 - 909751704*x^2 - 14546659392*x + 4288545657;
csv123 = 1048576*x^11 - 356364288*x^10 - 2378152192*x^9 - 5665707039*x^8 - 3014140736*x^7 - 17940682128*x^6 + 14077031360*x^5 - 24832738808*x^4 + 5784030752*x^3 + 13834151760*x^2 - 13751041024*x + 2838263888;
{
A = run_case(78, m78s, m78r, pick(m78s, 0.545069), pick(m78r, 0.729594),
   [["1", [["1","1",2], ["1","s",2], ["r","r",1], ["r","s",2]]], ["r", [["1","r",2], ["1","s",2], ["r","r",1], ["s","s",1]]], ["s", [["1","1",1], ["1","r",2], ["r","s",2]]]],
   [["11s", 1], ["1rs", 2], ["rss", 1], ["1rr", 1], ["rrr", 1/3], ["111", 2/3]], [["1", 1], ["r", 1], ["s", 1]], subst(BA78, X, x), csv78);
B = run_case(123, m123s, m123r, pick(m123s, 0.545480), pick(m123r, 0.733046),
   [["1", [["1","r",4], ["r","r",1], ["r","s",2]]], ["r", [["1","1",1], ["1","r",1], ["1","s",1], ["r","s",3]]], ["s", [["1","r",2], ["r","r",3]]]],
   [["11r", 2], ["1rr", 1], ["1rs", 2], ["rrs", 3]], [["1", 1], ["r", 2], ["s", 1]], subst(BA123, X, x), csv123);
}
printf("checked 2 cases (6 special coronas): all closures exact: %d ; both beta minpolys identical to Method A: %d\n", A[1] && B[1], A[2] && B[2]);
quit;
