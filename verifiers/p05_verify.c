/*
 * p05_verify.c -- independent C verifier for P05 certificates.
 *
 * Written from the definition alone.  It shares no code with p05_verify.py
 * or with anything under src/p05/.
 *
 * Definition.  A cover of length n is a finite set of congruences
 * x == a_i (mod m_i) with pairwise distinct moduli, such that every x in
 * {1..n} satisfies exactly one congruence and every congruence is satisfied
 * by at least H integers of {1..n}.  P05: H = 2 and every modulus >= 3.
 *
 * Certificate: {"n": N, "classes": [[a, m], ...], ...extra keys ignored}
 *
 * Build:  gcc -O2 -Wall -Wextra -o p05_verify verifiers/p05_verify.c
 * Usage:  p05_verify [--min-hits H] [--min-modulus M] [--max-n N]
 *                    [--stream] [--quiet] [--fast] CERT.json | -
 *
 *   --min-hits H     default 2
 *   --min-modulus M  default 3 (must be >= 1)
 *   --max-n N        default 10^9; a larger n gives CANNOT_VERIFY (exit 2)
 *                    unless the certificate is already rejected
 *   --stream         one certificate per line, blank lines skipped
 *   --quiet          with --stream, print only the non-ACCEPT lines
 *   --fast           accepted for compatibility with p05_verify.py; no effect
 *
 * Exit codes: 0 ACCEPT, 1 REJECT, 2 MALFORMED / CANNOT_VERIFY / usage error.
 * In --stream mode the exit code is the worst verdict (2 if no certificate).
 *
 * Algorithm.
 *   1. Own strict JSON parser (RFC 8259): the input must be valid UTF-8, no
 *      NaN/Infinity, no duplicate keys in any object (keys compared after
 *      decoding escapes), nesting depth <= 128.  "n", residues and moduli
 *      must be integer literals (no fraction, no exponent).
 *   2. Integers are kept as decimal digit strings.  n and every modulus must
 *      fit in a signed 64-bit integer, with two exact exceptions: a negative
 *      out-of-range value is < 1, and a positive out-of-range modulus is
 *      > n, so its class has at most one hit (REJECT when H >= 2).
 *      Residues of any size are reduced mod m digit by digit, exactly.
 *   3. Moduli are sorted to find duplicates.
 *   4. Every class is walked through its points t, t+m, ... <= n (t = least
 *      positive member) over two bitsets ("seen once", "seen twice"); the
 *      points walked are the hits, cross-checked against (n-t)/m + 1.
 *      Uncovered and multiply covered x come out of the bitsets.
 */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { CAT_ACCEPT = 0, CAT_REJECT = 1, CAT_MALFORMED = 2, CAT_CANNOT = 3 };
static const char *CAT_NAME[] = {"ACCEPT", "REJECT", "MALFORMED", "CANNOT_VERIFY"};
static int exit_of(int cat) { return cat == CAT_ACCEPT ? 0 : cat == CAT_REJECT ? 1 : 2; }

#define MAX_DEPTH 128
#define MAX_LISTED 20
#define MAX_STORED 64
#define REASON_LEN 240

/* ------------------------------------------------------------ reasons -- */

typedef struct {
    size_t count;
    size_t stored;
    char item[MAX_STORED][REASON_LEN];
} Reasons;

static void add_reason(Reasons *R, const char *fmt, ...)
{
    if (R->stored < MAX_STORED) {
        va_list ap;
        va_start(ap, fmt);
        vsnprintf(R->item[R->stored], REASON_LEN, fmt, ap);
        va_end(ap);
        R->stored++;
    }
    R->count++;
}

/* ------------------------------------------------ integers from JSON -- */

typedef struct {
    int neg;                    /* a '-' sign was present              */
    const unsigned char *dig;   /* digits (no leading zero unless "0") */
    size_t ndig;
    int fits;                   /* value fits in int64_t               */
    int64_t v;                  /* the value, when fits                */
} JInt;

typedef struct {
    JInt a, m;
    int huge;                   /* positive modulus beyond int64       */
    uint64_t r;                 /* a mod m in [0, m)                   */
} Cls;

