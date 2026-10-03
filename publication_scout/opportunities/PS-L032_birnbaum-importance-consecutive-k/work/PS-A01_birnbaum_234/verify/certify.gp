\\ Standalone verifier (PARI/GP) for the PS-A01 certificates, independent of the Python code.
\\ N(m) = number of binary strings of length m with no k consecutive zeros, computed with a TRANSFER MATRIX:
\\ state a = length of the current run of zeros (0..k-1); appending 1 -> state 0, appending 0 -> a+1 (if a+1 < k).
\\ Birnbaum importance at p = q = 1/2 from Lemma 0: I_n(x) = (R(x-1) R(n-x) - R(n)) / q, R(m) = N(m) / 2^m (exact).
\\ Each certificate [k, n, i, j(, conv)] (conv 0 = n >= 2i, 1 = i <= ceil(n/2); default 0) must satisfy: j = t*k + 1 with t >= 2, j < i, 2i <= n, and I_n(i) < I_n(j).
\\ Usage: gp -q -f verify/certify.gp < /dev/null   (reads certificates/first_counterexamples.gpvec)
Tm(k) = matrix(k, k, a, b, if(b == 1, 1, if(b == a + 1, 1, 0)));
Nm(k, m) = my(v = vector(k, b, b == 1) * Tm(k)^m); vecsum(v);
bi(k, n, x) = my(R = m -> Nm(k, m) / 2^m); (R(x - 1) * R(n - x) - R(n)) / (1/2);
\\ self-test: transfer-matrix counts versus brute-force enumeration of all strings
works(v, k) = my(r = 0); for(s = 1, #v, if(v[s], r = 0, r++); if(r >= k, return(0))); 1;
{
  for(k = 1, 5, for(m = 0, 12,
    my(c = 0); forvec(v = vector(m, s, [0, 1]), c += works(v, k));
    if(m == 0, c = 1);
    if(c != Nm(k, m), error("self-test failed k=", k, " m=", m))));
  print("self-test passed: transfer-matrix N vs enumeration (k 1..5, m <= 12)");
  C = concat(readvec("certificates/first_counterexamples.gpvec"), readvec("certificates/first_counterexamples_ceil.gpvec"));
  for(s = 1, #C,
    my(k = C[s][1], n = C[s][2], i = C[s][3], j = C[s][4], t = (j - 1) / k, Ii, Ij, cv = if(#C[s] >= 5, C[s][5], 0));
    if(type(t) != "t_INT" || t < 2, error("j not tk+1 with t>=2: ", C[s]));
    if(!(j < i && if(cv, i <= (n + 1) \ 2, 2 * i <= n)), error("range violated: ", C[s]));
    Ii = bi(k, n, i); Ij = bi(k, n, j);
    if(!(Ii < Ij), error("no violation: ", C[s]));
    printf("k=%d n=%d i=%d j=%d (t=%d): I_n(i) < I_n(j) VERIFIED (log10 rel gap %.2f)\n", k, n, i, j, t,
           log(Ij - Ii) / log(10) - log(Ij) / log(10)));
  printf("ALL %d CERTIFICATES VERIFIED (PARI/GP)\n", #C);
}
quit;
