/* Independent exact checker for IRDCS non-existence proofs.
 * C99 + GMP (mpq_t). Written from the specification only.
 * Usage: probe_check_c proof.json
 * Prints "VALID" (exit 0) or the first failure (exit 1).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <gmp.h>

/* ---------------- tiny JSON reader ---------------- */
typedef enum { J_NULL, J_BOOL, J_NUM, J_STR, J_ARR, J_OBJ } jtype;
typedef struct jval jval;
struct jval {
    jtype t;
    char *s;          /* string value or raw number text */
    int b;
    size_t n;         /* number of children */
    char **keys;      /* for objects */
    jval **items;     /* children */
};

static const char *src; static size_t pos, srclen;

static void die(const char *msg) { printf("INVALID: %s\n", msg); exit(1); }
static void jdie(const char *msg) { printf("INVALID: JSON parse error at byte %zu: %s\n", pos, msg); exit(1); }

static void ws(void) { while (pos < srclen && (src[pos]==' '||src[pos]=='\t'||src[pos]=='\n'||src[pos]=='\r')) pos++; }

static char *parse_string(void) {
    if (src[pos] != '"') jdie("expected string");
    pos++;
    size_t cap = 16, len = 0; char *out = malloc(cap);
    for (;;) {
        if (pos >= srclen) jdie("unterminated string");
        char c = src[pos++];
        if (c == '"') break;
        if ((unsigned char)c < 0x20) jdie("control char in string");
        if (c == '\\') {
            if (pos >= srclen) jdie("bad escape");
            char e = src[pos++];
            switch (e) {
                case '"': c='"'; break; case '\\': c='\\'; break; case '/': c='/'; break;
                case 'b': c='\b'; break; case 'f': c='\f'; break; case 'n': c='\n'; break;
                case 'r': c='\r'; break; case 't': c='\t'; break;
                case 'u': {
                    /* only ASCII escapes supported; anything else rejected */
                    if (pos + 4 > srclen) jdie("bad \\u");
                    unsigned v = 0;
                    for (int i = 0; i < 4; i++) {
                        char h = src[pos++]; v <<= 4;
                        if (h>='0'&&h<='9') v |= h-'0'; else if (h>='a'&&h<='f') v |= h-'a'+10;
                        else if (h>='A'&&h<='F') v |= h-'A'+10; else jdie("bad hex");
                    }
                    if (v == 0 || v > 0x7f) jdie("non-ASCII \\u escape unsupported");
                    c = (char)v; break;
                }
                default: jdie("bad escape");
            }
        }
        if (len + 1 >= cap) { cap *= 2; out = realloc(out, cap); }
        out[len++] = c;
    }
    out[len] = 0;
    return out;
}

static jval *parse_value(int depth);

static jval *newv(jtype t) { jval *v = calloc(1, sizeof *v); v->t = t; return v; }
static void push(jval *v, char *key, jval *child, size_t *cap) {
    if (v->n == *cap) {
        *cap = *cap ? *cap * 2 : 8;
        v->items = realloc(v->items, *cap * sizeof(jval*));
        if (v->t == J_OBJ) v->keys = realloc(v->keys, *cap * sizeof(char*));
    }
    if (v->t == J_OBJ) v->keys[v->n] = key;
    v->items[v->n++] = child;
}

