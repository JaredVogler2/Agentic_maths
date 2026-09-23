/*
 * p04_verify.c -- independent second verifier for P04 certificates.
 *
 * Written from the mathematical definition only (research/P04_SOURCE_DOSSIER.md,
 * "Formal P04 acceptance condition"); it shares no code or algorithm with
 * verifiers/p04_verify.py.
 *
 * Definition checked.  A certificate {"n": N, "classes": [[a_1,m_1],...,[a_r,m_r]]}
 * is ACCEPTED with minimum hit count H iff
 *   (1) N >= 1 and r >= 1;
 *   (2) every modulus m_i is an integer >= 2 and the m_i are pairwise distinct;
 *   (3) every integer x in {1..N} satisfies exactly one congruence x == a_i (mod m_i);
 *   (4) every congruence is satisfied by at least H integers of {1..N}.
 * Residues a_i may be any 64-bit integers (negative, or >= m_i); they are
 * reduced modulo m_i with exact integer arithmetic.
 *
 * Algorithm (deliberately different from a per-x loop):
 *   - hand-written strict JSON parser (RFC 8259 grammar, UTF-8 checked,
 *     duplicate object keys rejected, 64-bit integers with overflow checks,
 *     numbers with a fraction or exponent are "non-integers" and rejected);
 *   - moduli: copy, qsort, compare neighbours for duplicates;
 *   - coverage: a bitset over [1,N]; each class is walked from its least
 *     positive member t in steps of m, setting bits and counting hits; a bit
 *     that is already set is an overlap; afterwards every zero bit in [1,N] is
 *     an uncovered integer;
 *   - the walked hit count is cross-checked against the closed form
 *     floor((N - t)/m) + 1, and sum(hits) is cross-checked against
 *     (#covered + #overlap-incidences).
 *
 * Usage:  p04_verify [--min-hits H] [--max-n N] [--quiet|--verbose] CERT.json
 *         (CERT.json may be '-' for standard input)
 * Exit:   0 = ACCEPT, 1 = REJECT (well-formed certificate that fails the
 *         definition), 2 = malformed input / usage error / cannot verify
 *         (e.g. n above --max-n, out of memory, internal consistency failure).
 *
 * Build:  gcc -O2 -std=c99 -Wall -Wextra -o verifiers/p04_verify verifiers/p04_verify.c
 */

#include <errno.h>
#include <limits.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define EXIT_ACCEPT 0
#define EXIT_REJECT 1
#define EXIT_MALFORMED 2

#define MAX_DEPTH 256
#define MAX_INPUT_BYTES ((size_t)256 * 1024 * 1024)
#define DEFAULT_MAX_N ((int64_t)1000000000) /* bitset of 125 MB */
#define MAX_REPORT 20

static int g_quiet = 0;

/* ------------------------------------------------------------------------ */
/* error helpers                                                            */
/* ------------------------------------------------------------------------ */

static void die_malformed(const char *fmt, ...)
{
    va_list ap;
    printf("MALFORMED\n  ");
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    printf("\n");
    fflush(stdout);
    exit(EXIT_MALFORMED);
}

/* ------------------------------------------------------------------------ */
/* minimal JSON DOM                                                         */
/* ------------------------------------------------------------------------ */

typedef enum { JNULL, JBOOL, JNUM, JSTR, JARR, JOBJ } jtype;

typedef struct jval {
    jtype type;
    int boolean;          /* JBOOL */
    int is_integer;       /* JNUM: no fraction, no exponent */
    int fits_i64;         /* JNUM integer: value fits in int64_t */
    int64_t ival;         /* JNUM integer value when fits_i64 */
    char *str;            /* JSTR: decoded bytes (NUL-terminated for printing) */
    size_t slen;          /* JSTR: decoded length */
    size_t count;         /* JARR/JOBJ: number of elements */
    size_t cap;
    struct jval **items;  /* JARR/JOBJ: element values */
    char **keys;          /* JOBJ: decoded keys */
    size_t *keylens;      /* JOBJ: key lengths */
    size_t offset;        /* byte offset in input, for messages */
} jval;

typedef struct {
    const unsigned char *s;
    size_t len;
    size_t pos;
} parser;

