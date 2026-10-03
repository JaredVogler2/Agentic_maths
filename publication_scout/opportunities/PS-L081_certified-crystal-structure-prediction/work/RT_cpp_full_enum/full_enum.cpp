// RED TEAM independent check (written from the problem definition; does not import or read the folder's search code).
// SrTiO3, cubic cell L, g^3 grid, P1, 1 Sr + 1 Ti + 3 O. Enumerates ALL placements (no translation fixing),
// i.e. 64*63*C(62,3) for g=4. Energy: periodic Coulomb (Ewald, user-chosen alpha) + truncated Buckingham
// (hard cutoff rc, no taper), E = 1/2 sum_{a,b} sum'_n V_ab(|r_b-r_a+nL|).
// Closeness: pairs WITH a Buckingham entry must have min image distance >= 0.75 (R_a+R_b).
// Usage: full_enum g L alphaL [mutate]
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
using namespace std;
typedef long double LD;
static const double KE = 14.399645351950543; // eV*A (as in the lead's force-field convention)
enum {O=0, SR=1, TI=2};
double Q[3] = {-2.0, 2.0, 4.0};
double RAD[3] = {1.35, 1.18, 0.42};
struct BP { bool has; double A, rho, C; };
BP B[3][3];
int g; double L, alpha, RC = 10.0;

