/*
 * hubsieve.c -- quadratic-residue pair sieve for the P02 hub search (src/p02/hub.py).
 *
 * Build (hub.py does this on first use, into $TMPDIR/p02_hubsieve_<sha16>, keyed by the SHA-256
 * of this file, the flags and the machine; a new build must pass --selftest before use):
 *     gcc -O2 -std=gnu99 -pthread -o hubsieve src/p02/hubsieve.c
 * No -march=native: a cached binary must run on every CPU of the architecture (a VM may be
 * restored on another host type), and -march=native was measured to give no speed-up (the
 * scan is bound by memory and by the early exit; the code has no intrinsics).
 *
 * Problem.  N rationals u_i = p_i/q_i (lowest terms, q_i > 0) are given through their
 * residues modulo K odd primes l_1..l_K < 256.  List every pair i < j that passes
 *
 *     for every k:  Z_ij = (p_i p_j + q_i q_j) q_i q_j  is 0 or a nonzero square mod l_k.
 *
 * Soundness (why no true pair is ever dropped).  u_i u_j + 1 = Z_ij / (q_i q_j)^2, so
 * u_i u_j + 1 is the square of a rational iff the integer Z_ij is a perfect square (a
 * rational whose square is an integer is an integer).  A perfect square m^2 is 0 or a
 * nonzero quadratic residue modulo every prime.  So every pair with u_i u_j + 1 a
 * rational square (0 included) passes at every prime, whatever the residues are.
 *
 * Residue classes.  For each point and prime the caller passes one byte
 *     r = p q^{-1} mod l   in [0, l-1]   if l does not divide q,
 *     r = l                              if l divides q  ("infinity").
 * The pass test depends only on the two classes (s, t):
 *   * s = l or t = l: l divides q_i q_j, so Z_ij = 0 mod l: PASS (the "0 counts as a
 *     square" rule; this is the case the soundness argument needs, never a rejection);
 *   * otherwise Z_ij = (q_i q_j)^2 (s t + 1) mod l, and (q_i q_j)^2 is a nonzero square,
 *     so PASS iff s t + 1 is 0 or a nonzero square mod l.  In particular s = 0 or t = 0
 *     always passes (s t + 1 = 1), as does s t + 1 = 0 (the numerator p_i p_j + q_i q_j
 *     divisible by l).
 * Only classes s in 1..l-1 of the first point can reject anything.
 *
 * Algorithm.  For every prime k and every class s in 1..l_k-1 that occurs, a bitset over
 * all N points marks the j that pass against s.  For a point i the candidates j > i are
 * the AND, over the primes with a rejecting class s_k(i), of those bitsets.  The AND is
 * evaluated one 64-bit word (64 candidates j) at a time and stops as soon as the word is
 * zero (early rejection; a random pair passes a prime with probability about 1/2, so a
 * word dies after about 7-9 primes).  The candidates j are processed in blocks of BW words
 * so that the bitsets of one block stay in cache.  Work is O(N^2 / 64 * primes-per-word).
 * Up to 2 threads split the points i (i = tid mod threads) within each block.
 *
 * Input file (little-endian):
 *     char   magic[8]      "P02HUBR1"
 *     uint32 N, K
 *     uint32 primes[K]      odd primes, 3 <= l < 256, distinct
 *     uint8  res[N*K]       res[i*K + k] in [0, primes[k]] as above
 * Output file:
 *     char   magic[8]      "P02HUBP1"
 *     uint64 M
 *     M x (uint32 i, uint32 j), i < j, sorted by (i, j)
 * stdout: one line "HUBSIEVE_SUMMARY {json}".
 *
 * Usage:  hubsieve IN OUT [--threads 1|2] [--block-words BW]
 *         hubsieve --selftest          (compares the bitset sieve with a direct per-pair
 *                                       evaluation on random data; exit 0 iff equal)
 * Exit status: 0 ok, 1 selftest failure, 2 usage / input / output error, 3 out of memory.
 */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXK 64
#define MAXP 256

static uint32_t N, K;
static uint32_t primes[MAXK];
static uint8_t *res;                 /* N*K */
static uint8_t qr[MAXK][MAXP];       /* qr[k][z] = 1 iff z is 0 or a square mod primes[k] */
static int64_t bidx[MAXK][MAXP];     /* bitset index of class s at prime k, or -1 (no bitset) */
static uint64_t *bits;               /* nbitsets * W words */
static size_t W;                     /* words per bitset */
static size_t nbitsets;
static size_t BW = 256;              /* block size in words */
static int nthreads = 1;

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}

static void die(int code, const char *msg) {
    fprintf(stderr, "hubsieve: %s\n", msg);
    exit(code);
}

static void *xmalloc(size_t n) {
    void *p = malloc(n ? n : 1);
    if (!p) die(3, "out of memory");
    return p;
}