static void *xmalloc(size_t n)
{
    void *p = malloc(n ? n : 1);
    if (!p) die_malformed("out of memory");
    return p;
}

static void *xrealloc(void *p, size_t n)
{
    void *q = realloc(p, n ? n : 1);
    if (!q) die_malformed("out of memory");
    return q;
}

static void line_col(const parser *p, size_t off, size_t *line, size_t *col)
{
    size_t i, l = 1, c = 1;
    for (i = 0; i < off && i < p->len; i++) {
        if (p->s[i] == '\n') { l++; c = 1; } else c++;
    }
    *line = l;
    *col = c;
}

static void perr(const parser *p, const char *msg)
{
    size_t l, c;
    line_col(p, p->pos, &l, &c);
    die_malformed("JSON syntax error at line %lu column %lu (byte %lu): %s",
                  (unsigned long)l, (unsigned long)c, (unsigned long)p->pos, msg);
}

static void skip_ws(parser *p)
{
    while (p->pos < p->len) {
        unsigned char ch = p->s[p->pos];
        if (ch == ' ' || ch == '\t' || ch == '\n' || ch == '\r') p->pos++;
        else break;
    }
}

static jval *new_val(jtype t, size_t off)
{
    jval *v = (jval *)xmalloc(sizeof(jval));
    memset(v, 0, sizeof(*v));
    v->type = t;
    v->offset = off;
    return v;
}

static jval *parse_value(parser *p, int depth);