/* textual form of a JSON integer, shortened if very long */
static const char *jint_str(const JInt *x, char *buf, size_t cap)
{
    size_t k = 0, i;
    if (cap < 48) { buf[0] = 0; return buf; }
    if (x->neg && !(x->ndig == 1 && x->dig[0] == '0')) buf[k++] = '-';
    if (x->ndig <= 30) {
        for (i = 0; i < x->ndig; i++) buf[k++] = (char)x->dig[i];
        buf[k] = 0;
    } else {
        for (i = 0; i < 12; i++) buf[k++] = (char)x->dig[i];
        snprintf(buf + k, cap - k, "...(%zu digits)", x->ndig);
    }
    return buf;
}

/* ------------------------------------------------------------- parser -- */

typedef struct { size_t off, len; } KeyRef;

typedef struct {
    const unsigned char *s;
    size_t len, pos;
    int depth;
    int failed;
    char err[REASON_LEN];
    unsigned char *arena; size_t alen, acap;   /* decoded object keys */
    KeyRef *keys; size_t klen, kcap;
    int have_n, have_classes;
    JInt n;
    Cls *cls; size_t ncls, ccap;
} Parser;

static int fail(Parser *p, const char *fmt, ...)
{
    if (!p->failed) {
        va_list ap;
        int k = snprintf(p->err, REASON_LEN, "at byte %zu: ", p->pos);
        va_start(ap, fmt);
        if (k > 0 && k < REASON_LEN) vsnprintf(p->err + k, REASON_LEN - (size_t)k, fmt, ap);
        va_end(ap);
        p->failed = 1;
    }
    return -1;
}

static void *grow(void *ptr, size_t *cap, size_t need, size_t elem)
{
    size_t c = *cap ? *cap : 64;
    void *q;
    if (need <= *cap) return ptr;
    while (c < need) c *= 2;
    q = realloc(ptr, c * elem);
    if (!q) { fprintf(stderr, "out of memory\n"); exit(2); }
    *cap = c;
    return q;
}

static void arena_put(Parser *p, const unsigned char *b, size_t k)
{
    p->arena = grow(p->arena, &p->acap, p->alen + k, 1);
    memcpy(p->arena + p->alen, b, k);
    p->alen += k;
}

/* Strict UTF-8 (the same set of byte strings Python's strict decoder accepts):
   no overlongs, no surrogates, nothing above U+10FFFF.  Returns the offset of
   the first invalid byte, or (size_t)-1 if the input is valid. */
static size_t utf8_invalid_at(const unsigned char *s, size_t len)
{
    size_t i = 0;
    while (i < len) {
        unsigned c = s[i];
        size_t k;
        unsigned lo = 0x80, hi = 0xBF;
        if (c < 0x80) { i++; continue; }
        if (c >= 0xC2 && c <= 0xDF) k = 1;
        else if (c == 0xE0) { k = 2; lo = 0xA0; }
        else if (c >= 0xE1 && c <= 0xEC) k = 2;
        else if (c == 0xED) { k = 2; hi = 0x9F; }
        else if (c >= 0xEE && c <= 0xEF) k = 2;
        else if (c == 0xF0) { k = 3; lo = 0x90; }
        else if (c >= 0xF1 && c <= 0xF3) k = 3;
        else if (c == 0xF4) { k = 3; hi = 0x8F; }
        else return i;
        if (i + k >= len) return i;                  /* truncated sequence */
        if (s[i + 1] < lo || s[i + 1] > hi) return i;
        {
            size_t j;
            for (j = 2; j <= k; j++)
                if (s[i + j] < 0x80 || s[i + j] > 0xBF) return i;
        }
        i += k + 1;
    }
    return (size_t)-1;
}

static void ws(Parser *p)
{
    while (p->pos < p->len) {
        unsigned char c = p->s[p->pos];
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') p->pos++;
        else break;
    }
}

static int peek(Parser *p) { return p->pos < p->len ? p->s[p->pos] : -1; }

static int hexval(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* 4 hex digits at s[at..at+3]; -1 if not all hex or out of input */
static long hex4(const Parser *p, size_t at)
{
    long v = 0;
    size_t i;
    if (at + 4 > p->len) return -1;
    for (i = 0; i < 4; i++) {
        int h = hexval(p->s[at + i]);
        if (h < 0) return -1;
        v = v * 16 + h;
    }
    return v;
}

static void put_cp(Parser *p, unsigned long cp)   /* UTF-8, surrogates as 3 bytes */
{
    unsigned char b[4];
    size_t k;
    if (cp < 0x80) { b[0] = (unsigned char)cp; k = 1; }
    else if (cp < 0x800) { b[0] = (unsigned char)(0xC0 | (cp >> 6)); b[1] = (unsigned char)(0x80 | (cp & 0x3F)); k = 2; }
    else if (cp < 0x10000) {
        b[0] = (unsigned char)(0xE0 | (cp >> 12)); b[1] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
        b[2] = (unsigned char)(0x80 | (cp & 0x3F)); k = 3;
    } else {
        b[0] = (unsigned char)(0xF0 | (cp >> 18)); b[1] = (unsigned char)(0x80 | ((cp >> 12) & 0x3F));
        b[2] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F)); b[3] = (unsigned char)(0x80 | (cp & 0x3F)); k = 4;
    }
    arena_put(p, b, k);
}

