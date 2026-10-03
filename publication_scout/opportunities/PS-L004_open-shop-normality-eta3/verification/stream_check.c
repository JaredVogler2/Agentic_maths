/* stream_check.c -- independent definition-level checker for the FULL output stream of
 * work/A1_exhaustive/enum_screen run in mode 0 with sample 1 (every certified-normal line printed).
 *
 * Written from verification/SPEC.md section 5 (not derived from enum_screen.c). For every line it checks:
 *   S1 format: "U <jobs>" or "N <jobs> | <starts>", jobs = "a,b,c;a,b,c;..." with 1..N jobs, entries in 0..K,
 *      no all-zero job;
 *   S2 the jobs are listed in nondecreasing lexicographic order (so the line is the sorted list of a multiset);
 *   S3 class membership: den * Lmax >= num * omax;
 *   S4 canonicity: for each of the 6 machine permutations, the sorted list of permuted jobs is lexicographically
 *      >= the line's list (the line is the lex-min representative of its S3-orbit);
 *   S5 strict increase: the job list is lexicographically strictly greater than the previous line's job list
 *      (a proper prefix counts as smaller); hence all lines are distinct multisets, hence distinct orbits;
 *   S6 for "N" lines: exactly one start per positive operation (job order, machine order), every operation inside
 *      [0, T] with T = max(Lmax, dmax), no two operations of one machine overlap, no two operations of one job
 *      overlap (half-open intervals [s, s+p)).
 * Outputs: the "U" job strings (one per line) to U_OUT; the histogram {(n, omax, Lmax): count} to HIST_OUT (lines
 * "n o L count"); a JSON summary on stdout with counts, error counts and two FNV-1a-64 fingerprints (of every byte
 * of the stream, and of the job strings only). Exit status 0 iff no line failed any check.
 * Usage: enum_screen N K num den tries seed 0 1 | stream_check N K num den U_OUT HIST_OUT
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXJ 16
#define MAXL (1 << 16)

typedef struct { int v[3]; } Job;

static int lexcmp_job(const Job *x, const Job *y) {
    for (int i = 0; i < 3; i++) {
        if (x->v[i] < y->v[i]) return -1;
        if (x->v[i] > y->v[i]) return 1;
    }
    return 0;
}

/* lexicographic comparison of job sequences; a proper prefix is smaller */
static int lexcmp_seq(const Job *x, int nx, const Job *y, int ny) {
    int n = nx < ny ? nx : ny;
    for (int j = 0; j < n; j++) {
        int c = lexcmp_job(&x[j], &y[j]);
        if (c) return c;
    }
    return (nx > ny) - (nx < ny);
}

static void insertion_sort(Job *a, int n) {
    for (int i = 1; i < n; i++) {
        Job key = a[i];
        int j = i - 1;
        while (j >= 0 && lexcmp_job(&a[j], &key) > 0) { a[j + 1] = a[j]; j--; }
        a[j + 1] = key;
    }
}

static unsigned long long fnv_update(unsigned long long h, const char *s, size_t len) {
    for (size_t i = 0; i < len; i++) { h ^= (unsigned char)s[i]; h *= 1099511628211ULL; }
    return h;
}

/* parse a nonnegative decimal integer at *pp; returns -1 if no digit */
static long parse_uint(const char **pp) {
    const char *p = *pp;
    if (*p < '0' || *p > '9') return -1;
    long v = 0;
    while (*p >= '0' && *p <= '9') { v = v * 10 + (*p - '0'); if (v > 1000000000L) return -1; p++; }
    *pp = p;
    return v;
}

enum { E_FORMAT, E_RANGE, E_SORT, E_CLASS, E_CANON, E_ORDER, E_NSTARTS, E_WINDOW, E_MACHINE, E_JOB, E_NUM };
static const char *ename[E_NUM] = {"format", "range", "sorted", "class", "canonical", "strict_order",
                                   "n_starts", "window", "machine_overlap", "job_overlap"};