static int is_odd_prime(uint32_t l) {
    if (l < 3 || l % 2 == 0) return 0;
    for (uint32_t d = 3; d * d <= l; d += 2)
        if (l % d == 0) return 0;
    return 1;
}

/* pass(s, t) at prime k: the rule of the header comment, evaluated directly */
static inline int pass_direct(uint32_t k, uint32_t s, uint32_t t) {
    uint32_t l = primes[k];
    if (s == l || t == l) return 1;
    return qr[k][(s * t + 1) % l];
}

static void build_tables(void) {
    for (uint32_t k = 0; k < K; k++) {
        uint32_t l = primes[k];
        memset(qr[k], 0, sizeof qr[k]);
        for (uint32_t z = 0; z < l; z++) qr[k][(z * z) % l] = 1;
    }
}

static void build_bitsets(void) {
    W = ((size_t)N + 63) / 64;
    /* which rejecting classes occur? */
    static uint8_t occurs[MAXK][MAXP];
    memset(occurs, 0, sizeof occurs);
    for (uint32_t i = 0; i < N; i++)
        for (uint32_t k = 0; k < K; k++) occurs[k][res[(size_t)i * K + k]] = 1;
    nbitsets = 0;
    for (uint32_t k = 0; k < K; k++) {
        for (uint32_t s = 0; s < MAXP; s++) bidx[k][s] = -1;
        for (uint32_t s = 1; s < primes[k]; s++)
            if (occurs[k][s]) bidx[k][s] = (int64_t)nbitsets++;
    }
    size_t words = nbitsets * W;
    bits = (uint64_t *)xmalloc((words ? words : 1) * sizeof(uint64_t));
    memset(bits, 0, (words ? words : 1) * sizeof(uint64_t));
    /* one column of the residue table at a time (sequential access), 64 bits per store */
    uint8_t *col = (uint8_t *)xmalloc((size_t)N + 1);
    for (uint32_t k = 0; k < K; k++) {
        uint32_t l = primes[k];
        for (uint32_t j = 0; j < N; j++) col[j] = res[(size_t)j * K + k];
        for (uint32_t s = 1; s < l; s++) {
            if (bidx[k][s] < 0) continue;
            uint8_t row[MAXP];
            for (uint32_t t = 0; t <= l; t++) row[t] = (uint8_t)pass_direct(k, s, t);
            uint64_t *B = bits + (size_t)bidx[k][s] * W;
            for (size_t w = 0; w < W; w++) {
                size_t j0 = w * 64, jn = (size_t)N - j0 < 64 ? (size_t)N - j0 : 64;
                uint64_t word = 0;
                for (size_t b = 0; b < jn; b++) word |= (uint64_t)row[col[j0 + b]] << b;
                B[w] = word;
            }
        }
    }
    free(col);
}

typedef struct {
    int tid;
    uint64_t *out;       /* pairs as (i << 32) | j */
    size_t n, cap;
    uint64_t word_ands;  /* number of 64-bit AND steps (work measure) */
} job_t;

static void push(job_t *J, uint64_t v) {
    if (J->n == J->cap) {
        size_t nc = J->cap ? 2 * J->cap : 4096;
        uint64_t *p = (uint64_t *)realloc(J->out, nc * sizeof(uint64_t));
        if (!p) die(3, "out of memory (pair buffer)");
        J->out = p;
        J->cap = nc;
    }
    J->out[J->n++] = v;
}

static void *worker(void *arg) {
    job_t *J = (job_t *)arg;
    const uint64_t *act[MAXK];
    uint64_t lastmask = (N % 64) ? ((1ULL << (N % 64)) - 1) : ~0ULL;
    for (size_t b0 = 0; b0 < W; b0 += BW) {
        size_t b1 = b0 + BW < W ? b0 + BW : W;
        uint64_t umax64 = (uint64_t)b1 * 64;
        uint32_t umax = umax64 < N ? (uint32_t)umax64 : N;      /* i < j <= 64*b1 - 1 */
        for (uint32_t i = (uint32_t)J->tid; i < umax; i += (uint32_t)nthreads) {
            size_t wfirst = ((size_t)i + 1) >> 6;
            if (wfirst >= b1) continue;
            size_t w0 = wfirst < b0 ? b0 : wfirst;
            int na = 0;
            const uint8_t *ri = res + (size_t)i * K;
            for (uint32_t k = 0; k < K; k++) {
                int64_t bi = bidx[k][ri[k]];
                if (bi >= 0) act[na++] = bits + (size_t)bi * W;
            }
            uint64_t ands = 0;
            for (size_t w = w0; w < b1; w++) {
                uint64_t x = ~0ULL;
                if (w == wfirst) x <<= (((uint64_t)i + 1) & 63);
                if (w == W - 1) x &= lastmask;
                for (int a = 0; a < na && x; a++) {
                    x &= act[a][w];
                    ands++;
                }
                while (x) {
                    int bit = __builtin_ctzll(x);
                    x &= x - 1;
                    push(J, ((uint64_t)i << 32) | (uint64_t)(w * 64 + (size_t)bit));
                }
            }
            J->word_ands += ands;
        }
    }
    return NULL;
}