static int hexval(unsigned char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static unsigned read_hex4(parser *p)
{
    unsigned v = 0;
    int i;
    if (p->pos + 4 > p->len) perr(p, "truncated \\u escape");
    for (i = 0; i < 4; i++) {
        int h = hexval(p->s[p->pos + i]);
        if (h < 0) perr(p, "bad hex digit in \\u escape");
        v = v * 16 + (unsigned)h;
    }
    p->pos += 4;
    return v;
}

typedef struct { char *buf; size_t len, cap; } sbuf;

static void sb_put(sbuf *b, unsigned char c)
{
    if (b->len + 2 > b->cap) {
        b->cap = b->cap ? 2 * b->cap : 32;
        b->buf = (char *)xrealloc(b->buf, b->cap);
    }
    b->buf[b->len++] = (char)c;
    b->buf[b->len] = '\0';
}

static void sb_put_utf8(sbuf *b, unsigned cp)
{
    if (cp < 0x80) {
        sb_put(b, (unsigned char)cp);
    } else if (cp < 0x800) {
        sb_put(b, (unsigned char)(0xC0 | (cp >> 6)));
        sb_put(b, (unsigned char)(0x80 | (cp & 0x3F)));
    } else if (cp < 0x10000) {
        sb_put(b, (unsigned char)(0xE0 | (cp >> 12)));
        sb_put(b, (unsigned char)(0x80 | ((cp >> 6) & 0x3F)));
        sb_put(b, (unsigned char)(0x80 | (cp & 0x3F)));
    } else {
        sb_put(b, (unsigned char)(0xF0 | (cp >> 18)));
        sb_put(b, (unsigned char)(0x80 | ((cp >> 12) & 0x3F)));
        sb_put(b, (unsigned char)(0x80 | ((cp >> 6) & 0x3F)));
        sb_put(b, (unsigned char)(0x80 | (cp & 0x3F)));
    }
}

/* Validate one raw UTF-8 sequence starting at p->pos (first byte >= 0x80),
 * copy it into b and advance. */
static void copy_utf8_seq(parser *p, sbuf *b)
{
    const unsigned char *s = p->s;
    unsigned char c0 = s[p->pos];
    size_t need;
    unsigned cp, minv;
    size_t i;
    if (c0 >= 0xC2 && c0 <= 0xDF) { need = 1; cp = c0 & 0x1F; minv = 0x80; }
    else if (c0 >= 0xE0 && c0 <= 0xEF) { need = 2; cp = c0 & 0x0F; minv = 0x800; }
    else if (c0 >= 0xF0 && c0 <= 0xF4) { need = 3; cp = c0 & 0x07; minv = 0x10000; }
    else { perr(p, "invalid UTF-8 lead byte in string"); return; }
    if (p->pos + need >= p->len) perr(p, "truncated UTF-8 sequence in string");
    for (i = 1; i <= need; i++) {
        unsigned char c = s[p->pos + i];
        if ((c & 0xC0) != 0x80) perr(p, "invalid UTF-8 continuation byte in string");
        cp = (cp << 6) | (c & 0x3F);
    }
    if (cp < minv) perr(p, "overlong UTF-8 sequence in string");
    if (cp >= 0xD800 && cp <= 0xDFFF) perr(p, "UTF-8 encoded surrogate in string");
    if (cp > 0x10FFFF) perr(p, "UTF-8 code point above U+10FFFF in string");
    for (i = 0; i <= need; i++) sb_put(b, s[p->pos + i]);
    p->pos += need + 1;
}

/* Parses a JSON string starting at the opening quote. */
static void parse_string_raw(parser *p, char **out, size_t *outlen)
{
    sbuf b = {NULL, 0, 0};
    if (p->pos >= p->len || p->s[p->pos] != '"') perr(p, "expected '\"'");
    p->pos++;
    for (;;) {
        unsigned char c;
        if (p->pos >= p->len) perr(p, "unterminated string");
        c = p->s[p->pos];
        if (c == '"') { p->pos++; break; }
        if (c < 0x20) perr(p, "unescaped control character in string");
        if (c == '\\') {
            unsigned char e;
            p->pos++;
            if (p->pos >= p->len) perr(p, "unterminated escape");
            e = p->s[p->pos++];
            switch (e) {
            case '"': sb_put(&b, '"'); break;
            case '\\': sb_put(&b, '\\'); break;
            case '/': sb_put(&b, '/'); break;
            case 'b': sb_put(&b, '\b'); break;
            case 'f': sb_put(&b, '\f'); break;
            case 'n': sb_put(&b, '\n'); break;
            case 'r': sb_put(&b, '\r'); break;
            case 't': sb_put(&b, '\t'); break;
            case 'u': {
                unsigned cp = read_hex4(p);
                if (cp >= 0xD800 && cp <= 0xDBFF) {
                    unsigned lo;
                    if (p->pos + 2 > p->len || p->s[p->pos] != '\\' || p->s[p->pos + 1] != 'u')
                        perr(p, "unpaired high surrogate in \\u escape");
                    p->pos += 2;
                    lo = read_hex4(p);
                    if (lo < 0xDC00 || lo > 0xDFFF) perr(p, "invalid low surrogate in \\u escape");
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
                } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                    perr(p, "unpaired low surrogate in \\u escape");
                }
                sb_put_utf8(&b, cp);
                break;
            }
            default:
                p->pos--;
                perr(p, "invalid escape character");
            }
            continue;
        }
        if (c >= 0x80) { copy_utf8_seq(p, &b); continue; }
        sb_put(&b, c);
        p->pos++;
    }
    if (!b.buf) { b.buf = (char *)xmalloc(1); b.buf[0] = '\0'; }
    *out = b.buf;
    *outlen = b.len;
}

static int is_digit(unsigned char c) { return c >= '0' && c <= '9'; }