static long long errs[E_NUM];

int main(int argc, char **argv) {
    if (argc != 7) { fprintf(stderr, "usage: stream_check N K num den U_OUT HIST_OUT\n"); return 2; }
    int N = atoi(argv[1]), K = atoi(argv[2]);
    long long NUM = atoll(argv[3]), DEN = atoll(argv[4]);
    if (N < 1 || N > MAXJ || K < 1 || DEN < 1) { fprintf(stderr, "bad parameters\n"); return 2; }
    FILE *uout = fopen(argv[5], "w");
    if (!uout) { perror("U_OUT"); return 2; }
    int LMAXV = N * K;
    long long *hist = calloc((size_t)(N + 1) * (K + 1) * (LMAXV + 1), sizeof(long long));
    static const int perm[6][3] = {{0, 1, 2}, {1, 2, 0}, {2, 0, 1}, {1, 0, 2}, {0, 2, 1}, {2, 1, 0}};
    static char line[MAXL];
    Job prev[MAXJ], cur[MAXJ], tmp[MAXJ];
    int nprev = -1;
    long long lines = 0, nN = 0, nU = 0, nbad = 0, printed = 0;
    unsigned long long h_all = 1469598103934665603ULL, h_inst = 1469598103934665603ULL;
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strlen(line);
        h_all = fnv_update(h_all, line, len);
        lines++;
        int bad = -1;
        if (len == 0 || line[len - 1] != '\n') { bad = E_FORMAT; goto done; }
        line[len - 1] = 0;
        char kind = line[0];
        if ((kind != 'N' && kind != 'U') || line[1] != ' ') { bad = E_FORMAT; goto done; }
        const char *p = line + 2, *inst_begin = p;
        int n = 0;
        for (;;) {
            if (n >= N) { bad = E_FORMAT; goto done; }
            for (int i = 0; i < 3; i++) {
                long v = parse_uint(&p);
                if (v < 0) { bad = E_FORMAT; goto done; }
                if (v > K) { bad = E_RANGE; goto done; }
                cur[n].v[i] = (int)v;
                if (i < 2) { if (*p != ',') { bad = E_FORMAT; goto done; } p++; }
            }
            if (cur[n].v[0] + cur[n].v[1] + cur[n].v[2] == 0) { bad = E_RANGE; goto done; }
            n++;
            if (*p == ';') { p++; continue; }
            break;
        }
        const char *inst_end = p;
        h_inst = fnv_update(h_inst, inst_begin, (size_t)(inst_end - inst_begin));
        h_inst = fnv_update(h_inst, "\n", 1);
        if (kind == 'U' && *p != 0) { bad = E_FORMAT; goto done; }
        if (kind == 'N' && strncmp(p, " |", 2) != 0) { bad = E_FORMAT; goto done; }
        /* S2 sorted */
        for (int j = 1; j < n; j++) if (lexcmp_job(&cur[j - 1], &cur[j]) > 0) { bad = E_SORT; goto done; }
        /* S3 class */
        int load[3] = {0, 0, 0}, om = 0, dmax = 0;
        for (int j = 0; j < n; j++) {
            int d = 0;
            for (int i = 0; i < 3; i++) {
                load[i] += cur[j].v[i]; d += cur[j].v[i];
                if (cur[j].v[i] > om) om = cur[j].v[i];
            }
            if (d > dmax) dmax = d;
        }
        int L = load[0];
        if (load[1] > L) L = load[1];
        if (load[2] > L) L = load[2];
        int T = L > dmax ? L : dmax;
        if (DEN * (long long)L < NUM * (long long)om) { bad = E_CLASS; goto done; }
        /* S4 canonical: lex-min over the 6 machine permutations */
        for (int q = 0; q < 6; q++) {
            for (int j = 0; j < n; j++)
                for (int i = 0; i < 3; i++) tmp[j].v[i] = cur[j].v[perm[q][i]];
            insertion_sort(tmp, n);
            if (lexcmp_seq(tmp, n, cur, n) < 0) { bad = E_CANON; goto done; }
        }
        /* S5 strict increase */
        if (nprev >= 0 && lexcmp_seq(prev, nprev, cur, n) >= 0) { bad = E_ORDER; goto done; }
        /* S6 certificate */
        if (kind == 'N') {
            p += 2;
            int s[MAXJ][3];
            for (int j = 0; j < n; j++)
                for (int i = 0; i < 3; i++) {
                    s[j][i] = -1;
                    if (cur[j].v[i] == 0) continue;
                    if (*p != ' ') { bad = E_NSTARTS; goto done; }
                    p++;
                    long v = parse_uint(&p);
                    if (v < 0) { bad = E_FORMAT; goto done; }
                    s[j][i] = (int)v;
                }
            if (*p != 0) { bad = E_NSTARTS; goto done; }
            for (int j = 0; j < n; j++)
                for (int i = 0; i < 3; i++)
                    if (cur[j].v[i] > 0 && (s[j][i] < 0 || s[j][i] + cur[j].v[i] > T)) { bad = E_WINDOW; goto done; }
            for (int i = 0; i < 3; i++)
                for (int a = 0; a < n; a++) {
                    if (cur[a].v[i] == 0) continue;
                    for (int b = a + 1; b < n; b++) {
                        if (cur[b].v[i] == 0) continue;
                        int ea = s[a][i] + cur[a].v[i], eb = s[b][i] + cur[b].v[i];
                        if (s[a][i] < eb && s[b][i] < ea) { bad = E_MACHINE; goto done; }
                    }
                }
            for (int j = 0; j < n; j++)
                for (int a = 0; a < 3; a++) {
                    if (cur[j].v[a] == 0) continue;
                    for (int b = a + 1; b < 3; b++) {
                        if (cur[j].v[b] == 0) continue;
                        int ea = s[j][a] + cur[j].v[a], eb = s[j][b] + cur[j].v[b];
                        if (s[j][a] < eb && s[j][b] < ea) { bad = E_JOB; goto done; }
                    }
                }
            nN++;
        } else {
            fwrite(inst_begin, 1, (size_t)(inst_end - inst_begin), uout);
            fputc('\n', uout);
            nU++;
        }
        hist[((size_t)n * (K + 1) + om) * (LMAXV + 1) + L]++;
        memcpy(prev, cur, sizeof(Job) * n);
        nprev = n;
    done:
        if (bad >= 0) {
            errs[bad]++; nbad++;
            if (printed < 20) { fprintf(stderr, "FAIL[%s] line %lld: %s\n", ename[bad], lines, line); printed++; }
        }
    }
    fclose(uout);
    FILE *hf = fopen(argv[6], "w");
    if (!hf) { perror("HIST_OUT"); return 2; }
    for (int n = 1; n <= N; n++)
        for (int o = 0; o <= K; o++)
            for (int L = 0; L <= LMAXV; L++) {
                long long c = hist[((size_t)n * (K + 1) + o) * (LMAXV + 1) + L];
                if (c) fprintf(hf, "%d %d %d %lld\n", n, o, L, c);
            }
    fclose(hf);
    printf("{\"class\": [%d, %d, %lld, %lld], \"lines\": %lld, \"normal_certified\": %lld, \"unresolved\": %lld, "
           "\"bad_lines\": %lld, \"errors\": {", N, K, NUM, DEN, lines, nN, nU, nbad);
    for (int e = 0; e < E_NUM; e++) printf("%s\"%s\": %lld", e ? ", " : "", ename[e], errs[e]);
    printf("}, \"fnv1a64_stream\": \"%016llx\", \"fnv1a64_instances\": \"%016llx\"}\n", h_all, h_inst);
    return nbad ? 1 : 0;
}