static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return x < y ? -1 : x > y;
}

/* run the sieve on the global data; returns a sorted array of pairs (i<<32|j) */
static uint64_t *run_sieve(size_t *m_out, double *t_build, double *t_scan, uint64_t *ands_out) {
    double t0 = now();
    build_tables();
    build_bitsets();
    double t1 = now();
    job_t jobs[2];
    pthread_t th[2];
    memset(jobs, 0, sizeof jobs);
    for (int t = 0; t < nthreads; t++) jobs[t].tid = t;
    if (nthreads == 1) {
        worker(&jobs[0]);
    } else {
        for (int t = 0; t < nthreads; t++)
            if (pthread_create(&th[t], NULL, worker, &jobs[t])) die(3, "pthread_create failed");
        for (int t = 0; t < nthreads; t++) pthread_join(th[t], NULL);
    }
    size_t m = 0;
    uint64_t ands = 0;
    for (int t = 0; t < nthreads; t++) {
        m += jobs[t].n;
        ands += jobs[t].word_ands;
    }
    uint64_t *all = (uint64_t *)xmalloc((m ? m : 1) * sizeof(uint64_t));
    size_t pos = 0;
    for (int t = 0; t < nthreads; t++) {
        if (jobs[t].n) memcpy(all + pos, jobs[t].out, jobs[t].n * sizeof(uint64_t));
        pos += jobs[t].n;
        free(jobs[t].out);
    }
    qsort(all, m, sizeof(uint64_t), cmp_u64);
    double t2 = now();
    *m_out = m;
    *t_build = t1 - t0;
    *t_scan = t2 - t1;
    *ands_out = ands;
    return all;
}

static int read_all(FILE *f, void *buf, size_t n) {
    return fread(buf, 1, n, f) == n;
}

static uint32_t rd32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static void wr32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24);
}

static void load_input(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) die(2, "cannot open input");
    uint8_t hdr[16];
    if (!read_all(f, hdr, 16) || memcmp(hdr, "P02HUBR1", 8) != 0) die(2, "bad input header");
    N = rd32(hdr + 8);
    K = rd32(hdr + 12);
    if (K < 1 || K > MAXK) die(2, "K out of range (1..64)");
    if (N >= 0xFFFFFFFFu) die(2, "N too large");
    for (uint32_t k = 0; k < K; k++) {
        uint8_t b[4];
        if (!read_all(f, b, 4)) die(2, "truncated prime list");
        primes[k] = rd32(b);
        if (primes[k] >= MAXP || !is_odd_prime(primes[k])) die(2, "primes must be odd primes < 256");
        for (uint32_t k2 = 0; k2 < k; k2++)
            if (primes[k2] == primes[k]) die(2, "repeated prime");
    }
    res = (uint8_t *)xmalloc((size_t)N * K + 1);
    if (!read_all(f, res, (size_t)N * K)) die(2, "truncated residue table");
    uint8_t extra;
    if (fread(&extra, 1, 1, f) != 0) die(2, "trailing data after the residue table");
    fclose(f);
    for (uint32_t i = 0; i < N; i++)
        for (uint32_t k = 0; k < K; k++)
            if (res[(size_t)i * K + k] > primes[k]) die(2, "residue out of range");
}

static void write_output(const char *path, const uint64_t *pairs, size_t m) {
    size_t tmplen = strlen(path) + 16;
    char *tmp = (char *)xmalloc(tmplen);
    snprintf(tmp, tmplen, "%s.tmp", path);
    FILE *f = fopen(tmp, "wb");
    if (!f) die(2, "cannot open output");
    uint8_t hdr[16];
    memcpy(hdr, "P02HUBP1", 8);
    uint64_t mm = (uint64_t)m;
    for (int b = 0; b < 8; b++) hdr[8 + b] = (uint8_t)(mm >> (8 * b));
    if (fwrite(hdr, 1, 16, f) != 16) die(2, "write error");
    uint8_t buf[8 * 4096];
    size_t fill = 0;
    for (size_t t = 0; t < m; t++) {
        wr32(buf + fill, (uint32_t)(pairs[t] >> 32));
        wr32(buf + fill + 4, (uint32_t)(pairs[t] & 0xFFFFFFFFu));
        fill += 8;
        if (fill == sizeof buf) {
            if (fwrite(buf, 1, fill, f) != fill) die(2, "write error");
            fill = 0;
        }
    }
    if (fill && fwrite(buf, 1, fill, f) != fill) die(2, "write error");
    if (fflush(f) != 0 || fclose(f) != 0) die(2, "write error");
    if (rename(tmp, path) != 0) die(2, "rename failed");
    free(tmp);
}