/* At '"'.  If decode, the decoded string is appended to the arena. */
static int parse_string(Parser *p, int decode)
{
    p->pos++;   /* opening quote */
    for (;;) {
        unsigned char c;
        if (p->pos >= p->len) return fail(p, "unterminated string");
        c = p->s[p->pos];
        if (c == '"') { p->pos++; return 0; }
        if (c < 0x20) return fail(p, "control character 0x%02x in string", c);
        if (c != '\\') {
            if (decode) arena_put(p, &p->s[p->pos], 1);
            p->pos++;
            continue;
        }
        if (p->pos + 1 >= p->len) return fail(p, "unterminated escape");
        c = p->s[p->pos + 1];
        if (c == 'u') {
            long cp = hex4(p, p->pos + 2);
            if (cp < 0) return fail(p, "invalid \\u escape");
            p->pos += 6;
            if (cp >= 0xD800 && cp <= 0xDBFF && p->pos + 1 < p->len &&
                p->s[p->pos] == '\\' && p->s[p->pos + 1] == 'u') {
                long lo = hex4(p, p->pos + 2);
                if (lo >= 0xDC00 && lo <= 0xDFFF) {
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                    p->pos += 6;
                }
            }
            if (decode) put_cp(p, (unsigned long)cp);
            continue;
        }
        {
            unsigned char out;
            switch (c) {
            case '"': out = '"'; break;
            case '\\': out = '\\'; break;
            case '/': out = '/'; break;
            case 'b': out = '\b'; break;
            case 'f': out = '\f'; break;
            case 'n': out = '\n'; break;
            case 'r': out = '\r'; break;
            case 't': out = '\t'; break;
            default: return fail(p, "invalid escape");
            }
            if (decode) arena_put(p, &out, 1);
            p->pos += 2;
        }
    }
}

/* JSON number.  *is_int = no fraction and no exponent; then *out is filled. */
static int parse_number(Parser *p, JInt *out, int *is_int)
{
    size_t start;
    int neg = 0;
    *is_int = 1;
    if (peek(p) == '-') { neg = 1; p->pos++; }
    start = p->pos;
    if (peek(p) == '0') p->pos++;
    else if (peek(p) >= '1' && peek(p) <= '9') {
        while (peek(p) >= '0' && peek(p) <= '9') p->pos++;
    } else return fail(p, "invalid number");
    if (out) {
        size_t i;
        uint64_t mag = 0, lim = neg ? (uint64_t)1 << 63 : ((uint64_t)1 << 63) - 1;
        out->neg = neg;
        out->dig = p->s + start;
        out->ndig = p->pos - start;
        out->fits = 1;
        for (i = 0; i < out->ndig; i++) {
            uint64_t d = (uint64_t)(out->dig[i] - '0');
            if (mag > (lim - d) / 10) { out->fits = 0; break; }
            mag = mag * 10 + d;
        }
        if (out->fits)
            out->v = neg ? (mag == ((uint64_t)1 << 63) ? INT64_MIN : -(int64_t)mag) : (int64_t)mag;
        else
            out->v = 0;
    }
    if (peek(p) == '.') {
        *is_int = 0;
        p->pos++;
        if (!(peek(p) >= '0' && peek(p) <= '9')) return fail(p, "invalid number");
        while (peek(p) >= '0' && peek(p) <= '9') p->pos++;
    }
    if (peek(p) == 'e' || peek(p) == 'E') {
        *is_int = 0;
        p->pos++;
        if (peek(p) == '+' || peek(p) == '-') p->pos++;
        if (!(peek(p) >= '0' && peek(p) <= '9')) return fail(p, "invalid number");
        while (peek(p) >= '0' && peek(p) <= '9') p->pos++;
    }
    return 0;
}

