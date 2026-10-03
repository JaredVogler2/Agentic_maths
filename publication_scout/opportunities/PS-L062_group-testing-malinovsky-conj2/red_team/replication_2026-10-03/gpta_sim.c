/* Independent red-team GPTA simulator (C, exact integer arithmetic).
   Instance: p = (3/10 x4, 3/8 x3). Weight of a defect vector = prod over units of
   (3 if defective else 7) for 3/10 units, (3 if defective else 5) for 3/8 units;
   total weight = 10^4 * 8^3 = 5120000. E[tests]*5120000 = sum_w w*tests.
   GPTA (Malinovsky 2020 Def.1): queue of units; take first two; test pair;
   negative -> both good; positive -> test unit with larger q (smaller p);
   good -> other defective by deduction; defective -> other unit returned.
   mode 0: returned unit put at FRONT of queue (literal "u_j2, u_3, ..., u_n").
   mode 1: returned unit put at END of queue (alternative reading).
   A single remaining unit is tested alone. */
#include <stdio.h>
#include <string.h>
#define N 7
static int num[N], den[N]; /* p_i = num/den */
static long long gpta_tests(const int *ord, unsigned dv, int mode, int *ok) {
  int q[64]; int h = 0, t = 0; long long tests = 0;
  for (int i = 0; i < N; i++) q[t++] = ord[i];
  int cls[N]; for (int i=0;i<N;i++) cls[i]=-1;
  while (t - h > 0) {
    if (t - h == 1) { int a = q[h++]; tests++; cls[a] = (dv>>a)&1; continue; }
    int a = q[h++], b = q[h++];
    tests++;
    int da = (dv>>a)&1, db = (dv>>b)&1;
    if (!da && !db) { cls[a]=0; cls[b]=0; continue; }
    /* j1 = arg max q = arg min p; p compare num_a/den_a vs num_b/den_b */
    int j1, j2;
    long long lhs = (long long)num[a]*den[b], rhs = (long long)num[b]*den[a];
    if (lhs <= rhs) { j1 = a; j2 = b; } else { j1 = b; j2 = a; }
    tests++;
    if (!((dv>>j1)&1)) { cls[j1]=0; cls[j2]=1; if(!((dv>>j2)&1)) *ok=0; }
    else {
      cls[j1]=1;
      if (mode == 0) { q[--h] = j2; } else { q[t++] = j2; }
    }
  }
  for (int i=0;i<N;i++) if (cls[i] != (int)((dv>>i)&1)) *ok = 0;
  return tests;
}
static long long weight(unsigned dv) {
  long long w = 1;
  for (int i=0;i<N;i++) w *= ((dv>>i)&1) ? num[i] : (den[i]-num[i]);
  return w;
}
static long long best[2], worst[2]; static long long cnt=0; static int okall=1;
static int bestord[2][N];
static void eval(const int *ord) {
  for (int mode=0; mode<2; mode++) {
    long long s = 0; int ok = 1;
    for (unsigned dv=0; dv < (1u<<N); dv++) s += weight(dv)*gpta_tests(ord, dv, mode, &ok);
    if (!ok) okall = 0;
    if (s < best[mode]) { best[mode]=s; memcpy(bestord[mode], ord, sizeof(int)*N); }
    if (s > worst[mode]) worst[mode]=s;
  }
  cnt++;
}
static void perm(int *a, int k) {
  if (k == N) { eval(a); return; }
  for (int i=k;i<N;i++) { int t=a[k];a[k]=a[i];a[i]=t; perm(a,k+1); t=a[k];a[k]=a[i];a[i]=t; }
}
int main(void) {
  for (int i=0;i<4;i++){num[i]=3;den[i]=10;}
  for (int i=4;i<7;i++){num[i]=3;den[i]=8;}
  long long tw=0; for (unsigned dv=0;dv<(1u<<N);dv++) tw+=weight(dv);
  printf("total weight = %lld (expect 5120000)\n", tw);
  best[0]=best[1]=1LL<<62; worst[0]=worst[1]=0;
  int a[N]; for(int i=0;i<N;i++)a[i]=i; perm(a,0);
  printf("orders evaluated = %lld, defect vectors per order = %d, classification ok = %d\n", cnt, 1<<N, okall);
  const char *nm[2]={"front (literal)","end (alt)"};
  for (int m=0;m<2;m++){
    printf("mode %s: min sum = %lld  -> E = %lld/5120000 = %.9f ; max = %lld/5120000 ; best order p:",
      nm[m], best[m], best[m], best[m]/5120000.0, worst[m]);
    for(int i=0;i<N;i++) printf(" %d/%d", num[bestord[m][i]], den[bestord[m][i]]);
    printf("\n");
  }
  printf("claim GPTA* = 33135893/5120000 : %s\n", best[0]==33135893LL ? "MATCH" : "MISMATCH");
  return 0;
}