/* ---- self-test: bitset sieve vs direct per-pair evaluation on random data ---- */
static uint64_t rng_state = 0x9E3779B97F4A7C15ULL;
static uint64_t rng(void) {
    rng_state ^= rng_state << 13;
    rng_state ^= rng_state >> 7;
    rng_state ^= rng_state << 17;
    return rng_state;
}

static int selftest(void) {
    static const uint32_t P[] = {3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
                                 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131,
                                 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197,
                                 199, 211, 223, 227, 229, 233, 239, 241, 251};
    int fails = 0;
    uint32_t sizes[] = {1, 2, 63, 64, 65, 127, 129, 700, 1500};
    for (int rep = 0; rep < 9; rep++) {
        for (int kk = 1; kk <= 3; kk++) {
            N = sizes[rep];
            K = kk == 1 ? 1 : (kk == 2 ? 6 : 12);
            /* distinct primes by construction: 5k mod 53 is injective on k < 53 */
            for (uint32_t k = 0; k < K; k++) primes[k] = P[(k * 5 + (uint32_t)rep) % 53];
            res = (uint8_t *)xmalloc((size_t)N * K + 1);
            for (uint32_t i = 0; i < N; i++)
                for (uint32_t k = 0; k < K; k++) {
                    uint64_t r = rng();
                    /* bias towards the special classes 0 and infinity */
                    res[(size_t)i * K + k] = (uint8_t)((r & 7) == 0 ? primes[k] : ((r & 7) == 1 ? 0 : (r >> 8) % primes[k]));
                }
            for (int thr = 1; thr <= 2; thr++) {
                nthreads = thr;
                for (int bwc = 0; bwc < 2; bwc++) {
                    BW = bwc ? 1 : 256;
                    size_t m;
                    double tb, ts;
                    uint64_t ands;
                    uint64_t *got = run_sieve(&m, &tb, &ts, &ands);
                    size_t pos = 0;
                    for (uint32_t i = 0; i < N; i++)
                        for (uint32_t j = i + 1; j < N; j++) {
                            int ok = 1;
                            for (uint32_t k = 0; k < K && ok; k++)
                                ok = pass_direct(k, res[(size_t)i * K + k], res[(size_t)j * K + k]);
                            if (ok) {
                                if (pos >= m || got[pos] != (((uint64_t)i << 32) | j)) fails++;
                                else pos++;
                            }
                        }
                    if (pos != m) fails++;
                    free(got);
                    free(bits);
                }
            }
            free(res);
        }
    }
    printf("HUBSIEVE_SELFTEST {\"failures\": %d}\n", fails);
    return fails ? 1 : 0;
}

int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "--selftest") == 0) return selftest();
    if (argc < 3) die(2, "usage: hubsieve IN OUT [--threads 1|2] [--block-words BW] | --selftest");
    const char *in = argv[1], *outp = argv[2];
    for (int a = 3; a < argc; a++) {
        if (strcmp(argv[a], "--threads") == 0 && a + 1 < argc) {
            nthreads = atoi(argv[++a]);
            if (nthreads < 1 || nthreads > 2) die(2, "--threads must be 1 or 2");
        } else if (strcmp(argv[a], "--block-words") == 0 && a + 1 < argc) {
            long v = atol(argv[++a]);
            if (v < 1 || v > (1L << 24)) die(2, "--block-words out of range");
            BW = (size_t)v;
        } else {
            die(2, "unknown option");
        }
    }
    load_input(in);
    size_t m;
    double tb, ts;
    uint64_t ands;
    uint64_t *pairs = run_sieve(&m, &tb, &ts, &ands);
    write_output(outp, pairs, m);
    double total_pairs = (double)N * ((double)N - 1) / 2;
    printf("HUBSIEVE_SUMMARY {\"N\": %u, \"K\": %u, \"threads\": %d, \"block_words\": %zu, "
           "\"bitsets\": %zu, \"bitset_bytes\": %zu, \"pairs_total\": %.0f, \"survivors\": %zu, "
           "\"word_ands\": %llu, \"seconds_build\": %.6f, \"seconds_scan\": %.6f, "
           "\"pairs_per_second\": %.1f}\n",
           N, K, nthreads, BW, nbitsets, nbitsets * W * sizeof(uint64_t), total_pairs, m,
           (unsigned long long)ands, tb, ts, ts > 0 ? total_pairs / ts : 0.0);
    free(pairs);
    free(bits);
    free(res);
    return 0;
}