static jval *parse_number(parser *p)
{
    jval *v = new_val(JNUM, p->pos);
    int neg = 0;
    uint64_t mag = 0;
    int overflow = 0;
    const uint64_t limit_pos = (uint64_t)INT64_MAX;
    const uint64_t limit_neg = (uint64_t)INT64_MAX + 1u;

    if (p->s[p->pos] == '-') { neg = 1; p->pos++; }
    if (p->pos >= p->len || !is_digit(p->s[p->pos])) perr(p, "invalid number");
    if (p->s[p->pos] == '0') {
        p->pos++;
        if (p->pos < p->len && is_digit(p->s[p->pos])) perr(p, "leading zero in number");
    } else {
        while (p->pos < p->len && is_digit(p->s[p->pos])) {
            unsigned d = (unsigned)(p->s[p->pos] - '0');
            if (!overflow) {
                if (mag > (UINT64_MAX - d) / 10u) overflow = 1;
                else mag = mag * 10u + d;
            }
            p->pos++;
        }
    }
    v->is_integer = 1;
    if (p->pos < p->len && p->s[p->pos] == '.') {
        v->is_integer = 0;
        p->pos++;
        if (p->pos >= p->len || !is_digit(p->s[p->pos])) perr(p, "digit expected after '.'");
        while (p->pos < p->len && is_digit(p->s[p->pos])) p->pos++;
    }
    if (p->pos < p->len && (p->s[p->pos] == 'e' || p->s[p->pos] == 'E')) {
        v->is_integer = 0;
        p->pos++;
        if (p->pos < p->len && (p->s[p->pos] == '+' || p->s[p->pos] == '-')) p->pos++;
        if (p->pos >= p->len || !is_digit(p->s[p->pos])) perr(p, "digit expected in exponent");
        while (p->pos < p->len && is_digit(p->s[p->pos])) p->pos++;
    }
    if (v->is_integer) {
        if (overflow || mag > (neg ? limit_neg : limit_pos)) {
            v->fits_i64 = 0;
        } else {
            v->fits_i64 = 1;
            if (neg) {
                if (mag == limit_neg) v->ival = INT64_MIN;
                else v->ival = -(int64_t)mag;
            } else {
                v->ival = (int64_t)mag;
            }
        }
    }
    return v;
}

static void expect_literal(parser *p, const char *lit)
{
    size_t k = strlen(lit);
    if (p->pos + k > p->len || memcmp(p->s + p->pos, lit, k) != 0) perr(p, "invalid literal");
    p->pos += k;
}

static void container_push(jval *c, jval *item, char *key, size_t keylen)
{
    if (c->count == c->cap) {
        c->cap = c->cap ? 2 * c->cap : 4;
        c->items = (jval **)xrealloc(c->items, c->cap * sizeof(jval *));
        if (c->type == JOBJ) {
            c->keys = (char **)xrealloc(c->keys, c->cap * sizeof(char *));
            c->keylens = (size_t *)xrealloc(c->keylens, c->cap * sizeof(size_t));
        }
    }
    c->items[c->count] = item;
    if (c->type == JOBJ) {
        c->keys[c->count] = key;
        c->keylens[c->count] = keylen;
    }
    c->count++;
}

static jval *parse_value(parser *p, int depth)
{
    unsigned char c;
    if (depth > MAX_DEPTH) perr(p, "nesting too deep");
    skip_ws(p);
    if (p->pos >= p->len) perr(p, "unexpected end of input");
    c = p->s[p->pos];
    if (c == '{') {
        jval *v = new_val(JOBJ, p->pos);
        p->pos++;
        skip_ws(p);
        if (p->pos < p->len && p->s[p->pos] == '}') { p->pos++; return v; }
        for (;;) {
            char *key;
            size_t keylen, i;
            size_t keypos;
            jval *item;
            skip_ws(p);
            keypos = p->pos;
            if (p->pos >= p->len || p->s[p->pos] != '"') perr(p, "object key (string) expected");
            parse_string_raw(p, &key, &keylen);
            for (i = 0; i < v->count; i++) {
                if (v->keylens[i] == keylen && memcmp(v->keys[i], key, keylen) == 0) {
                    p->pos = keypos;
                    perr(p, "duplicate object key (ambiguous certificate)");
                }
            }
            skip_ws(p);
            if (p->pos >= p->len || p->s[p->pos] != ':') perr(p, "':' expected");
            p->pos++;
            item = parse_value(p, depth + 1);
            container_push(v, item, key, keylen);
            skip_ws(p);
            if (p->pos >= p->len) perr(p, "unterminated object");
            if (p->s[p->pos] == ',') { p->pos++; continue; }
            if (p->s[p->pos] == '}') { p->pos++; return v; }
            perr(p, "',' or '}' expected");
        }
    }
    if (c == '[') {
        jval *v = new_val(JARR, p->pos);
        p->pos++;
        skip_ws(p);
        if (p->pos < p->len && p->s[p->pos] == ']') { p->pos++; return v; }
        for (;;) {
            jval *item = parse_value(p, depth + 1);
            container_push(v, item, NULL, 0);
            skip_ws(p);
            if (p->pos >= p->len) perr(p, "unterminated array");
            if (p->s[p->pos] == ',') { p->pos++; continue; }
            if (p->s[p->pos] == ']') { p->pos++; return v; }
            perr(p, "',' or ']' expected");
        }
    }
    if (c == '"') {
        jval *v = new_val(JSTR, p->pos);
        parse_string_raw(p, &v->str, &v->slen);
        return v;
    }
    if (c == '-' || is_digit(c)) return parse_number(p);
    if (c == 't') { jval *v = new_val(JBOOL, p->pos); expect_literal(p, "true"); v->boolean = 1; return v; }
    if (c == 'f') { jval *v = new_val(JBOOL, p->pos); expect_literal(p, "false"); return v; }
    if (c == 'n') { jval *v = new_val(JNULL, p->pos); expect_literal(p, "null"); return v; }
    perr(p, "unexpected character (not a JSON value)");
    return NULL;
}