static int parse_value(Parser *p);

static int parse_literal(Parser *p, const char *w)
{
    size_t k = strlen(w);
    if (p->pos + k > p->len || memcmp(p->s + p->pos, w, k) != 0) return fail(p, "invalid literal");
    p->pos += k;
    return 0;
}

static const unsigned char *g_arena;
static int cmp_key(const void *x, const void *y)
{
    const KeyRef *a = x, *b = y;
    size_t k = a->len < b->len ? a->len : b->len;
    int c = memcmp(g_arena + a->off, g_arena + b->off, k);
    if (c) return c;
    return (a->len > b->len) - (a->len < b->len);
}

static int parse_integer_field(Parser *p, JInt *out, const char *what)
{
    int is_int;
    int c = peek(p);
    if (!(c == '-' || (c >= '0' && c <= '9'))) return fail(p, "%s is not an integer", what);
    if (parse_number(p, out, &is_int)) return -1;
    if (!is_int) return fail(p, "%s is not an integer", what);
    return 0;
}

static int parse_classes(Parser *p)
{
    if (peek(p) != '[') return fail(p, "\"classes\" is not an array");
    if (++p->depth > MAX_DEPTH) return fail(p, "nesting deeper than %d", MAX_DEPTH);
    p->pos++;
    p->ncls = 0;
    ws(p);
    if (peek(p) == ']') { p->pos++; p->depth--; return 0; }
    for (;;) {
        Cls *c;
        if (peek(p) != '[') return fail(p, "class %zu is not a pair [a, m]", p->ncls);
        if (++p->depth > MAX_DEPTH) return fail(p, "nesting deeper than %d", MAX_DEPTH);
        p->pos++;
        p->cls = grow(p->cls, &p->ccap, p->ncls + 1, sizeof(Cls));
        c = &p->cls[p->ncls];
        memset(c, 0, sizeof *c);
        ws(p);
        if (parse_integer_field(p, &c->a, "a residue")) return -1;
        ws(p);
        if (peek(p) != ',') return fail(p, "class %zu is not a pair [a, m]", p->ncls);
        p->pos++;
        ws(p);
        if (parse_integer_field(p, &c->m, "a modulus")) return -1;
        ws(p);
        if (peek(p) != ']') return fail(p, "class %zu is not a pair [a, m]", p->ncls);
        p->pos++;
        p->depth--;
        p->ncls++;
        ws(p);
        if (peek(p) == ',') { p->pos++; ws(p); continue; }
        if (peek(p) == ']') { p->pos++; p->depth--; return 0; }
        return fail(p, "expected ',' or ']' in \"classes\"");
    }
}

static int parse_object(Parser *p, int top)
{
    size_t kstart = p->klen, astart = p->alen;
    if (++p->depth > MAX_DEPTH) return fail(p, "nesting deeper than %d", MAX_DEPTH);
    p->pos++;   /* '{' */
    ws(p);
    if (peek(p) == '}') { p->pos++; p->depth--; return 0; }
    for (;;) {
        KeyRef kr;
        if (peek(p) != '"') return fail(p, "expected a string key");
        kr.off = p->alen;
        if (parse_string(p, 1)) return -1;
        kr.len = p->alen - kr.off;
        p->keys = grow(p->keys, &p->kcap, p->klen + 1, sizeof(KeyRef));
        p->keys[p->klen++] = kr;
        ws(p);
        if (peek(p) != ':') return fail(p, "expected ':'");
        p->pos++;
        ws(p);
        if (top && kr.len == 1 && p->arena[kr.off] == 'n') {
            if (parse_integer_field(p, &p->n, "\"n\"")) return -1;
            p->have_n = 1;
        } else if (top && kr.len == 7 && memcmp(p->arena + kr.off, "classes", 7) == 0) {
            if (parse_classes(p)) return -1;
            p->have_classes = 1;
        } else if (parse_value(p)) {
            return -1;
        }
        ws(p);
        if (peek(p) == ',') { p->pos++; ws(p); continue; }
        if (peek(p) == '}') { p->pos++; break; }
        return fail(p, "expected ',' or '}'");
    }
    if (p->klen - kstart > 1) {
        size_t i;
        g_arena = p->arena;
        qsort(p->keys + kstart, p->klen - kstart, sizeof(KeyRef), cmp_key);
        for (i = kstart + 1; i < p->klen; i++)
            if (cmp_key(&p->keys[i - 1], &p->keys[i]) == 0) return fail(p, "duplicate object key");
    }
    p->klen = kstart;
    p->alen = astart;
    p->depth--;
    return 0;
}

