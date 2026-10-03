/* A2 VARIANT (merge-irreducible): identical to A1's enum_screen.c except that the enumeration keeps only
 * MERGE-IRREDUCIBLE instances: no two jobs j != k (as multiset elements) with p_j + p_k <= omax componentwise
 * and d_j + d_k <= T = max(Lmax, dmax). Merge lemma: merging such a pair keeps Lmax, omax and T, and a schedule
 * of the merged instance splits into one of the original, so (original abnormal) => (merged abnormal) with the
 * same ratio. Mergeability of a pair, once true for a partial multiset, stays true when jobs are added (omax and T
 * only grow), so the branch is pruned.
 *
 * Original header:
 * Enumerate all canonical O3 instances in the class C(N,K,num/den):
 *   multisets of 1..N jobs, each job a nonzero vector in {0..K}^3,
 *   with Lmax*den >= num*omax   (Lmax = max machine load, omax = largest operation).
 * Canonical form: the job multiset is stored as a nondecreasing sequence of job codes
 * (code = a*(K+1)^2 + b*(K+1) + c); an instance is canonical iff no machine permutation gives
 * a lexicographically smaller sorted code sequence. Each S3 x S_n orbit is output exactly once.
 *
 * Screen: randomized list scheduling tries to build a schedule of makespan T = max(Lmax, dmax).
 * If found, the schedule is re-checked by check_schedule() (definition-level) and the instance is
 * NORMAL (certificate printed). Otherwise it is printed as UNRESOLVED for the exact CP-SAT oracle.
 * The screen never declares an instance abnormal.
 *
 * Usage: enum_screen N K num den tries seed [mode] [sample]
 *   mode 0 (default): print "U <jobs>" for unresolved, "N <jobs> | <starts>" for normal
 *   mode 1: count only
 * Output jobs format: a,b,c;a,b,c;...   starts format: s for each (job, machine) with p>0, in order.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 12
static int N, K, NUM, DEN, TRIES, MODE;
static long long SAMPLE = 1; /* print every SAMPLE-th certified-normal line (all unresolved lines are printed) */
static int B;               /* K+1 */
static int ntypes;
static int tcode[4096];
static int tv[4096][3];
static int perms[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
static long long cnt_total = 0, cnt_normal = 0, cnt_unres = 0;
static unsigned long long rng_state;

static unsigned long long rnd(void) {
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17;
    return rng_state;
}

static int cmpint(const void *a, const void *b) { return (*(int *)a) - (*(int *)b); }

static int is_canonical(int *seq, int n) {
    int tmp[MAXN];
    for (int p = 1; p < 6; p++) {
        for (int j = 0; j < n; j++) {
            int *v = tv[seq[j]];
            int a = v[perms[p][0]], b = v[perms[p][1]], c = v[perms[p][2]];
            tmp[j] = a * B * B + b * B + c;
        }
        qsort(tmp, n, sizeof(int), cmpint);
        for (int j = 0; j < n; j++) {
            int oc = tcode[seq[j]];
            if (tmp[j] < oc) return 0;
            if (tmp[j] > oc) break;
        }
    }
    return 1;
}

/* definition-level check: every op of length p>0 in [s, s+p) within [0,T];
 * no two ops on one machine overlap; no two ops of one job overlap. */
static int check_schedule(int n, int p[][3], int s[][3], int T) {
    for (int j = 0; j < n; j++)
        for (int i = 0; i < 3; i++)
            if (p[j][i] > 0 && (s[j][i] < 0 || s[j][i] + p[j][i] > T)) return 0;
    for (int i = 0; i < 3; i++)
        for (int a = 0; a < n; a++)
            for (int b = a + 1; b < n; b++)
                if (p[a][i] > 0 && p[b][i] > 0 &&
                    s[a][i] < s[b][i] + p[b][i] && s[b][i] < s[a][i] + p[a][i]) return 0;
    for (int j = 0; j < n; j++)
        for (int i = 0; i < 3; i++)
            for (int k = i + 1; k < 3; k++)
                if (p[j][i] > 0 && p[j][k] > 0 &&
                    s[j][i] < s[j][k] + p[j][k] && s[j][k] < s[j][i] + p[j][i]) return 0;
    return 1;
}

/* One randomized list-scheduling pass. Event-driven: at the current time t, each idle machine
 * (in random order) picks an available unscheduled op by a randomized priority favouring jobs
 * with large remaining work; with probability, an idle machine whose remaining load is not tight
 * may also wait. Returns makespan (or big) and fills s. */
static int greedy(int n, int p[][3], int s[][3], int T, int variant) {
    int mfree[3] = {0,0,0}, jfree[MAXN], done[MAXN][3], rem_m[3] = {0,0,0}, rem_j[MAXN];
    int left = 0;
    for (int j = 0; j < n; j++) {
        jfree[j] = 0; rem_j[j] = 0;
        for (int i = 0; i < 3; i++) {
            done[j][i] = (p[j][i] == 0);
            if (p[j][i]) { left++; rem_m[i] += p[j][i]; rem_j[j] += p[j][i]; }
            s[j][i] = -1;
        }
    }
    int t = 0, mk = 0;
    while (left > 0) {
        int order[3] = {0,1,2};
        for (int x = 2; x > 0; x--) { int y = rnd() % (x + 1); int z = order[x]; order[x] = order[y]; order[y] = z; }
        /* machines with tight remaining load go first */
        for (int a = 0; a < 3; a++) for (int b = a + 1; b < 3; b++)
            if (rem_m[order[b]] - (T - t) > rem_m[order[a]] - (T - t)) { int z = order[a]; order[a] = order[b]; order[b] = z; }
        for (int oi = 0; oi < 3; oi++) {
            int i = order[oi];
            if (mfree[i] > t) continue;
            int best = -1; long long bestkey = -1;
            for (int j = 0; j < n; j++) {
                if (done[j][i] || jfree[j] > t) continue;
                long long key;
                if (variant == 0) key = (long long)rem_j[j] * 1000 + (rnd() % 1000);
                else if (variant == 1) key = (long long)p[j][i] * 1000 + (rnd() % 1000);
                else key = rnd() % 100000;
                if (key > bestkey) { bestkey = key; best = j; }
            }
            if (best < 0) continue;
            /* optional idling if machine not tight */
            if (variant == 2 && rem_m[i] < T - t && (rnd() % 4) == 0) continue;
            int j = best;
            s[j][i] = t; done[j][i] = 1; left--;
            mfree[i] = t + p[j][i]; jfree[j] = t + p[j][i];
            rem_m[i] -= p[j][i]; rem_j[j] -= p[j][i];
            if (t + p[j][i] > mk) mk = t + p[j][i];
        }
        /* advance to next event strictly after t */
        int nt = 1 << 30;
        for (int i = 0; i < 3; i++) if (mfree[i] > t && mfree[i] < nt) nt = mfree[i];
        for (int j = 0; j < n; j++) if (jfree[j] > t && jfree[j] < nt) nt = jfree[j];
        if (nt == (1 << 30)) nt = t + 1; /* only idling choices happened */
        t = nt;
        if (t > T) return 1 << 29;
    }
    return mk;
}

static void emit(int *seq, int n) {
    int p[MAXN][3], s[MAXN][3];
    int load[3] = {0,0,0}, dmax = 0;
    for (int j = 0; j < n; j++) {
        int d = 0;
        for (int i = 0; i < 3; i++) { p[j][i] = tv[seq[j]][i]; load[i] += p[j][i]; d += p[j][i]; }
        if (d > dmax) dmax = d;
    }
    int L = load[0]; if (load[1] > L) L = load[1]; if (load[2] > L) L = load[2];
    int T = L > dmax ? L : dmax;
    cnt_total++;
    int ok = 0;
    for (int tr = 0; tr < TRIES && !ok; tr++) {
        int mk = greedy(n, p, s, T, tr % 3);
        if (mk <= T && check_schedule(n, p, s, T)) ok = 1;
    }
    if (ok) cnt_normal++; else cnt_unres++;
    if (MODE == 1) return;
    if (ok && (cnt_total % SAMPLE) != 0) return;
    putchar(ok ? 'N' : 'U'); putchar(' ');
    for (int j = 0; j < n; j++) printf("%s%d,%d,%d", j ? ";" : "", p[j][0], p[j][1], p[j][2]);
    if (ok) {
        printf(" |");
        for (int j = 0; j < n; j++) for (int i = 0; i < 3; i++) if (p[j][i]) printf(" %d", s[j][i]);
    }
    putchar('\n');
}

static int seq[MAXN];
static int mergeable(int a, int b, int om, int T) {
    int d = 0;
    for (int i = 0; i < 3; i++) { if (tv[a][i] + tv[b][i] > om) return 0; d += tv[a][i] + tv[b][i]; }
    return d <= T;
}
static void rec(int start, int depth, int l0, int l1, int l2, int om) {
    if (depth > 0) {
        int L = l0 > l1 ? l0 : l1; if (l2 > L) L = l2;
        if ((long long)L * DEN >= (long long)NUM * om && is_canonical(seq, depth)) emit(seq, depth);
    }
    int slots = N - depth;
    if (slots == 0) return;
    int L = l0 > l1 ? l0 : l1; if (l2 > L) L = l2;
    /* prune: final Lmax <= L + slots*K and final omax >= om */
    if ((long long)(L + slots * K) * DEN < (long long)NUM * (om > 0 ? om : 1)) return;
    for (int idx = start; idx < ntypes; idx++) {
        seq[depth] = idx;
        int m = tv[idx][0]; if (tv[idx][1] > m) m = tv[idx][1]; if (tv[idx][2] > m) m = tv[idx][2];
        {
            int om2 = om > m ? om : m;
            int a0 = l0 + tv[idx][0], a1 = l1 + tv[idx][1], a2 = l2 + tv[idx][2];
            int T2 = a0 > a1 ? a0 : a1; if (a2 > T2) T2 = a2;
            int dn = tv[idx][0] + tv[idx][1] + tv[idx][2];
            if (dn > T2) T2 = dn;
            for (int q = 0; q < depth; q++) {
                int dq = tv[seq[q]][0] + tv[seq[q]][1] + tv[seq[q]][2];
                if (dq > T2) T2 = dq;
            }
            int bad = 0;
            for (int q = 0; q < depth && !bad; q++) if (mergeable(seq[q], idx, om2, T2)) bad = 1;
            if (bad) continue;
        }
        rec(idx, depth + 1, l0 + tv[idx][0], l1 + tv[idx][1], l2 + tv[idx][2], om > m ? om : m);
    }
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: N K num den tries seed [mode]\n"); return 1; }
    N = atoi(argv[1]); K = atoi(argv[2]); NUM = atoi(argv[3]); DEN = atoi(argv[4]);
    TRIES = atoi(argv[5]); rng_state = strtoull(argv[6], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    MODE = argc > 7 ? atoi(argv[7]) : 0;
    SAMPLE = argc > 8 ? atoll(argv[8]) : 1;
    if (N > MAXN) return 1;
    B = K + 1; ntypes = 0;
    for (int c = 0; c < B * B * B; c++) {
        int a = c / (B * B), b = (c / B) % B, d = c % B;
        if (a + b + d == 0) continue;
        tv[ntypes][0] = a; tv[ntypes][1] = b; tv[ntypes][2] = d; tcode[ntypes] = c; ntypes++;
    }
    rec(0, 0, 0, 0, 0, 0);
    fprintf(stderr, "N=%d K=%d ratio>=%d/%d total=%lld screened_normal=%lld unresolved=%lld\n",
            N, K, NUM, DEN, cnt_total, cnt_normal, cnt_unres);
    return 0;
}
