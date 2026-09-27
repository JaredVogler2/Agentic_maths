\\ Independent verifier (PARI/GP) for the PS-A02 counterexamples to display (1) of Chen & Whitt (2022).
\\ Finite n: E[W_n^k] by brute-force enumeration of all 2n-tuples (U_0..U_{n-1}, V_0..V_{n-1}) with
\\   W_n = max(0, max_j sum_{i >= j} (V_i - U_i))   (no Lindley recursion), exact rationals.
\\ Steady state (n = 0 in the data): E[W^k] from the Wiener-Hopf formula E[s^M] = prod_{|z_j|>1} (z_j - 1)/(z_j - s)
\\   with GP's polroots at 250 decimal digits (an implementation independent of the Arb one; not interval-rigorous,
\\   the rigorous values come from cw_steady_exact.py; here we require the same strict ordering with a margin).
\\ Also checks that every law lies in the class: probabilities > 0 summing to 1, and the stated mean/scv are shared by
\\ the violating law and the extremal law it is compared with (same first two moments, same support bounds are checked
\\ by the Python side).
\\ Usage: gp -q -f verify/verify_cw.gp < /dev/null
default(parisizemax, 4000000000); default(realprecision, 250);
mom(L, j) = sum(r = 1, #L~, L[r, 2] * L[r, 1]^j);
Wn(us, vs) = my(n = #us, best = 0, s = 0); forstep(j = n, 1, -1, s += vs[j] - us[j]; best = max(best, s)); best;
EWn(F, G, n, k) = {
  my(tot = 0, iu, iv, p, us = vector(n), vs = vector(n));
  forvec(a = vector(n, i, [1, #F~]), forvec(b = vector(n, i, [1, #G~]),
    p = prod(i = 1, n, F[a[i], 2] * G[b[i], 2]);
    for(i = 1, n, us[i] = F[a[i], 1]; vs[i] = G[b[i], 1]);
    tot += p * Wn(us, vs)^k));
  tot;
}
\\ steady state via Wiener-Hopf roots
ESS(F, G, k) = {
  my(q = 1, D = Map(), dl, dd, mn, mx, P, Pz, z, rts, out, s1, s2, s3, EM1, EM2f, EM3f, res, g = 0, h);
  for(r = 1, #F~, q = lcm(q, denominator(F[r, 1])));
  for(r = 1, #G~, q = lcm(q, denominator(G[r, 1])));
  dl = List();
  for(a = 1, #G~, for(b = 1, #F~,
     dd = (G[a, 1] - F[b, 1]) * q;
     listput(dl, [dd, G[a, 2] * F[b, 2]])));
  for(r = 1, #dl, g = gcd(g, dl[r][1]));
  mn = vecmin(vector(#dl, r, dl[r][1])) / g; mx = vecmax(vector(#dl, r, dl[r][1])) / g;
  if(mn > 0, mn = 0);
  P = -'z^(-mn); for(r = 1, #dl, P += dl[r][2] * 'z^(dl[r][1] / g - mn));
  Pz = P / ('z - 1);
  if(type(Pz) != "t_POL", error("z=1 not a root"));
  rts = polroots(Pz);
  out = [z | z <- Vec(rts), abs(z) > 1 + 1e-60];
  if(#out != mx, error("root count mismatch: ", #out, " vs ", mx));
  s1 = sum(j = 1, #out, 1 / (out[j] - 1)); s2 = sum(j = 1, #out, 1 / (out[j] - 1)^2); s3 = sum(j = 1, #out, 1 / (out[j] - 1)^3);
  EM1 = s1; EM2f = s2 + s1^2; EM3f = 2 * s3 + 3 * s1 * s2 + s1^3;
  h = g / q;
  res = [real(EM1) * h, real(EM2f + EM1) * h^2, real(EM3f + 3 * EM2f + EM1) * h^3];
  res[k];
}
check(rec) = {
  my(tag = rec[1], n = rec[2], k = rec[3], sense = rec[4], F = rec[5], G = rec[6], Fe = rec[7], Ge = rec[8], v, e);
  foreach([F, G, Fe, Ge], L, if(mom(L, 0) != 1 || vecmin(L[, 2]) <= 0 || vecmin(L[, 1]) < 0, error("bad law in ", tag)));
  if(mom(F, 1) != mom(Fe, 1) || mom(F, 2) != mom(Fe, 2) || mom(G, 1) != mom(Ge, 1) || mom(G, 2) != mom(Ge, 2),
     error("moments differ from the extremal pair in ", tag));
  if(mom(F, 1) != 1, error("interarrival mean != 1 in ", tag));
  if(n > 0,
    v = EWn(F, G, n, k); e = EWn(Fe, Ge, n, k);
    if(sense * (v - e) <= 0, error("no violation: ", tag, " n=", n));
    printf("%-10s n=%d k=%d: E_viol = %s  E_ext = %s  (exact; rel %.3e)  VERIFIED\n", tag, n, k, v, e, (v - e) / e),
    v = ESS(F, G, k); e = ESS(Fe, Ge, k);
    if(sense * (v - e) <= 1e-30 * abs(e), error("no steady-state violation: ", tag));
    printf("%-10s n=oo k=%d: E_viol = %.12f  E_ext = %.12f  (rel %.3e)  VERIFIED\n", tag, k, v, e, (v - e) / e));
}
{
  my(C = readvec("certificates/finite.gpdata"), S = readvec("certificates/steady.gpdata"));
  for(i = 1, #C, check(C[i]));
  printf("ALL %d FINITE-n CERTIFICATES VERIFIED (brute force, exact)\n", #C);
  for(i = 1, #S, check(S[i]));
  printf("ALL %d STEADY-STATE CERTIFICATES VERIFIED (Wiener-Hopf, polroots 250 digits)\n", #S);
}
quit;