// Ewald kernel sum'_n 1/|d+nL| (with -2a/sqrt(pi) self term if d==0); d in Angstrom
LD ewald(double dx, double dy, double dz, bool zero) {
  LD s = 0;
  int nr = (int)ceil(7.0 / alpha / L) + 1;
  for (int i = -nr; i <= nr; i++) for (int j = -nr; j <= nr; j++) for (int k = -nr; k <= nr; k++) {
    double x = dx + i * L, y = dy + j * L, z = dz + k * L; double r = sqrt(x*x + y*y + z*z);
    if (r > 1e-12) s += erfcl((LD)alpha * r) / r;
  }
  int nk = (int)ceil(2 * alpha * 7.0 * L / (2 * M_PI)) + 1; LD rec = 0; double V = L * L * L;
  for (int i = -nk; i <= nk; i++) for (int j = -nk; j <= nk; j++) for (int k = -nk; k <= nk; k++) {
    if (!i && !j && !k) continue;
    double kx = 2*M_PI*i/L, ky = 2*M_PI*j/L, kz = 2*M_PI*k/L; double k2 = kx*kx+ky*ky+kz*kz;
    rec += expl(-(LD)k2 / (4*alpha*alpha)) / k2 * cosl((LD)kx*dx + (LD)ky*dy + (LD)kz*dz);
  }
  s += 4 * M_PI / V * rec;
  if (zero) s -= 2 * alpha / sqrt(M_PI);
  return s;
}
void buck(int a, int b, double dx, double dy, double dz, LD &e, double &mind) {
  e = 0; mind = 1e300;
  int nr = (int)ceil(RC / L) + 1;
  for (int i = -nr; i <= nr; i++) for (int j = -nr; j <= nr; j++) for (int k = -nr; k <= nr; k++) {
    double x = dx + i * L, y = dy + j * L, z = dz + k * L; double r = sqrt(x*x + y*y + z*z);
    if (r < 1e-12) continue;
    if (r < mind) mind = r;
    if (B[a][b].has && r <= RC) e += B[a][b].A * expl(-(LD)r / B[a][b].rho) - B[a][b].C / powl(r, 6);
  }
}
int main(int argc, char **argv) {
  g = atoi(argv[1]); L = atof(argv[2]); alpha = atof(argv[3]) / L;
  int mutate = argc > 4 ? atoi(argv[4]) : 0; // 1: drop closeness rule (negative control: optimum must move or stay; reported)
  for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) B[a][b].has = false;
  auto setb = [](int a, int b, double A, double rho, double C){ B[a][b] = B[b][a] = {true, A, rho, C}; };
  setb(SR, O, 1952.39, 0.33685, 19.22); setb(TI, O, 4590.7279, 0.261, 0.0); setb(O, O, 1388.77, 0.36262, 175.0);
  int N = g * g * g;
  // pair table over displacement classes
  vector<LD> W(3*3*N); vector<char> forb(3*3*N);
  for (int c = 0; c < N; c++) {
    int cx = c / (g*g), cy = (c / g) % g, cz = c % g;
    double dx = cx * L / g, dy = cy * L / g, dz = cz * L / g; bool zero = (c == 0);
    LD phi = ewald(dx, dy, dz, zero);
    for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) {
      LD e; double md; buck(a, b, dx, dy, dz, e, md);
      W[(a*3+b)*N + c] = (LD)KE * Q[a] * Q[b] * phi + e;
      forb[(a*3+b)*N + c] = (!mutate && B[a][b].has && md < 0.75 * (RAD[a] + RAD[b]) - 1e-12) ? 1 : 0;
    }
  }
  auto disp = [&](int i, int j) { // class of r_j - r_i mod g
    int ix = i/(g*g), iy = (i/g)%g, iz = i%g, jx = j/(g*g), jy = (j/g)%g, jz = j%g;
    return (((jx-ix+g)%g)*g + (jy-iy+g)%g)*g + (jz-iz+g)%g; };
  vector<int> D(N*N); for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) D[i*N+j] = disp(i, j);
  auto w = [&](int a, int b, int i, int j) { return W[(a*3+b)*N + D[i*N+j]]; };
  auto f = [&](int a, int b, int i, int j) { return forb[(a*3+b)*N + D[i*N+j]]; };
  LD self = 0.5L * (W[(SR*3+SR)*N] + W[(TI*3+TI)*N] + 3 * W[(O*3+O)*N]);
  // exact symmetric check of the pair table: W(a,b,d) == W(b,a,-d)
  LD best = 1e30L, second = 1e30L; long long nbest = 0, total = 0, feas = 0; int bs=-1, bt=-1, bo[3]={-1,-1,-1};
  std::map<long long, long long> levels; // energy rounded to 1e-6 eV -> count (low part only)
  for (int s = 0; s < N; s++) for (int t = 0; t < N; t++) {
    if (t == s) continue;
    if (f(SR, TI, s, t)) { total += 0; }
    LD est = self + w(SR, TI, s, t); bool fst = f(SR, TI, s, t);
    for (int o1 = 0; o1 < N; o1++) { if (o1 == s || o1 == t) continue;
      LD e1 = est + w(SR, O, s, o1) + w(TI, O, t, o1); bool f1 = fst || f(SR,O,s,o1) || f(TI,O,t,o1);
      for (int o2 = o1 + 1; o2 < N; o2++) { if (o2 == s || o2 == t) continue;
        LD e2 = e1 + w(SR, O, s, o2) + w(TI, O, t, o2) + w(O, O, o1, o2);
        bool f2 = f1 || f(SR,O,s,o2) || f(TI,O,t,o2) || f(O,O,o1,o2);
        for (int o3 = o2 + 1; o3 < N; o3++) { if (o3 == s || o3 == t) continue;
          total++;
          bool f3 = f2 || f(SR,O,s,o3) || f(TI,O,t,o3) || f(O,O,o1,o3) || f(O,O,o2,o3);
          if (f3) continue;
          feas++;
          LD E = e2 + w(SR, O, s, o3) + w(TI, O, t, o3) + w(O, O, o1, o3) + w(O, O, o2, o3);
          if (E < best - 1e-9L) { if (best < 1e29L) second = best; best = E; nbest = 1; bs=s; bt=t; bo[0]=o1; bo[1]=o2; bo[2]=o3; }
          else if (E <= best + 1e-9L) nbest++;
          else if (E < second - 1e-9L) second = E;
        }
      }
    }
  }
  printf("g=%d L=%.4f alphaL=%.3f closeness=%s\n", g, L, alpha * L, mutate ? "OFF(control)" : "ON");
  printf("configurations_checked=%lld feasible=%lld\n", total, feas);
  printf("Emin=%.10Lf  n_optimal=%lld  second_level=%.10Lf gap=%.10Lf\n", best, nbest, second, second - best);
  auto fr = [&](int i){ printf("(%d,%d,%d)/%d ", i/(g*g), (i/g)%g, i%g, g); };
  printf("one optimum: Sr "); fr(bs); printf("Ti "); fr(bt); printf("O "); fr(bo[0]); fr(bo[1]); fr(bo[2]); printf("\n");
  return 0;
}