static jval *parse_value(int depth) {
    if (depth > 64) jdie("nesting too deep");
    ws();
    if (pos >= srclen) jdie("unexpected end");
    char c = src[pos];
    if (c == '{') {
        jval *v = newv(J_OBJ); size_t cap = 0; pos++; ws();
        if (src[pos] == '}') { pos++; return v; }
        for (;;) {
            ws(); char *k = parse_string(); ws();
            if (src[pos] != ':') jdie("expected ':'");
            pos++;
            jval *ch = parse_value(depth + 1);
            push(v, k, ch, &cap);
            ws();
            if (src[pos] == ',') { pos++; continue; }
            if (src[pos] == '}') { pos++; break; }
            jdie("expected ',' or '}'");
        }
        return v;
    }
    if (c == '[') {
        jval *v = newv(J_ARR); size_t cap = 0; pos++; ws();
        if (src[pos] == ']') { pos++; return v; }
        for (;;) {
            jval *ch = parse_value(depth + 1);
            push(v, NULL, ch, &cap);
            ws();
            if (src[pos] == ',') { pos++; continue; }
            if (src[pos] == ']') { pos++; break; }
            jdie("expected ',' or ']'");
        }
        return v;
    }
    if (c == '"') { jval *v = newv(J_STR); v->s = parse_string(); return v; }
    if (!strncmp(src + pos, "true", 4)) { pos += 4; jval *v = newv(J_BOOL); v->b = 1; return v; }
    if (!strncmp(src + pos, "false", 5)) { pos += 5; return newv(J_BOOL); }
    if (!strncmp(src + pos, "null", 4)) { pos += 4; return newv(J_NULL); }
    if (c == '-' || (c >= '0' && c <= '9')) {
        size_t st = pos;
        if (src[pos] == '-') pos++;
        while (pos < srclen && ((src[pos]>='0'&&src[pos]<='9')||src[pos]=='.'||src[pos]=='e'||src[pos]=='E'||src[pos]=='+'||src[pos]=='-')) pos++;
        jval *v = newv(J_NUM);
        v->s = malloc(pos - st + 1); memcpy(v->s, src + st, pos - st); v->s[pos - st] = 0;
        return v;
    }
    jdie("unexpected character");
    return NULL;
}

/* Strict object lookup: rejects duplicate keys. */
static jval *get(const jval *o, const char *key) {
    jval *r = NULL;
    for (size_t i = 0; i < o->n; i++)
        if (!strcmp(o->keys[i], key)) { if (r) { char b[256]; snprintf(b, sizeof b, "duplicate key \"%s\"", key); die(b);} r = o->items[i]; }
    return r;
}
static void check_no_dup_keys(const jval *o) {
    for (size_t i = 0; i < o->n; i++) get(o, o->keys[i]);
}

/* Canonical decimal integer: -?(0|[1-9][0-9]*), fitting in a long, |v| < 1e9 */
static int parse_int_str(const char *s, long *out) {
    const char *p = s; int neg = 0;
    if (*p == '-') { neg = 1; p++; }
    if (!*p) return 0;
    if (p[0] == '0' && p[1]) return 0;
    long v = 0; int digs = 0;
    for (; *p; p++) { if (*p < '0' || *p > '9') return 0; v = v * 10 + (*p - '0'); if (++digs > 9) return 0; }
    *out = neg ? -v : v;
    return 1;
}
static long jint(const jval *v, const char *what) {
    long x; char b[256];
    if (!v || v->t != J_NUM || !parse_int_str(v->s, &x)) { snprintf(b, sizeof b, "%s is not an integer", what); die(b); }
    return x;
}

/* Rational string: -?[0-9]+(/[0-9]+)?, denominator nonzero. */
static int parse_rat(const char *s, mpq_t q) {
    const char *p = s; if (*p == '-') p++;
    if (!(*p >= '0' && *p <= '9')) return 0;
    while (*p >= '0' && *p <= '9') p++;
    if (*p == '/') {
        p++; const char *d = p; int nz = 0;
        if (!(*p >= '0' && *p <= '9')) return 0;
        while (*p >= '0' && *p <= '9') { if (*p != '0') nz = 1; p++; }
        (void)d;
        if (!nz) return 0;
    }
    if (*p) return 0;
    if (mpq_set_str(q, s, 10) != 0) return 0;
    if (mpz_sgn(mpq_denref(q)) == 0) return 0;
    mpq_canonicalize(q);
    return 1;
}

/* ---------------- problem ---------------- */
static long N, M;
static unsigned char *elim;   /* elim[r*(N+1)+d] */
#define EL(r,d) elim[(size_t)(r)*(N+1)+(d)]

static int valid_class(long r, long d) {
    return d >= M && d >= 1 && d <= N - 1 && r >= 1 && r <= d && r + d <= N;
}

/* Check witness W for residual problem.
 * inU[x]=1 for x in U. If exD>0: allowed classes exclude modulus exD and must be disjoint from C(exR,exD).
 * Returns NULL on success, else static error message. */