static jval *parse_document(const unsigned char *s, size_t len)
{
    parser p;
    jval *root;
    p.s = s;
    p.len = len;
    p.pos = 0;
    if (len >= 3 && s[0] == 0xEF && s[1] == 0xBB && s[2] == 0xBF)
        perr(&p, "UTF-8 byte order mark is not allowed");
    root = parse_value(&p, 0);
    skip_ws(&p);
    if (p.pos != p.len) perr(&p, "trailing data after the JSON document");
    return root;
}

static const char *type_name(jtype t)
{
    switch (t) {
    case JNULL: return "null";
    case JBOOL: return "boolean";
    case JNUM: return "number";
    case JSTR: return "string";
    case JARR: return "array";
    case JOBJ: return "object";
    }
    return "?";
}

static jval *obj_get(const jval *o, const char *key)
{
    size_t i, k = strlen(key);
    for (i = 0; i < o->count; i++)
        if (o->keylens[i] == k && memcmp(o->keys[i], key, k) == 0) return o->items[i];
    return NULL;
}

/* Extract a 64-bit integer or die with a precise message. */
static int64_t need_int(const jval *v, const char *what)
{
    if (v->type != JNUM)
        die_malformed("%s must be an integer, got %s", what, type_name(v->type));
    if (!v->is_integer)
        die_malformed("%s must be an integer, got a non-integer number "
                      "(fraction or exponent syntax)", what);
    if (!v->fits_i64)
        die_malformed("%s is outside the signed 64-bit range", what);
    return v->ival;
}

/* ------------------------------------------------------------------------ */
/* input                                                                    */
/* ------------------------------------------------------------------------ */

static unsigned char *read_all(const char *path, size_t *outlen)
{
    FILE *f;
    unsigned char *buf = NULL;
    size_t len = 0, cap = 0;
    if (strcmp(path, "-") == 0) f = stdin;
    else {
        f = fopen(path, "rb");
        if (!f) die_malformed("cannot open '%s': %s", path, strerror(errno));
    }
    for (;;) {
        size_t got;
        if (len == cap) {
            if (cap >= MAX_INPUT_BYTES) die_malformed("input larger than %lu bytes",
                                                      (unsigned long)MAX_INPUT_BYTES);
            cap = cap ? 2 * cap : 65536;
            buf = (unsigned char *)xrealloc(buf, cap);
        }
        got = fread(buf + len, 1, cap - len, f);
        len += got;
        if (got == 0) {
            if (ferror(f)) die_malformed("read error on '%s'", path);
            break;
        }
    }
    if (f != stdin) fclose(f);
    *outlen = len;
    return buf;
}

/* ------------------------------------------------------------------------ */
/* verification                                                             */
/* ------------------------------------------------------------------------ */

typedef struct {
    int64_t a;       /* residue as given */
    int64_t m;       /* modulus as given */
    int64_t first;   /* least positive integer == a (mod m) (valid when m >= 2) */
    int64_t hits;    /* walked count of members in [1,n] */
} cls_t;

typedef struct { int64_t m; size_t idx; } mod_idx;

static int cmp_mod_idx(const void *x, const void *y)
{
    const mod_idx *u = (const mod_idx *)x, *v = (const mod_idx *)y;
    if (u->m < v->m) return -1;
    if (u->m > v->m) return 1;
    if (u->idx < v->idx) return -1;
    if (u->idx > v->idx) return 1;
    return 0;
}