static int parse_array(Parser *p)
{
    if (++p->depth > MAX_DEPTH) return fail(p, "nesting deeper than %d", MAX_DEPTH);
    p->pos++;   /* '[' */
    ws(p);
    if (peek(p) == ']') { p->pos++; p->depth--; return 0; }
    for (;;) {
        if (parse_value(p)) return -1;
        ws(p);
        if (peek(p) == ',') { p->pos++; ws(p); continue; }
        if (peek(p) == ']') { p->pos++; p->depth--; return 0; }
        return fail(p, "expected ',' or ']'");
    }
}

static int parse_value(Parser *p)
{
    int c = peek(p), is_int;
    switch (c) {
    case '{': return parse_object(p, 0);
    case '[': return parse_array(p);
    case '"': return parse_string(p, 0);
    case 't': return parse_literal(p, "true");
    case 'f': return parse_literal(p, "false");
    case 'n': return parse_literal(p, "null");
    default:
        if (c == '-' || (c >= '0' && c <= '9')) return parse_number(p, NULL, &is_int);
        return fail(p, "expected a JSON value");
    }
}

/* Parse one certificate held in s[0..len).  Returns 0 or -1 (p->err set). */
static int parse_certificate(Parser *p, const unsigned char *s, size_t len)
{
    size_t bad;
    p->s = s; p->len = len; p->pos = 0; p->depth = 0; p->failed = 0; p->err[0] = 0;
    p->alen = 0; p->klen = 0; p->have_n = 0; p->have_classes = 0; p->ncls = 0;
    memset(&p->n, 0, sizeof p->n);
    bad = utf8_invalid_at(s, len);
    if (bad != (size_t)-1) { p->pos = bad; return fail(p, "input is not valid UTF-8"); }
    ws(p);
    if (peek(p) != '{') return fail(p, "top level is not a JSON object");
    if (parse_object(p, 1)) return -1;
    ws(p);
    if (p->pos != p->len) return fail(p, "extra data after the JSON object");
    if (!p->have_n) return fail(p, "missing key \"n\"");
    if (!p->have_classes) return fail(p, "missing key \"classes\"");
    return 0;
}

/* ---------------------------------------------------------- the check -- */

typedef struct {
    int64_t min_hits, min_modulus, max_n;
    int stream, quiet;
} Opts;

typedef struct {
    uint64_t *once, *twice;
    size_t cap_words;
} Work;

static uint64_t addmod(uint64_t x, uint64_t y, uint64_t m)   /* x, y < m < 2^63 */
{
    uint64_t s = x + y;
    return s >= m ? s - m : s;
}

/* exact a mod m for a residue of any size, m in [1, 2^63) */
static uint64_t reduce_residue(const JInt *a, uint64_t m)
{
    uint64_t r = 0;
    size_t i;
    for (i = 0; i < a->ndig; i++) {
        uint64_t d = (uint64_t)(a->dig[i] - '0') % m;
        uint64_t r2 = addmod(r, r, m), r4 = addmod(r2, r2, m), r8 = addmod(r4, r4, m);
        r = addmod(addmod(r8, r2, m), d, m);   /* 10 r + d */
    }
    if (a->neg && r) r = m - r;
    return r;
}

static const Cls *g_cls;
static int cmp_modulus(const void *x, const void *y)
{
    size_t i = *(const size_t *)x, j = *(const size_t *)y;
    const Cls *A = &g_cls[i], *B = &g_cls[j];
    int c;
    if (A->huge != B->huge) c = A->huge - B->huge;
    else if (!A->huge) c = (A->m.v > B->m.v) - (A->m.v < B->m.v);
    else if (A->m.ndig != B->m.ndig) c = A->m.ndig < B->m.ndig ? -1 : 1;
    else c = memcmp(A->m.dig, B->m.dig, A->m.ndig);
    if (c) return c;
    return (i > j) - (i < j);
}

static int same_modulus(const Cls *A, const Cls *B)
{
    if (A->huge != B->huge) return 0;
    if (!A->huge) return A->m.v == B->m.v;
    return A->m.ndig == B->m.ndig && memcmp(A->m.dig, B->m.dig, A->m.ndig) == 0;
}