static char errbuf[512];
static const char *check_witness(const jval *W, const unsigned char *inU, long exR, long exD) {
    if (!W || W->t != J_OBJ) return "witness is not an object";
    check_no_dup_keys(W);
    jval *leaf = get(W, "leaf");
    if (!leaf || leaf->t != J_STR) return "witness has no string 'leaf'";
    unsigned char *inC = calloc(N + 1, 1);
    if (exD > 0) for (long x = exR; x <= N; x += exD) inC[x] = 1;

    if (!strcmp(leaf->s, "no_class_for_point")) {
        if (W->n != 2) { free(inC); return "no_class_for_point witness has unexpected extra keys"; }
        long x = jint(get(W, "point"), "point");
        if (x < 1 || x > N || !inU[x]) { free(inC); snprintf(errbuf, sizeof errbuf, "point %ld not in U", x); return errbuf; }
        for (long d = (M > 1 ? M : 1); d <= N - 1; d++) {
            long r = ((x - 1) % d) + 1;          /* least element of x's class mod d */
            if (!valid_class(r, d)) continue;
            if (EL(r, d)) continue;
            if (exD > 0) {
                if (d == exD) continue;
                int dis = 1;
                for (long y = r; y <= N; y += d) if (inC[y]) { dis = 0; break; }
                if (!dis) continue;
            }
            free(inC);
            snprintf(errbuf, sizeof errbuf, "point %ld is covered by allowed class (%ld,%ld)", x, r, d);
            return errbuf;
        }
        free(inC);
        return NULL;
    }
    if (!strcmp(leaf->s, "exact_lp_dual")) {
        if (W->n != 2) { free(inC); return "exact_lp_dual witness has unexpected extra keys"; }
        jval *w = get(W, "w");
        if (!w || w->t != J_OBJ) { free(inC); return "w is not an object"; }
        mpq_t *wt = malloc((N + 1) * sizeof(mpq_t));
        unsigned char *seen = calloc(N + 1, 1);
        for (long x = 0; x <= N; x++) mpq_init(wt[x]);
        const char *err = NULL;
        for (size_t i = 0; i < w->n && !err; i++) {
            long x;
            if (!parse_int_str(w->keys[i], &x) || x < 1 || x > N) { snprintf(errbuf, sizeof errbuf, "bad weight key \"%s\"", w->keys[i]); err = errbuf; break; }
            if (!inU[x]) { snprintf(errbuf, sizeof errbuf, "weight key %ld not in U", x); err = errbuf; break; }
            if (seen[x]) { snprintf(errbuf, sizeof errbuf, "duplicate weight key %ld", x); err = errbuf; break; }
            seen[x] = 1;
            if (w->items[i]->t != J_STR || !parse_rat(w->items[i]->s, wt[x])) { snprintf(errbuf, sizeof errbuf, "bad rational for key %ld", x); err = errbuf; break; }
        }
        if (!err) for (long x = 1; x <= N; x++) if (inU[x] && !seen[x]) { snprintf(errbuf, sizeof errbuf, "missing weight for point %ld of U", x); err = errbuf; break; }
        if (!err) {
            mpq_t lhs, rhs, s, best; int have;
            mpq_inits(lhs, rhs, s, best, NULL);
            for (long x = 1; x <= N; x++) if (inU[x]) mpq_add(lhs, lhs, wt[x]);
            for (long d = (M > 1 ? M : 1); d <= N - 1; d++) {
                if (exD > 0 && d == exD) continue;
                have = 0;
                for (long r = 1; r <= d && r + d <= N; r++) {
                    if (EL(r, d)) continue;
                    int ok = 1;
                    mpq_set_ui(s, 0, 1);
                    for (long y = r; y <= N; y += d) {
                        if (exD > 0 && inC[y]) { ok = 0; break; }
                        mpq_add(s, s, wt[y]);
                    }
                    if (!ok) continue;
                    if (!have || mpq_cmp(s, best) > 0) { mpq_set(best, s); have = 1; }
                }
                if (have && mpq_sgn(best) > 0) mpq_add(rhs, rhs, best);
            }
            if (mpq_cmp(lhs, rhs) <= 0) {
                char *a = mpq_get_str(NULL, 10, lhs), *b = mpq_get_str(NULL, 10, rhs);
                snprintf(errbuf, sizeof errbuf, "LP dual inequality fails: sum_U w = %.200s <= %.200s", a, b);
                free(a); free(b);
                err = errbuf;
            }
            mpq_clears(lhs, rhs, s, best, NULL);
        }
        for (long x = 0; x <= N; x++) mpq_clear(wt[x]);
        free(wt); free(seen); free(inC);
        return err;
    }
    free(inC);
    snprintf(errbuf, sizeof errbuf, "unknown leaf type \"%.100s\"", leaf->s);
    return errbuf;
}

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s proof.json\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { printf("INVALID: cannot open file\n"); return 1; }
    fseek(f, 0, SEEK_END); long L = ftell(f); fseek(f, 0, SEEK_SET);
    char *buf = malloc(L + 1);
    if (fread(buf, 1, L, f) != (size_t)L) { printf("INVALID: read error\n"); return 1; }
    buf[L] = 0; fclose(f);
    src = buf; srclen = L; pos = 0;
    jval *root = parse_value(0);
    ws(); if (pos != srclen) jdie("trailing data");
    if (root->t != J_OBJ) die("root is not an object");
    check_no_dup_keys(root);

    N = jint(get(root, "n"), "n");
    M = jint(get(root, "M"), "M");
    if (N < 1 || N > 100000) die("n out of supported range");
    jval *claim = get(root, "claim");
    if (!claim || claim->t != J_STR) die("missing claim string");
    jval *steps = get(root, "steps");
    if (!steps || steps->t != J_ARR) die("steps is not an array");
    jval *fin = get(root, "final");
    if (!fin) die("missing final witness");
    for (size_t i = 0; i < root->n; i++) {
        const char *k = root->keys[i];
        if (strcmp(k,"n") && strcmp(k,"M") && strcmp(k,"claim") && strcmp(k,"steps") && strcmp(k,"final")) {
            char b[256]; snprintf(b, sizeof b, "unexpected top-level key \"%.100s\"", k); die(b);
        }
    }
    fprintf(stderr, "n=%ld M=%ld steps=%zu claim=\"%s\"\n", N, M, steps->n, claim->s);

    elim = calloc((size_t)(N + 1) * (N + 1), 1);
    unsigned char *inU = malloc(N + 1);

    for (size_t k = 0; k < steps->n; k++) {
        jval *st = steps->items[k];
        char b[700];
        if (st->t != J_OBJ) { snprintf(b, sizeof b, "step %zu is not an object", k); die(b); }
        check_no_dup_keys(st);
        if (st->n != 2) { snprintf(b, sizeof b, "step %zu has unexpected keys", k); die(b); }
        jval *e = get(st, "eliminate");
        if (!e || e->t != J_ARR || e->n != 2) { snprintf(b, sizeof b, "step %zu: bad eliminate", k); die(b); }
        long r = jint(e->items[0], "eliminate r"), d = jint(e->items[1], "eliminate d");
        if (!valid_class(r, d)) { snprintf(b, sizeof b, "step %zu: (%ld,%ld) is not a valid class", k, r, d); die(b); }
        if (EL(r, d)) { snprintf(b, sizeof b, "step %zu: (%ld,%ld) already eliminated", k, r, d); die(b); }
        for (long x = 0; x <= N; x++) inU[x] = (x >= 1);
        for (long x = r; x <= N; x += d) inU[x] = 0;
        const char *err = check_witness(get(st, "why"), inU, r, d);
        if (err) { snprintf(b, sizeof b, "step %zu eliminating (%ld,%ld): %s", k, r, d, err); die(b); }
        EL(r, d) = 1;
    }
    for (long x = 0; x <= N; x++) inU[x] = (x >= 1);
    const char *err = check_witness(fin, inU, 0, 0);
    if (err) { char b[700]; snprintf(b, sizeof b, "final: %s", err); die(b); }
    printf("VALID\n");
    return 0;
}