static int g_reject = 0;
static void reason(const char *fmt, ...)
{
    va_list ap;
    if (!g_reject) {
        g_reject = 1;
        if (!g_quiet) printf("REJECT\n");
    }
    if (g_quiet) return;
    printf("  ");
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    printf("\n");
}

#define BIT_GET(bs, x) (((bs)[(uint64_t)(x) >> 3] >> ((uint64_t)(x) & 7u)) & 1u)
#define BIT_SET(bs, x) ((bs)[(uint64_t)(x) >> 3] |= (unsigned char)(1u << ((uint64_t)(x) & 7u)))

static void usage(const char *prog)
{
    printf("usage: %s [--min-hits H] [--max-n N] [--quiet|--verbose] CERT.json|-\n"
           "  Checks an exact congruence cover of [1,n] with pairwise distinct moduli >= 2\n"
           "  and at least H (default 3) hits per class.\n"
           "  exit 0 = ACCEPT, 1 = REJECT, 2 = malformed input / cannot verify\n", prog);
}

static int parse_cli_int(const char *s, int64_t *out)
{
    char *end;
    long long v;
    if (!s || !*s) return 0;
    errno = 0;
    v = strtoll(s, &end, 10);
    if (errno || *end != '\0') return 0;
    *out = (int64_t)v;
    return 1;
}