static int work_reserve(Work *W, size_t words)
{
    if (words > W->cap_words) {
        uint64_t *a = realloc(W->once, words * sizeof(uint64_t));
        uint64_t *b;
        if (!a) return -1;
        W->once = a;
        b = realloc(W->twice, words * sizeof(uint64_t));
        if (!b) return -1;
        W->twice = b;
        W->cap_words = words;
    }
    memset(W->once, 0, words * sizeof(uint64_t));
    memset(W->twice, 0, words * sizeof(uint64_t));
    return 0;
}

static int check_cover(Parser *p, const Opts *o, Reasons *R, Work *W)
{
    char b1[64], b2[64];
    size_t i, r = p->ncls, *idx;
    int n_big = 0, any_small = 0, any_huge = 0;
    int64_t n;

    /* n >= 1 */
    if (!p->n.fits) {
        if (p->n.neg) { add_reason(R, "n = %s < 1", jint_str(&p->n, b1, sizeof b1)); return CAT_REJECT; }
        n_big = 1;
    } else if (p->n.v < 1) {
        add_reason(R, "n = %" PRId64 " < 1", p->n.v);
        return CAT_REJECT;
    }
    n = p->n.v;
    if (r == 0) { add_reason(R, "empty class list"); return CAT_REJECT; }

    /* moduli >= min_modulus */
    for (i = 0; i < r; i++) {
        Cls *c = &p->cls[i];
        int small;
        c->huge = 0;
        if (!c->m.fits) { small = c->m.neg; c->huge = !c->m.neg; }
        else small = c->m.v < o->min_modulus;
        if (small) {
            add_reason(R, "class %zu [%s, %s]: modulus < %" PRId64, i,
                       jint_str(&c->a, b1, sizeof b1), jint_str(&c->m, b2, sizeof b2), o->min_modulus);
            any_small = 1;
        }
        any_huge |= c->huge;
    }
    if (any_small) return CAT_REJECT;

    /* distinct moduli */
    idx = malloc(r * sizeof *idx);
    if (!idx) { add_reason(R, "out of memory"); return CAT_CANNOT; }
    for (i = 0; i < r; i++) idx[i] = i;
    g_cls = p->cls;
    qsort(idx, r, sizeof *idx, cmp_modulus);
    for (i = 0; i < r;) {
        size_t j = i + 1;
        while (j < r && same_modulus(&p->cls[idx[i]], &p->cls[idx[j]])) j++;
        if (j - i > 1)
            add_reason(R, "modulus %s is used by %zu classes (first: class %zu)",
                       jint_str(&p->cls[idx[i]].m, b1, sizeof b1), j - i, idx[i]);
        i = j;
    }
    free(idx);

    if (n_big || n > o->max_n) {
        if (R->count) { add_reason(R, "(coverage not checked: n > max_n = %" PRId64 ")", o->max_n); return CAT_REJECT; }
        add_reason(R, "n = %s > max_n = %" PRId64, jint_str(&p->n, b1, sizeof b1), o->max_n);
        return CAT_CANNOT;
    }
    if (any_huge) {
        if (o->min_hits >= 2) {
            for (i = 0; i < r; i++)
                if (p->cls[i].huge)
                    add_reason(R, "class %zu: modulus %s > 2^63 > n, so at most 1 < %" PRId64 " hits",
                               i, jint_str(&p->cls[i].m, b1, sizeof b1), o->min_hits);
            add_reason(R, "(coverage not checked)");
            return CAT_REJECT;
        }
        if (R->count) return CAT_REJECT;
        add_reason(R, "a modulus exceeds 2^63-1 and --min-hits < 2");
        return CAT_CANNOT;
    }

    for (i = 0; i < r; i++) p->cls[i].r = reduce_residue(&p->cls[i].a, (uint64_t)p->cls[i].m.v);

    /* walk every class over the bitsets */
    {
        size_t words = (size_t)(n / 64) + 1, w;
        uint64_t unc = 0, multi = 0, listed;
        if (work_reserve(W, words)) { add_reason(R, "out of memory for n = %" PRId64, n); return CAT_CANNOT; }
        for (i = 0; i < r; i++) {
            const Cls *c = &p->cls[i];
            int64_t m = c->m.v, t = c->r ? (int64_t)c->r : m, hits = 0;
            if (t <= n) {
                int64_t x = t;
                for (;;) {
                    uint64_t bit = (uint64_t)1 << (x & 63);
                    size_t k = (size_t)(x >> 6);
                    if (W->once[k] & bit) W->twice[k] |= bit;
                    else W->once[k] |= bit;
                    hits++;
                    if (m > n - x) break;
                    x += m;
                }
                if (hits != (n - t) / m + 1) {
                    add_reason(R, "internal error: class %zu walked %" PRId64 " points", i, hits);
                    return CAT_CANNOT;
                }
            }
            if (hits < o->min_hits)
                add_reason(R, "class %zu [%s, %" PRId64 "] has %" PRId64 " < %" PRId64 " hits in [1, %" PRId64 "]",
                           i, jint_str(&c->a, b1, sizeof b1), m, hits, o->min_hits, n);
        }
        listed = 0;
        for (w = 0; w < words; w++) {
            uint64_t miss = ~W->once[w];
            if (w == 0) miss &= ~(uint64_t)1;                       /* x = 0 */
            if (w == words - 1 && (n & 63) != 63)
                miss &= ((uint64_t)1 << ((n & 63) + 1)) - 1;        /* x > n */
            unc += (uint64_t)__builtin_popcountll(miss);
            while (miss && listed < MAX_LISTED) {
                int b = __builtin_ctzll(miss);
                add_reason(R, "x = %" PRIu64 " satisfies no congruence", (uint64_t)w * 64 + (uint64_t)b);
                listed++;
                miss &= miss - 1;
            }
        }
        listed = 0;
        for (w = 0; w < words; w++) {
            uint64_t two = W->twice[w];
            multi += (uint64_t)__builtin_popcountll(two);
            while (two && listed < MAX_LISTED) {
                int b = __builtin_ctzll(two);
                add_reason(R, "x = %" PRIu64 " satisfies >= 2 congruences", (uint64_t)w * 64 + (uint64_t)b);
                listed++;
                two &= two - 1;
            }
        }
        if (unc) add_reason(R, "%" PRIu64 " integers of [1, %" PRId64 "] are uncovered", unc, n);
        if (multi) add_reason(R, "%" PRIu64 " integers of [1, %" PRId64 "] are covered more than once", multi, n);
    }
    return R->count ? CAT_REJECT : CAT_ACCEPT;
}

