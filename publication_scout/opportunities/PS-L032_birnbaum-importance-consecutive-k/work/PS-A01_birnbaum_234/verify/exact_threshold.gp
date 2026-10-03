\\ Independent PARI/GP re-verification of the sharp thresholds (Theorem 2 of the manuscript), k = 3..40.
\\ For each row [k, N_k, t*, N', n_gaps, conv] (conv 0: n >= 2i; 1: i <= ceil(n/2)) produced by verify/exact_threshold.py, this program independently:
\\  (1) recomputes N(m) (transfer-matrix-free k-term recursion in GP integers) and checks by an exact scan that (2.34)
\\      holds for every n < N_k, fails at N_k, and that the number of non-failing n in [N_k, N') equals n_gaps;
\\  (2) recomputes D = sum_{j>=2} |C_j/C_1|, r = max_{j>=2} |y_j|/phi and e(t*k) with polroots at 200+20k digits
\\      (high precision, not interval-rigorous; the rigorous version is the Arb computation in Python) and checks that
\\      the tail bound B(n) < e(t*k) holds at n = N' (hence for all n >= N'; B decreases in n).
\\ Guard: the final message requires that every row was actually processed (a vacuous pass was caught once).
\\ Usage: gp -q -f verify/exact_threshold.gp < /dev/null
default(realprecision, 400); default(parisizemax, 2000000000);
Nseq(k, M) = my(v = vector(M + 1)); for(m = 0, M, v[m + 1] = if(m < k, 2^m, sum(l = 1, k, v[m + 1 - l]))); v;
\\ does (2.34) fail at n? (exact, all t >= 2 and all i in (tk+1, floor(n/2)])
fails(N, k, n, cv) = {
  my(h = if(cv, (n + 1) \ 2, n \ 2), P = vector(h, i, N[i] * N[n - i + 1]), sufmin = vector(h + 1), cur = -1);
  forstep(i = h, 1, -1, if(cur == -1 || P[i] < cur, cur = P[i]); sufmin[i] = cur);
  for(t = 2, n \ k, my(j = t * k + 1); if(j + 1 > h, break); if(sufmin[j + 1] <= P[j], return(1)));
  0;
}
{
  my(R = readvec("certificates/exact_threshold.gpvec"), allok = 1, done = 0);
  for(s = 1, #R,
    my(k = R[s][1], Nk = R[s][2], ts = R[s][3], Np = R[s][4], ng = R[s][5], cv = R[s][6], N, first, gaps, rts, phi, C, C1, D, r, e, j, i, B, ok);
    N = Nseq(k, Np + 2);
    first = 0; for(n = 2 * k + 1, Nk, if(fails(N, k, n, cv), first = n; break));
    gaps = 0; for(n = Nk, Np - 1, if(!fails(N, k, n, cv), gaps++));
    default(realprecision, 200 + 20 * k);   \\ e(t*k) is below 10^(-12k) or so: precision must grow with k
    rts = polroots(x^k - sum(l = 0, k - 1, x^l));
    phi = real(rts[1]); for(l = 1, k, if(abs(rts[l]) > abs(phi), phi = real(rts[l])));
    C = (y -> y^k / (k * y^(k - 1) - sum(l = 1, k - 1, l * y^(l - 1))));   \\ closure (a 'C(y) = ...' definition would swallow the rest of the loop body)
    C1 = real(C(phi)); D = 0; r = 0;
    for(l = 1, k, if(abs(rts[l] - phi) > 1e-100, D += abs(C(rts[l])) / C1; r = max(r, abs(rts[l]) / phi)));
    e = N[ts * k + 1] / (C1 * phi^(ts * k)) - 1;
    j = ts * k + 1; i = Np \ 2;
    B = D * r^(i - 1) + D * r^(Np - i) + D^2 * r^(Np - 1) + D * r^(Np - j) * (1 + D * r^(j - 1));
    ok = (first == Nk) && (gaps == ng) && (e > 0) && (B < e);
    if(!ok, allok = 0); done++;
    printf("[%s] k=%d: first failure %d (claimed %d), gaps in [N_k,N') %d (claimed %d), e(t*k)=%.4e, B(N')=%.4e, safety %.2f  %s\n",
           if(cv, "ceil", "floor"), k, first, Nk, gaps, ng, e, B, e / B, if(ok, "OK", "MISMATCH")));
  if(done != #R || #R != 76, allok = 0; print("row count mismatch: verified ", done, " of ", #R));
  print(if(allok, "ALL 76 THRESHOLD ROWS (38 k x 2 conventions) RE-VERIFIED (GP)", "SOME ROW FAILED OR NOT RUN"));
}
quit;