int main(int argc, char **argv)
{
    int64_t H = 3, max_n = DEFAULT_MAX_N;
    int verbose = 0;
    const char *path = NULL;
    int i;
    unsigned char *input;
    size_t inlen, r, k;
    jval *root, *jn, *jc;
    int64_t n;
    cls_t *cl;
    mod_idx *mods;
    unsigned char *bits;
    uint64_t nbytes;
    int64_t overlap_incidences = 0, covered = 0, uncovered = 0, sum_hits = 0;
    int64_t min_hits_seen = INT64_MAX, max_mod = 0;
    int64_t reported;
    int bad_modulus = 0;

    for (i = 1; i < argc; i++) {
        const char *a = argv[i];
        const char *val = NULL;
        if (strcmp(a, "-h") == 0 || strcmp(a, "--help") == 0) { usage(argv[0]); return EXIT_MALFORMED; }
        if (strcmp(a, "--quiet") == 0 || strcmp(a, "-q") == 0) { g_quiet = 1; continue; }
        if (strcmp(a, "--verbose") == 0 || strcmp(a, "-v") == 0) { verbose = 1; continue; }
        if (strncmp(a, "--min-hits", 10) == 0 || strncmp(a, "--max-n", 7) == 0) {
            int is_h = strncmp(a, "--min-hits", 10) == 0;
            size_t L = is_h ? 10 : 7;
            int64_t v;
            if (a[L] == '=') val = a + L + 1;
            else if (a[L] == '\0') { if (i + 1 >= argc) { usage(argv[0]); return EXIT_MALFORMED; } val = argv[++i]; }
            else { fprintf(stdout, "MALFORMED\n  unknown option '%s'\n", a); return EXIT_MALFORMED; }
            if (!parse_cli_int(val, &v)) { printf("MALFORMED\n  bad integer '%s' for %s\n", val, is_h ? "--min-hits" : "--max-n"); return EXIT_MALFORMED; }
            if (is_h) {
                if (v < 0) { printf("MALFORMED\n  --min-hits must be >= 0\n"); return EXIT_MALFORMED; }
                H = v;
            } else {
                if (v < 1 || v > ((int64_t)1 << 40)) { printf("MALFORMED\n  --max-n must be in [1, 2^40]\n"); return EXIT_MALFORMED; }
                max_n = v;
            }
            continue;
        }
        if (a[0] == '-' && a[1] != '\0') { printf("MALFORMED\n  unknown option '%s'\n", a); return EXIT_MALFORMED; }
        if (path) { printf("MALFORMED\n  more than one certificate path given\n"); return EXIT_MALFORMED; }
        path = a;
    }
    if (!path) { usage(argv[0]); return EXIT_MALFORMED; }

    input = read_all(path, &inlen);
    root = parse_document(input, inlen);

    /* ---- schema ---- */
    if (root->type != JOBJ) die_malformed("top-level JSON value must be an object, got %s", type_name(root->type));
    jn = obj_get(root, "n");
    jc = obj_get(root, "classes");
    if (!jn) die_malformed("missing key \"n\"");
    if (!jc) die_malformed("missing key \"classes\"");
    n = need_int(jn, "\"n\"");
    if (jc->type != JARR) die_malformed("\"classes\" must be an array, got %s", type_name(jc->type));
    r = jc->count;
    cl = (cls_t *)xmalloc((r ? r : 1) * sizeof(cls_t));
    for (k = 0; k < r; k++) {
        jval *e = jc->items[k];
        char what[64];
        if (e->type != JARR) die_malformed("classes[%lu] must be an array [a, m], got %s", (unsigned long)k, type_name(e->type));
        if (e->count != 2) die_malformed("classes[%lu] must have exactly 2 entries [a, m], has %lu", (unsigned long)k, (unsigned long)e->count);
        snprintf(what, sizeof what, "classes[%lu][0] (residue a)", (unsigned long)k);
        cl[k].a = need_int(e->items[0], what);
        snprintf(what, sizeof what, "classes[%lu][1] (modulus m)", (unsigned long)k);
        cl[k].m = need_int(e->items[1], what);
        cl[k].first = 0;
        cl[k].hits = 0;
    }

    /* ---- semantic checks ---- */
    if (n < 1) {
        reason("n = %lld: n must be >= 1", (long long)n);
        printf("%s", g_quiet ? "REJECT\n" : "");
        return EXIT_REJECT;
    }
    if (n > max_n) die_malformed("n = %lld exceeds the supported maximum %lld (raise --max-n)", (long long)n, (long long)max_n);
    if (r == 0) reason("empty class list (no congruences), so no x in [1,%lld] is covered", (long long)n);

    for (k = 0; k < r; k++) {
        if (cl[k].m < 2) {
            reason("classes[%lu] = [%lld, %lld]: modulus %lld is not >= 2", (unsigned long)k,
                   (long long)cl[k].a, (long long)cl[k].m, (long long)cl[k].m);
            bad_modulus = 1;
        } else {
            int64_t rem = cl[k].a % cl[k].m;       /* in (-m, m) */
            if (rem < 0) rem += cl[k].m;             /* in [0, m) , no overflow */
            cl[k].first = (rem == 0) ? cl[k].m : rem; /* least positive member */
            if (cl[k].m > max_mod) max_mod = cl[k].m;
        }
    }

    /* duplicate moduli: sort a copy */
    mods = (mod_idx *)xmalloc((r ? r : 1) * sizeof(mod_idx));
    for (k = 0; k < r; k++) { mods[k].m = cl[k].m; mods[k].idx = k; }
    qsort(mods, r, sizeof(mod_idx), cmp_mod_idx);
    reported = 0;
    for (k = 1; k < r; k++) {
        if (mods[k].m == mods[k - 1].m) {
            if (reported < MAX_REPORT)
                reason("modulus %lld is used more than once (classes[%lu] and classes[%lu])",
                       (long long)mods[k].m, (unsigned long)mods[k - 1].idx, (unsigned long)mods[k].idx);
            reported++;
        }
    }
    if (reported > MAX_REPORT) reason("... %lld duplicate-modulus pairs in total", (long long)reported);

    /* coverage bitset over [0, n] */
    nbytes = ((uint64_t)n >> 3) + 1u;
    if (nbytes > (uint64_t)SIZE_MAX) die_malformed("n too large for this platform");
    bits = (unsigned char *)calloc((size_t)nbytes, 1);
    if (!bits && g_reject) {
        /* a definite violation was already found: the verdict does not need the bitset */
        reason("(coverage not checked: cannot allocate %llu bytes)", (unsigned long long)nbytes);
        if (g_quiet) printf("REJECT\n");
        return EXIT_REJECT;
    }
    if (!bits) die_malformed("cannot allocate %llu bytes for the coverage bitset (n = %lld)",
                             (unsigned long long)nbytes, (long long)n);

    reported = 0;
    for (k = 0; k < r; k++) {
        int64_t x, m = cl[k].m, h = 0, expect;
        if (m < 2) continue;
        x = cl[k].first;
        while (x <= n) {
            if (BIT_GET(bits, x)) {
                overlap_incidences++;
                if (reported < MAX_REPORT) {
                    /* find an earlier class containing x (reporting only) */
                    size_t j, other = (size_t)-1;
                    for (j = 0; j < k; j++) {
                        int64_t mj = cl[j].m;
                        if (mj < 2) continue;
                        if (x >= cl[j].first && (x - cl[j].first) % mj == 0) { other = j; break; }
                    }
                    if (other != (size_t)-1)
                        reason("x = %lld is covered twice: classes[%lu] = [%lld, %lld] and classes[%lu] = [%lld, %lld]",
                               (long long)x, (unsigned long)other, (long long)cl[other].a, (long long)cl[other].m,
                               (unsigned long)k, (long long)cl[k].a, (long long)cl[k].m);
                    else
                        reason("x = %lld is covered more than once (classes[%lu] = [%lld, %lld] and an earlier class)",
                               (long long)x, (unsigned long)k, (long long)cl[k].a, (long long)cl[k].m);
                }
                reported++;
            } else {
                BIT_SET(bits, x);
                covered++;
            }
            h++;
            if (m > n - x) break; /* next step would exceed n (no overflow) */
            x += m;
        }
        cl[k].hits = h;
        expect = (cl[k].first > n) ? 0 : (n - cl[k].first) / m + 1;
        if (expect != h) die_malformed("INTERNAL ERROR: walked hit count %lld != closed form %lld for classes[%lu]",
                                       (long long)h, (long long)expect, (unsigned long)k);
        sum_hits += h;
    }
    if (reported > MAX_REPORT) reason("... %lld overlap incidences in total", (long long)reported);
    if (sum_hits != covered + overlap_incidences)
        die_malformed("INTERNAL ERROR: sum of hits %lld != covered %lld + overlaps %lld",
                      (long long)sum_hits, (long long)covered, (long long)overlap_incidences);

    /* uncovered integers */
    reported = 0;
    {
        int64_t x;
        for (x = 1; x <= n; x++) {
            if (!BIT_GET(bits, x)) {
                uncovered++;
                if (reported < MAX_REPORT) reason("x = %lld is not covered by any congruence", (long long)x);
                reported++;
            }
        }
    }
    if (reported > MAX_REPORT) reason("... %lld uncovered integers in total", (long long)uncovered);
    if (covered + uncovered != n)
        die_malformed("INTERNAL ERROR: covered %lld + uncovered %lld != n %lld",
                      (long long)covered, (long long)uncovered, (long long)n);

    /* hit counts */
    reported = 0;
    for (k = 0; k < r; k++) {
        if (cl[k].m < 2) continue;
        if (cl[k].hits < min_hits_seen) min_hits_seen = cl[k].hits;
        if (cl[k].hits < H) {
            if (reported < MAX_REPORT)
                reason("classes[%lu] = [%lld, %lld] (x == %lld mod %lld) has %lld hit(s) in [1,%lld], fewer than %lld",
                       (unsigned long)k, (long long)cl[k].a, (long long)cl[k].m,
                       (long long)(cl[k].first % cl[k].m), (long long)cl[k].m,
                       (long long)cl[k].hits, (long long)n, (long long)H);
            reported++;
        }
    }
    if (reported > MAX_REPORT) reason("... %lld classes with too few hits in total", (long long)reported);

    if (verbose) {
        printf("  classes (index: a m -> least member, hits):\n");
        for (k = 0; k < r; k++)
            printf("    %lu: %lld %lld -> %lld, %lld\n", (unsigned long)k, (long long)cl[k].a,
                   (long long)cl[k].m, (long long)cl[k].first, (long long)cl[k].hits);
    }

    (void)bad_modulus;
    if (g_reject) {
        if (g_quiet) printf("REJECT\n");
        return EXIT_REJECT;
    }
    printf("ACCEPT n=%lld r=%lu min_hits=%lld (smallest class has %lld hits, largest modulus %lld)\n",
           (long long)n, (unsigned long)r, (long long)H, (long long)min_hits_seen, (long long)max_mod);
    return EXIT_ACCEPT;
}