/* ---------------------------------------------------------------- main -- */

static int parse_opt_int(const char *s, int64_t *out)
{
    char *end;
    long long v;
    if (!s || !*s) return -1;
    errno = 0;
    v = strtoll(s, &end, 10);
    if (errno || *end) return -1;
    *out = (int64_t)v;
    return 0;
}

static void usage(void)
{
    fprintf(stderr, "usage: p05_verify [--min-hits H] [--min-modulus M] [--max-n N] "
                    "[--stream] [--quiet] [--fast] CERT.json | -\n");
}

static int read_all(FILE *f, unsigned char **buf, size_t *len)
{
    size_t cap = 1 << 16, n = 0, k;
    unsigned char *b = malloc(cap);
    if (!b) return -1;
    while ((k = fread(b + n, 1, cap - n, f)) > 0) {
        n += k;
        if (n == cap) {
            unsigned char *q = realloc(b, cap * 2);
            if (!q) { free(b); return -1; }
            b = q;
            cap *= 2;
        }
    }
    if (ferror(f)) { free(b); return -1; }
    *buf = b;
    *len = n;
    return 0;
}

static void release(Parser *P, Work *W, FILE *f)
{
    free(P->arena);
    free(P->keys);
    free(P->cls);
    free(W->once);
    free(W->twice);
    if (f && f != stdin) fclose(f);
}

static int verify_one(Parser *P, const Opts *o, Work *W, const unsigned char *s, size_t len, Reasons *R)
{
    R->count = 0;
    R->stored = 0;
    if (parse_certificate(P, s, len)) { add_reason(R, "%s", P->err); return CAT_MALFORMED; }
    return check_cover(P, o, R, W);
}

int main(int argc, char **argv)
{
    Opts o;
    const char *path = NULL;
    FILE *f;
    Parser P;
    Work W;
    static Reasons R;
    int i;
    char nb[64];

    o.min_hits = 2; o.min_modulus = 3; o.max_n = 1000000000; o.stream = 0; o.quiet = 0;
    for (i = 1; i < argc; i++) {
        const char *a = argv[i], *val = NULL;
        int64_t *target = NULL;
        size_t k;
        if (!strcmp(a, "--stream")) { o.stream = 1; continue; }
        if (!strcmp(a, "--quiet")) { o.quiet = 1; continue; }
        if (!strcmp(a, "--fast")) continue;
        if (!strcmp(a, "-h") || !strcmp(a, "--help")) { usage(); return 2; }
        if (!strncmp(a, "--min-hits", k = 10)) target = &o.min_hits;
        else if (!strncmp(a, "--min-modulus", k = 13)) target = &o.min_modulus;
        else if (!strncmp(a, "--max-n", k = 7)) target = &o.max_n;
        if (target) {
            if (a[k] == '=') val = a + k + 1;
            else if (a[k] == 0 && i + 1 < argc) val = argv[++i];
            else { usage(); return 2; }
            if (parse_opt_int(val, target)) { usage(); return 2; }
            continue;
        }
        if (a[0] == '-' && a[1] != 0) { usage(); return 2; }
        if (path) { usage(); return 2; }
        path = a;
    }
    if (!path || o.min_modulus < 1 || o.min_hits < 0 || o.max_n < 1) {
        usage();
        return 2;
    }
    if (!strcmp(path, "-")) f = stdin;
    else if (!(f = fopen(path, "rb"))) {
        printf("CANNOT_VERIFY: cannot read %s: %s\n", path, strerror(errno));
        return 2;
    }
    memset(&P, 0, sizeof P);
    memset(&W, 0, sizeof W);

    if (!o.stream) {
        unsigned char *buf;
        size_t len, j;
        int cat;
        if (read_all(f, &buf, &len)) { printf("CANNOT_VERIFY: read error\n"); release(&P, &W, f); return 2; }
        cat = verify_one(&P, &o, &W, buf, len, &R);
        if (cat == CAT_ACCEPT) {
            printf("ACCEPT n=%" PRId64 " r=%zu min_hits=%" PRId64 " min_modulus=%" PRId64 " mode=c\n",
                   P.n.v, P.ncls, o.min_hits, o.min_modulus);
        } else if (cat == CAT_REJECT) {
            printf("REJECT n=%s r=%zu min_hits=%" PRId64 " min_modulus=%" PRId64 " mode=c\n",
                   jint_str(&P.n, nb, sizeof nb), P.ncls, o.min_hits, o.min_modulus);
            for (j = 0; j < R.stored; j++) printf("  %s\n", R.item[j]);
            if (R.count > R.stored) printf("  ... %zu more\n", R.count - R.stored);
        } else {
            printf("%s: %s\n", CAT_NAME[cat], R.stored ? R.item[0] : "");
        }
        free(buf);
        release(&P, &W, f);
        return exit_of(cat);
    } else {
        char *line = NULL;
        size_t cap = 0, lineno = 0, total = 0, cnt[4] = {0, 0, 0, 0};
        ssize_t got;
        int worst = 0;
        while ((got = getline(&line, &cap, f)) != -1) {
            size_t len = (size_t)got, j;
            int blank = 1, cat;
            lineno++;
            if (len && line[len - 1] == '\n') len--;
            for (j = 0; j < len; j++)
                if (line[j] != ' ' && line[j] != '\t' && line[j] != '\r') { blank = 0; break; }
            if (blank) continue;
            total++;
            cat = verify_one(&P, &o, &W, (const unsigned char *)line, len, &R);
            cnt[cat]++;
            if (exit_of(cat) > worst) worst = exit_of(cat);
            if (cat == CAT_ACCEPT) {
                if (!o.quiet) printf("line %zu: ACCEPT n=%" PRId64 " r=%zu\n", lineno, P.n.v, P.ncls);
            } else if (R.count > 1) {
                printf("line %zu: %s: %s (+%zu more)\n", lineno, CAT_NAME[cat], R.item[0], R.count - 1);
            } else {
                printf("line %zu: %s: %s\n", lineno, CAT_NAME[cat], R.stored ? R.item[0] : "");
            }
        }
        if (ferror(f)) { printf("CANNOT_VERIFY: read error\n"); worst = 2; }
        if (total == 0) worst = 2;
        printf("SUMMARY certificates=%zu accept=%zu reject=%zu malformed=%zu cannot_verify=%zu "
               "min_hits=%" PRId64 " min_modulus=%" PRId64 " mode=c\n",
               total, cnt[0], cnt[1], cnt[2], cnt[3], o.min_hits, o.min_modulus);
        free(line);
        release(&P, &W, f);
        return worst;
    }
}
