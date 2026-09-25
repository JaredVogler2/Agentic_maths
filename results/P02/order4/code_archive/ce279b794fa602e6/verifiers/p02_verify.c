/*
 * p02_verify.c -- P02 verifier B: exact checker for rational Diophantine m-tuples.
 *
 * P02 asks for seven pairwise-distinct nonzero rationals a1..a7 such that
 * a_i*a_j + 1 is the square of a rational for all 21 pairs i < j. This program
 * checks a certificate against that definition, for any m >= 2.
 *
 * It is independent of verifier A (verifiers/p02_verify.py) and shares no code
 * with it:
 *   - its own strict JSON parser (RFC 8259, UTF-8 validated byte by byte);
 *   - integer arithmetic only (GMP mpz). Elements are never reduced. An
 *     element is kept as the pair (p, q) exactly as written, q != 0, and q
 *     may be negative;
 *   - zero test: p == 0. Equality: p1*q2 == p2*q1 (cross-multiplication);
 *   - square test: a1*a2 + 1 = N/D with N = p1*p2 + q1*q2 and D = q1*q2.
 *     N/D = (N*D)/D^2, so N/D is a rational square iff T = N*D is a perfect
 *     square integer. T < 0: not a square. T == 0: N == 0, the ZERO_SQUARE
 *     case. T > 0: mpz_sqrtrem gives s, r with T = s^2 + r, and the result is
 *     cross-checked against mpz_perfect_square_p. The exact root is
 *     s/|D|, printed in lowest terms;
 *   - printing: canonical p/q by one gcd, with the sign on the numerator.
 *
 * Certificate format, verdict rules and output lines are documented in
 * verifiers/P02_VERIFIERS.md. Default: exactly 7 elements (--size N or
 * --size any to change). Only the top-level key "elements" is read; an
 * "elements" key inside a nested object is ignored JSON. a_i*a_j + 1 = 0 is
 * 0 = 0^2, but whether P02 allows it is not settled: by default such a
 * certificate gets its own verdict ACCEPT_ZERO_SQUARE (exit 3) with a
 * WARNING ZERO_SQUARE line, so exit 0 always means the strict definition
 * holds. --strict rejects it.
 *
 * Exit codes: 0 ACCEPT, 1 REJECT, 2 MALFORMED or no verdict (usage error,
 * unreadable input, output error, out of memory; stderr then has
 * USAGE_ERROR, CANNOT_READ, OUTPUT_ERROR or OUT_OF_MEMORY), 3
 * ACCEPT_ZERO_SQUARE. A closed output pipe kills the program with SIGPIPE.
 *
 * Build (needs GMP headers: apt-get install -y libgmp-dev):
 *   gcc -O2 -std=c99 -Wall -Wextra -o /tmp/p02_verify verifiers/p02_verify.c -lgmp
 * Run:
 *   /tmp/p02_verify CERT.json                # P02: exactly 7 elements
 *   /tmp/p02_verify --size 6 CERT.json       # exactly 6 elements
 *   /tmp/p02_verify --size any CERT.json     # any m >= 2
 *   /tmp/p02_verify --strict CERT.json       # reject a_i*a_j+1 = 0
 *   /tmp/p02_verify --positive CERT.json     # also require every a_i > 0
 *   /tmp/p02_verify --quiet CERT.json        # no per-element / per-pair lines
 *   /tmp/p02_verify --stream CERTS.jsonl     # one certificate per line
 *   cat CERT.json | /tmp/p02_verify -        # stdin
 */
#define _POSIX_C_SOURCE 200809L
#include <gmp.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_DEPTH 128
#define DEFAULT_SIZE 7
#define MAX_SIZE_OPTION 1000000UL
#define VERIFIER_ID "B-c-gmp"
#define HEADER "P02_VERIFIER B C+GMP cross-multiplication"

enum { EXIT_ACCEPT = 0, EXIT_REJECT = 1, EXIT_MALFORMED = 2, EXIT_ACCEPT_ZERO_SQUARE = 3 };

static const char *verdict_name(int code)
{
    switch (code) {
    case EXIT_ACCEPT: return "ACCEPT";
    case EXIT_REJECT: return "REJECT";
    case EXIT_ACCEPT_ZERO_SQUARE: return "ACCEPT_ZERO_SQUARE";
    default: return "MALFORMED";
    }
}

/* --stream exits with the worst verdict: ACCEPT < ACCEPT_ZERO_SQUARE < REJECT < MALFORMED. */
static int severity(int code)
{
    switch (code) {
    case EXIT_ACCEPT: return 0;
    case EXIT_ACCEPT_ZERO_SQUARE: return 1;
    case EXIT_REJECT: return 2;
    default: return 3;
    }
}

/* ------------------------------------------------------------------ memory */

static void *xrealloc(void *ptr, size_t bytes)
{
    void *out = realloc(ptr, bytes ? bytes : 1);
    if (!out) {
        fputs("OUT_OF_MEMORY\n", stderr);
        exit(EXIT_MALFORMED);
    }
    return out;
}

typedef struct {
    unsigned char *b;
    size_t n, cap;
} Buf;

static void buf_put(Buf *buf, unsigned char c)
{
    if (buf->n == buf->cap) {
        buf->cap = buf->cap ? 2 * buf->cap : 32;
        buf->b = xrealloc(buf->b, buf->cap);
    }
    buf->b[buf->n++] = c;
}

static void buf_free(Buf *buf)
{
    free(buf->b);
    buf->b = NULL;
    buf->n = buf->cap = 0;
}

typedef struct {
    size_t *v;
    size_t n, cap;
} IdxList;

static void idx_push(IdxList *list, size_t x)
{
    if (list->n == list->cap) {
        list->cap = list->cap ? 2 * list->cap : 16;
        list->v = xrealloc(list->v, list->cap * sizeof(size_t));
    }
    list->v[list->n++] = x;
}

/* ------------------------------------------------------------------ parser */

typedef struct {
    Buf text;       /* decoded string contents, or the raw integer token */
    int is_string;
} RawElem;

typedef struct {
    const unsigned char *s;
    size_t n, i;
    int failed;
    char err[200];
    int have_elements;
    RawElem *el;
    size_t nel, capel;
} Parser;

static int fail(Parser *p, const char *fmt, ...)
{
    if (!p->failed) {
        va_list ap;
        p->failed = 1;
        va_start(ap, fmt);
        vsnprintf(p->err, sizeof p->err, fmt, ap);
        va_end(ap);
    }
    return 0;
}

/* RFC 3629: shortest form only, no surrogates, nothing above U+10FFFF. */
static int utf8_valid(const unsigned char *s, size_t n, size_t *bad)
{
    size_t i = 0;
    while (i < n) {
        unsigned c = s[i], cp, min;
        size_t len, k;
        if (c < 0x80) {
            i++;
            continue;
        }
        if (c >= 0xC2 && c <= 0xDF) {
            len = 2; cp = c & 0x1F; min = 0x80;
        } else if (c >= 0xE0 && c <= 0xEF) {
            len = 3; cp = c & 0x0F; min = 0x800;
        } else if (c >= 0xF0 && c <= 0xF4) {
            len = 4; cp = c & 0x07; min = 0x10000;
        } else {
            *bad = i;
            return 0;
        }
        if (n - i < len) {
            *bad = i;
            return 0;
        }
        for (k = 1; k < len; k++) {
            unsigned d = s[i + k];
            if ((d & 0xC0) != 0x80) {
                *bad = i;
                return 0;
            }
            cp = (cp << 6) | (d & 0x3F);
        }
        if (cp < min || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) {
            *bad = i;
            return 0;
        }
        i += len;
    }
    return 1;
}

static int is_ws(unsigned char c) { return c == ' ' || c == '\t' || c == '\n' || c == '\r'; }
static int is_digit(unsigned char c) { return c >= '0' && c <= '9'; }

static void skip_ws(Parser *p)
{
    while (p->i < p->n && is_ws(p->s[p->i]))
        p->i++;
}

static int hex4(const Parser *p, size_t at, unsigned *out)
{
    unsigned v = 0;
    size_t k;
    if (at > p->n || p->n - at < 4)
        return 0;
    for (k = 0; k < 4; k++) {
        unsigned char c = p->s[at + k];
        unsigned d;
        if (c >= '0' && c <= '9') d = c - '0';
        else if (c >= 'a' && c <= 'f') d = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;
        else return 0;
        v = 16 * v + d;
    }
    *out = v;
    return 1;
}

/* Encode a code point (lone surrogates included, as 3 bytes) so that two
 * decoded strings are equal iff their code point sequences are equal. */
static void put_codepoint(Buf *out, unsigned cp)
{
    if (cp < 0x80) {
        buf_put(out, (unsigned char)cp);
    } else if (cp < 0x800) {
        buf_put(out, (unsigned char)(0xC0 | (cp >> 6)));
        buf_put(out, (unsigned char)(0x80 | (cp & 0x3F)));
    } else if (cp < 0x10000) {
        buf_put(out, (unsigned char)(0xE0 | (cp >> 12)));
        buf_put(out, (unsigned char)(0x80 | ((cp >> 6) & 0x3F)));
        buf_put(out, (unsigned char)(0x80 | (cp & 0x3F)));
    } else {
        buf_put(out, (unsigned char)(0xF0 | (cp >> 18)));
        buf_put(out, (unsigned char)(0x80 | ((cp >> 12) & 0x3F)));
        buf_put(out, (unsigned char)(0x80 | ((cp >> 6) & 0x3F)));
        buf_put(out, (unsigned char)(0x80 | (cp & 0x3F)));
    }
}

/* At an opening quote. Decodes the string into out. */
static int parse_string(Parser *p, Buf *out)
{
    p->i++;
    for (;;) {
        unsigned char c;
        if (p->i >= p->n)
            return fail(p, "unterminated string");
        c = p->s[p->i];
        if (c == '"') {
            p->i++;
            return 1;
        }
        if (c < 0x20)
            return fail(p, "control character in a string at byte %lu", (unsigned long)p->i);
        if (c != '\\') {
            buf_put(out, c);
            p->i++;
            continue;
        }
        if (p->i + 1 >= p->n)
            return fail(p, "unterminated string");
        switch (p->s[p->i + 1]) {
        case '"': buf_put(out, '"'); break;
        case '\\': buf_put(out, '\\'); break;
        case '/': buf_put(out, '/'); break;
        case 'b': buf_put(out, 0x08); break;
        case 'f': buf_put(out, 0x0C); break;
        case 'n': buf_put(out, 0x0A); break;
        case 'r': buf_put(out, 0x0D); break;
        case 't': buf_put(out, 0x09); break;
        case 'u': {
            unsigned v, w;
            if (!hex4(p, p->i + 2, &v))
                return fail(p, "bad \\u escape at byte %lu", (unsigned long)p->i);
            p->i += 6;
            if (v >= 0xD800 && v <= 0xDBFF && p->n - p->i >= 6 && p->s[p->i] == '\\'
                && p->s[p->i + 1] == 'u' && hex4(p, p->i + 2, &w) && w >= 0xDC00 && w <= 0xDFFF) {
                v = 0x10000 + ((v - 0xD800) << 10) + (w - 0xDC00);
                p->i += 6;
            }
            put_codepoint(out, v);
            continue;
        }
        default:
            return fail(p, "invalid escape at byte %lu", (unsigned long)p->i);
        }
        p->i += 2;
    }
}

/* -?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)? ; *is_int says no fraction/exponent. */
static int parse_number(Parser *p, int *is_int)
{
    *is_int = 1;
    if (p->i < p->n && p->s[p->i] == '-')
        p->i++;
    if (p->i >= p->n)
        return fail(p, "truncated number");
    if (p->s[p->i] == '0') {
        p->i++;
    } else if (p->s[p->i] >= '1' && p->s[p->i] <= '9') {
        while (p->i < p->n && is_digit(p->s[p->i]))
            p->i++;
    } else {
        return fail(p, "invalid number at byte %lu", (unsigned long)p->i);
    }
    if (p->i < p->n && p->s[p->i] == '.') {
        p->i++;
        if (p->i >= p->n || !is_digit(p->s[p->i]))
            return fail(p, "invalid number fraction at byte %lu", (unsigned long)p->i);
        while (p->i < p->n && is_digit(p->s[p->i]))
            p->i++;
        *is_int = 0;
    }
    if (p->i < p->n && (p->s[p->i] == 'e' || p->s[p->i] == 'E')) {
        p->i++;
        if (p->i < p->n && (p->s[p->i] == '+' || p->s[p->i] == '-'))
            p->i++;
        if (p->i >= p->n || !is_digit(p->s[p->i]))
            return fail(p, "invalid number exponent at byte %lu", (unsigned long)p->i);
        while (p->i < p->n && is_digit(p->s[p->i]))
            p->i++;
        *is_int = 0;
    }
    return 1;
}

static int parse_value(Parser *p, int level);

static int parse_literal(Parser *p, const char *word)
{
    size_t len = strlen(word);
    if (p->n - p->i < len || memcmp(p->s + p->i, word, len) != 0)
        return fail(p, "invalid literal at byte %lu", (unsigned long)p->i);
    p->i += len;
    return 1;
}

/* At '['. level = nesting level of this array (top-level container = 1). */
static int parse_array(Parser *p, int level)
{
    if (level > MAX_DEPTH)
        return fail(p, "JSON nesting deeper than %d", MAX_DEPTH);
    p->i++;
    skip_ws(p);
    if (p->i < p->n && p->s[p->i] == ']') {
        p->i++;
        return 1;
    }
    for (;;) {
        if (!parse_value(p, level))
            return 0;
        skip_ws(p);
        if (p->i >= p->n)
            return fail(p, "unterminated array");
        if (p->s[p->i] == ',') {
            p->i++;
            continue;
        }
        if (p->s[p->i] == ']') {
            p->i++;
            return 1;
        }
        return fail(p, "expected ',' or ']' at byte %lu", (unsigned long)p->i);
    }
}

/* The value of the top-level key "elements". level = the top object's level. */
static int parse_elements(Parser *p, int level)
{
    size_t index = 0;
    skip_ws(p);
    if (p->i >= p->n || p->s[p->i] != '[')
        return fail(p, "\"elements\" must be an array");
    if (level + 1 > MAX_DEPTH)
        return fail(p, "JSON nesting deeper than %d", MAX_DEPTH);
    p->have_elements++;
    p->i++;
    skip_ws(p);
    if (p->i < p->n && p->s[p->i] == ']') {
        p->i++;
        return 1;
    }
    for (;;) {
        RawElem e;
        unsigned char c;
        index++;
        memset(&e, 0, sizeof e);
        skip_ws(p);
        if (p->i >= p->n)
            return fail(p, "unterminated array");
        c = p->s[p->i];
        if (c == '"') {
            e.is_string = 1;
            if (!parse_string(p, &e.text)) {
                buf_free(&e.text);
                return 0;
            }
        } else if (c == '-' || is_digit(c)) {
            size_t start = p->i, k;
            int is_int;
            if (!parse_number(p, &is_int))
                return 0;
            if (!is_int)
                return fail(p, "element %lu is a JSON number with a fraction or exponent",
                            (unsigned long)index);
            for (k = start; k < p->i; k++)
                buf_put(&e.text, p->s[k]);
        } else {
            return fail(p, "element %lu must be a JSON string or a JSON integer",
                        (unsigned long)index);
        }
        if (p->nel == p->capel) {
            p->capel = p->capel ? 2 * p->capel : 16;
            p->el = xrealloc(p->el, p->capel * sizeof(RawElem));
        }
        p->el[p->nel++] = e;
        skip_ws(p);
        if (p->i >= p->n)
            return fail(p, "unterminated array");
        if (p->s[p->i] == ',') {
            p->i++;
            continue;
        }
        if (p->s[p->i] == ']') {
            p->i++;
            return 1;
        }
        return fail(p, "expected ',' or ']' at byte %lu", (unsigned long)p->i);
    }
}

static int key_cmp(const void *x, const void *y)
{
    const Buf *a = x, *b = y;
    size_t common = a->n < b->n ? a->n : b->n;
    int c = common ? memcmp(a->b, b->b, common) : 0;
    if (c)
        return c;
    return (a->n > b->n) - (a->n < b->n);
}

/* At '{'. level = nesting level of this object. */
static int parse_object(Parser *p, int level, int is_top)
{
    Buf *keys = NULL;
    size_t nkeys = 0, capkeys = 0, k;
    int ok = 0;
    if (level > MAX_DEPTH)
        return fail(p, "JSON nesting deeper than %d", MAX_DEPTH);
    p->i++;
    skip_ws(p);
    if (p->i < p->n && p->s[p->i] == '}') {
        p->i++;
        return 1;
    }
    for (;;) {
        Buf key;
        memset(&key, 0, sizeof key);
        skip_ws(p);
        if (p->i >= p->n || p->s[p->i] != '"') {
            fail(p, "expected a string key at byte %lu", (unsigned long)p->i);
            break;
        }
        if (!parse_string(p, &key)) {
            buf_free(&key);
            break;
        }
        if (nkeys == capkeys) {
            capkeys = capkeys ? 2 * capkeys : 8;
            keys = xrealloc(keys, capkeys * sizeof(Buf));
        }
        keys[nkeys++] = key;
        skip_ws(p);
        if (p->i >= p->n || p->s[p->i] != ':') {
            fail(p, "expected ':' at byte %lu", (unsigned long)p->i);
            break;
        }
        p->i++;
        if (is_top && key.n == 8 && memcmp(key.b, "elements", 8) == 0) {
            if (!parse_elements(p, level))
                break;
        } else if (!parse_value(p, level)) {
            break;
        }
        skip_ws(p);
        if (p->i >= p->n) {
            fail(p, "unterminated object");
            break;
        }
        if (p->s[p->i] == ',') {
            p->i++;
            continue;
        }
        if (p->s[p->i] == '}') {
            p->i++;
            ok = 1;
            break;
        }
        fail(p, "expected ',' or '}' at byte %lu", (unsigned long)p->i);
        break;
    }
    if (ok && nkeys > 1) {
        qsort(keys, nkeys, sizeof(Buf), key_cmp);
        for (k = 1; k < nkeys; k++)
            if (key_cmp(&keys[k - 1], &keys[k]) == 0) {
                ok = fail(p, "duplicate key in a JSON object");
                break;
            }
    }
    for (k = 0; k < nkeys; k++)
        buf_free(&keys[k]);
    free(keys);
    return ok;
}

/* A value inside a container at nesting level `level` (0 for the top). */
static int parse_value(Parser *p, int level)
{
    unsigned char c;
    skip_ws(p);
    if (p->i >= p->n)
        return fail(p, "expected a value at end of input");
    c = p->s[p->i];
    if (c == '{')
        return parse_object(p, level + 1, 0);
    if (c == '[')
        return parse_array(p, level + 1);
    if (c == '"') {
        Buf scratch;
        int ok;
        memset(&scratch, 0, sizeof scratch);
        ok = parse_string(p, &scratch);
        buf_free(&scratch);
        return ok;
    }
    if (c == '-' || is_digit(c)) {
        int is_int;
        return parse_number(p, &is_int);
    }
    if (c == 't')
        return parse_literal(p, "true");
    if (c == 'f')
        return parse_literal(p, "false");
    if (c == 'n')
        return parse_literal(p, "null");
    return fail(p, "expected a value at byte %lu", (unsigned long)p->i);
}

static int parse_document(Parser *p)
{
    size_t bad = 0;
    if (!utf8_valid(p->s, p->n, &bad))
        return fail(p, "input is not valid UTF-8 (byte %lu)", (unsigned long)bad);
    skip_ws(p);
    if (p->i >= p->n)
        return fail(p, "empty input");
    if (p->s[p->i] != '{')
        return fail(p, "top-level JSON value must be an object");
    if (!parse_object(p, 1, 1))
        return 0;
    skip_ws(p);
    if (p->i != p->n)
        return fail(p, "trailing data at byte %lu", (unsigned long)p->i);
    if (!p->have_elements)
        return fail(p, "missing key \"elements\"");
    if (p->nel < 2)
        return fail(p, "at least 2 elements are required");
    return 1;
}

/* ------------------------------------------------------ element -> (p, q) */

static void digits_to_mpz(mpz_t z, const unsigned char *s, size_t len)
{
    char *tmp = xrealloc(NULL, len + 1);
    memcpy(tmp, s, len);
    tmp[len] = '\0';
    if (mpz_set_str(z, tmp, 10) != 0) { /* cannot happen: only digits get here */
        fputs("INTERNAL_ERROR mpz_set_str\n", stderr);
        exit(EXIT_MALFORMED);
    }
    free(tmp);
}

/* Integer token -?digits, or string [+-]?digits(/[+-]?digits)?, q != 0. */
static int element_value(Parser *p, const RawElem *e, size_t index, mpz_t num, mpz_t den)
{
    const unsigned char *s = e->text.b;
    size_t n = e->text.n, i = 0, start;
    int negative = 0;
    if (i < n && (s[i] == '+' || s[i] == '-')) {
        if (!e->is_string && s[i] == '+')
            return fail(p, "internal: '+' in a JSON number");
        negative = s[i] == '-';
        i++;
    }
    start = i;
    while (i < n && is_digit(s[i]))
        i++;
    if (i == start)
        return fail(p, "element %lu is not a string of the form [+-]digits[/[+-]digits]",
                    (unsigned long)index);
    digits_to_mpz(num, s + start, i - start);
    if (negative)
        mpz_neg(num, num);
    mpz_set_ui(den, 1);
    if (i == n)
        return 1;
    if (!e->is_string || s[i] != '/')
        return fail(p, "element %lu is not a string of the form [+-]digits[/[+-]digits]",
                    (unsigned long)index);
    i++;
    negative = 0;
    if (i < n && (s[i] == '+' || s[i] == '-')) {
        negative = s[i] == '-';
        i++;
    }
    start = i;
    while (i < n && is_digit(s[i]))
        i++;
    if (i == start || i != n)
        return fail(p, "element %lu is not a string of the form [+-]digits[/[+-]digits]",
                    (unsigned long)index);
    digits_to_mpz(den, s + start, i - start);
    if (negative)
        mpz_neg(den, den);
    if (mpz_sgn(den) == 0)
        return fail(p, "element %lu has a zero denominator", (unsigned long)index);
    return 1;
}

/* ------------------------------------------------------------------ output */

typedef struct {
    unsigned long size; /* 0 = any */
    int strict, positive, quiet, stream;
} Options;

/* Print num/den in lowest terms, denominator positive, "p" when it is 1. */
static void print_canonical(const mpz_t num, const mpz_t den)
{
    mpz_t g, a, b;
    mpz_inits(g, a, b, NULL);
    mpz_gcd(g, num, den); /* den != 0, so g > 0 */
    mpz_divexact(a, num, g);
    mpz_divexact(b, den, g);
    if (mpz_sgn(b) < 0) {
        mpz_neg(a, a);
        mpz_neg(b, b);
    }
    if (mpz_cmp_ui(b, 1) == 0)
        gmp_printf("%Zd", a);
    else
        gmp_printf("%Zd/%Zd", a, b);
    mpz_clears(g, a, b, NULL);
}

static void print_index_list(const char *key, const IdxList *list)
{
    size_t k;
    printf(",\"%s\":[", key);
    for (k = 0; k < list->n; k++)
        printf(k ? ",%lu" : "%lu", (unsigned long)list->v[k]);
    printf("]");
}

static void print_pair_list(const char *key, const IdxList *list)
{
    size_t k;
    printf(",\"%s\":[", key);
    for (k = 0; k + 1 < list->n; k += 2)
        printf(k ? ",[%lu,%lu]" : "[%lu,%lu]", (unsigned long)list->v[k],
               (unsigned long)list->v[k + 1]);
    printf("]");
}

/* JSON string body for an error text (ASCII built by this program). */
static void print_json_text(const char *s)
{
    for (; *s; s++) {
        unsigned char c = (unsigned char)*s;
        if (c == '"' || c == '\\')
            printf("\\%c", c);
        else if (c < 0x20 || c >= 0x7F)
            printf("\\u%04x", c);
        else
            putchar(c);
    }
}

/* ------------------------------------------------------------------- check */

/* Verify one certificate held in s[0..n) and print its block. */
static int verify_one(const unsigned char *s, size_t n, const Options *o)
{
    Parser p;
    mpz_t *P = NULL, *Q = NULL;
    mpz_t N, D, T, root, rem, t1, t2;
    IdxList zero_el = {0}, neg_el = {0}, dup = {0}, nonsq = {0}, zsq = {0};
    size_t m, i, j, square_count = 0;
    int code, nreasons = 0;
    const char *reasons[6];

    memset(&p, 0, sizeof p);
    p.s = s;
    p.n = n;
    if (parse_document(&p)) {
        P = xrealloc(NULL, p.nel * sizeof(mpz_t));
        Q = xrealloc(NULL, p.nel * sizeof(mpz_t));
        for (i = 0; i < p.nel; i++)
            mpz_inits(P[i], Q[i], NULL);
        for (i = 0; i < p.nel && !p.failed; i++)
            element_value(&p, &p.el[i], i + 1, P[i], Q[i]);
    }
    m = p.nel;
    for (i = 0; i < p.nel; i++)
        buf_free(&p.el[i].text);
    free(p.el);
    if (p.failed) {
        if (P) {
            for (i = 0; i < m; i++)
                mpz_clears(P[i], Q[i], NULL);
            free(P);
            free(Q);
        }
        printf("MALFORMED %s\nVERDICT MALFORMED\n", p.err);
        printf("P02_SUMMARY {\"verifier\":\"%s\",\"verdict\":\"MALFORMED\",\"exit\":2,\"error\":\"",
               VERIFIER_ID);
        print_json_text(p.err);
        printf("\"}\n");
        return EXIT_MALFORMED;
    }

    printf("m=%lu\n", (unsigned long)m);
    if (!o->quiet)
        for (i = 0; i < m; i++) {
            printf("a%lu = ", (unsigned long)(i + 1));
            print_canonical(P[i], Q[i]);
            printf("\n");
        }
    for (i = 0; i < m; i++) {
        if (mpz_sgn(P[i]) == 0)
            idx_push(&zero_el, i + 1);
        if (mpz_sgn(P[i]) * mpz_sgn(Q[i]) < 0)
            idx_push(&neg_el, i + 1);
    }

    mpz_inits(N, D, T, root, rem, t1, t2, NULL);
    for (i = 0; i < m; i++)
        for (j = i + 1; j < m; j++) {
            int sign;
            mpz_mul(t1, P[i], Q[j]);
            mpz_mul(t2, P[j], Q[i]);
            if (mpz_cmp(t1, t2) == 0) {
                idx_push(&dup, i + 1);
                idx_push(&dup, j + 1);
            }
            mpz_mul(N, P[i], P[j]);
            mpz_addmul(N, Q[i], Q[j]);
            mpz_mul(D, Q[i], Q[j]);
            mpz_mul(T, N, D);
            sign = mpz_sgn(T);
            if (!o->quiet) {
                printf("pair %lu %lu: a%lu*a%lu+1 = ", (unsigned long)(i + 1), (unsigned long)(j + 1),
                       (unsigned long)(i + 1), (unsigned long)(j + 1));
                print_canonical(N, D);
            }
            if (sign < 0) {
                idx_push(&nonsq, i + 1);
                idx_push(&nonsq, j + 1);
                if (!o->quiet)
                    printf(" NOT_SQUARE (negative)\n");
            } else if (sign == 0) {
                idx_push(&zsq, i + 1);
                idx_push(&zsq, j + 1);
                if (!o->quiet)
                    printf(" = (0)^2 ZERO_SQUARE\n");
            } else {
                int is_square;
                mpz_sqrtrem(root, rem, T);
                is_square = mpz_sgn(rem) == 0;
                if (is_square != (mpz_perfect_square_p(T) != 0)) {
                    fputs("INTERNAL_ERROR sqrtrem and perfect_square_p disagree\n", stderr);
                    exit(EXIT_MALFORMED);
                }
                if (is_square) {
                    square_count++;
                    if (!o->quiet) {
                        mpz_abs(t1, D);
                        printf(" = (");
                        print_canonical(root, t1);
                        printf(")^2\n");
                    }
                } else {
                    idx_push(&nonsq, i + 1);
                    idx_push(&nonsq, j + 1);
                    if (!o->quiet)
                        printf(" NOT_SQUARE\n");
                }
            }
        }
    mpz_clears(N, D, T, root, rem, t1, t2, NULL);
    for (i = 0; i < m; i++)
        mpz_clears(P[i], Q[i], NULL);
    free(P);
    free(Q);

    if (o->size && m != o->size) {
        reasons[nreasons++] = "SIZE_MISMATCH";
        printf("SIZE_MISMATCH m=%lu required=%lu\n", (unsigned long)m, o->size);
    }
    if (zero_el.n) {
        reasons[nreasons++] = "ZERO_ELEMENT";
        for (i = 0; i < zero_el.n; i++)
            printf("ZERO_ELEMENT a%lu\n", (unsigned long)zero_el.v[i]);
    }
    if (o->positive && neg_el.n) {
        reasons[nreasons++] = "NEGATIVE_ELEMENT";
        for (i = 0; i < neg_el.n; i++)
            printf("NEGATIVE_ELEMENT a%lu\n", (unsigned long)neg_el.v[i]);
    }
    if (dup.n) {
        reasons[nreasons++] = "DUPLICATE";
        for (i = 0; i < dup.n; i += 2)
            printf("DUPLICATE a%lu a%lu\n", (unsigned long)dup.v[i], (unsigned long)dup.v[i + 1]);
    }
    if (nonsq.n) {
        reasons[nreasons++] = "NOT_SQUARE";
        for (i = 0; i < nonsq.n; i += 2)
            printf("NOT_SQUARE pair %lu %lu\n", (unsigned long)nonsq.v[i], (unsigned long)nonsq.v[i + 1]);
    }
    for (i = 0; i < zsq.n; i += 2) {
        unsigned long a = zsq.v[i], b = zsq.v[i + 1];
        if (o->strict)
            printf("ZERO_SQUARE pair %lu %lu: a%lu*a%lu+1 = 0, rejected under --strict\n", a, b, a, b);
        else
            printf("WARNING ZERO_SQUARE pair %lu %lu: a%lu*a%lu+1 = 0 = 0^2, "
                   "accepted only under the literal convention (--strict rejects it)\n", a, b, a, b);
    }
    if (o->strict && zsq.n)
        reasons[nreasons++] = "ZERO_SQUARE_STRICT";
    if (nreasons)
        code = EXIT_REJECT;
    else if (zsq.n)
        code = EXIT_ACCEPT_ZERO_SQUARE;
    else
        code = EXIT_ACCEPT;

    printf("VERDICT %s\n", verdict_name(code));
    printf("P02_SUMMARY {\"verifier\":\"%s\",\"verdict\":\"%s\",\"exit\":%d,\"m\":%lu,",
           VERIFIER_ID, verdict_name(code), code, (unsigned long)m);
    if (o->size)
        printf("\"size_required\":%lu,", o->size);
    else
        printf("\"size_required\":null,");
    printf("\"strict\":%s,\"positive\":%s,\"pairs\":%lu,\"square_pairs\":%lu,"
           "\"zero_square_pairs\":%lu,\"nonsquare_pairs\":%lu,\"flags\":[%s],\"reasons\":[",
           o->strict ? "true" : "false", o->positive ? "true" : "false",
           (unsigned long)(m * (m - 1) / 2), (unsigned long)square_count,
           (unsigned long)(zsq.n / 2), (unsigned long)(nonsq.n / 2), zsq.n ? "\"ZERO_SQUARE\"" : "");
    for (i = 0; i < (size_t)nreasons; i++)
        printf(i ? ",\"%s\"" : "\"%s\"", reasons[i]);
    printf("]");
    print_index_list("zero_elements", &zero_el);
    print_index_list("negative_elements", &neg_el);
    print_pair_list("duplicate_pairs", &dup);
    print_pair_list("nonsquare_list", &nonsq);
    print_pair_list("zero_square_list", &zsq);
    printf("}\n");

    free(zero_el.v);
    free(neg_el.v);
    free(dup.v);
    free(nonsq.v);
    free(zsq.v);
    return code;
}

/* -------------------------------------------------------------------- main */

static void usage(FILE *f)
{
    fputs("usage: p02_verify [--size N|any] [--strict] [--positive] [--quiet] [--stream] CERT.json|-\n"
          "  --size N    require exactly N elements (default 7); --size any allows any m >= 2\n"
          "  --strict    reject a pair with a_i*a_j+1 = 0 (default: verdict ACCEPT_ZERO_SQUARE, exit 3)\n"
          "  --positive  also require every element > 0\n"
          "  --quiet     omit the per-element and per-pair lines\n"
          "  --stream    one certificate per line; blank lines are skipped\n"
          "exit: 0 ACCEPT, 1 REJECT, 2 MALFORMED / usage error / unreadable input / output or\n"
          "internal error (no verdict), 3 ACCEPT_ZERO_SQUARE (valid only if a_i*a_j+1 = 0 counts)\n", f);
}

/* Flush stdout. A failed write is never a verdict: exit 2 with OUTPUT_ERROR. */
static int finish_output(int code)
{
    if (fflush(stdout) != 0 || ferror(stdout)) {
        fputs("OUTPUT_ERROR cannot write standard output\n", stderr);
        return EXIT_MALFORMED;
    }
    return code;
}

static int usage_error(const char *what)
{
    fprintf(stderr, "USAGE_ERROR %s\n", what);
    usage(stderr);
    return EXIT_MALFORMED;
}

/* "any" -> 0; else 1 to 7 decimal digits with value 2..MAX_SIZE_OPTION. */
static int parse_size(const char *text, unsigned long *out)
{
    size_t len = strlen(text), k;
    unsigned long v = 0;
    if (strcmp(text, "any") == 0) {
        *out = 0;
        return 1;
    }
    if (len == 0 || len > 7)
        return 0;
    for (k = 0; k < len; k++) {
        if (!is_digit((unsigned char)text[k]))
            return 0;
        v = 10 * v + (unsigned long)(text[k] - '0');
    }
    if (v < 2 || v > MAX_SIZE_OPTION)
        return 0;
    *out = v;
    return 1;
}

static int read_all(const char *path, Buf *out)
{
    FILE *f = strcmp(path, "-") == 0 ? stdin : fopen(path, "rb");
    unsigned char chunk[65536];
    size_t got;
    int ok;
    if (!f)
        return 0;
    while ((got = fread(chunk, 1, sizeof chunk, f)) > 0) {
        if (out->cap - out->n < got) {
            while (out->cap - out->n < got)
                out->cap = out->cap ? 2 * out->cap : sizeof chunk;
            out->b = xrealloc(out->b, out->cap);
        }
        memcpy(out->b + out->n, chunk, got);
        out->n += got;
    }
    ok = !ferror(f);
    if (f != stdin)
        fclose(f);
    return ok;
}

int main(int argc, char **argv)
{
    Options o;
    const char *path = NULL;
    Buf input = {0};
    int k, code;

    memset(&o, 0, sizeof o);
    o.size = DEFAULT_SIZE;
    for (k = 1; k < argc; k++) {
        const char *a = argv[k];
        if (strcmp(a, "--strict") == 0) {
            o.strict = 1;
        } else if (strcmp(a, "--positive") == 0) {
            o.positive = 1;
        } else if (strcmp(a, "--quiet") == 0) {
            o.quiet = 1;
        } else if (strcmp(a, "--stream") == 0) {
            o.stream = 1;
        } else if (strcmp(a, "-h") == 0 || strcmp(a, "--help") == 0) {
            usage(stdout);
            return finish_output(0);
        } else if (strcmp(a, "--size") == 0 || strncmp(a, "--size=", 7) == 0) {
            const char *value = a[6] == '=' ? a + 7 : (k + 1 < argc ? argv[++k] : NULL);
            if (!value)
                return usage_error("--size needs a value");
            if (!parse_size(value, &o.size))
                return usage_error("--size must be 'any' or an integer 2..1000000");
        } else if (a[0] == '-' && a[1] != '\0') {
            return usage_error("unknown option");
        } else if (path) {
            return usage_error("more than one input file");
        } else {
            path = a;
        }
    }
    if (!path)
        return usage_error("no input file (use - for stdin)");
    if (!read_all(path, &input)) {
        fprintf(stderr, "CANNOT_READ %s\n", path);
        buf_free(&input);
        return EXIT_MALFORMED;
    }

    printf("%s\n", HEADER);
    if (o.size)
        printf("options size=%lu strict=%d positive=%d\n", o.size, o.strict, o.positive);
    else
        printf("options size=any strict=%d positive=%d\n", o.strict, o.positive);

    if (!o.stream) {
        code = verify_one(input.b ? input.b : (const unsigned char *)"", input.n, &o);
    } else {
        size_t start = 0, line_no = 0, counts[4] = {0, 0, 0, 0}, total;
        code = EXIT_ACCEPT;
        while (start <= input.n) {
            size_t end = start, k2;
            int blank = 1, c;
            while (end < input.n && input.b[end] != '\n')
                end++;
            line_no++;
            for (k2 = start; k2 < end; k2++) /* blank: only space, tab, CR (not VT or FF) */
                if (input.b[k2] != ' ' && input.b[k2] != '\t' && input.b[k2] != '\r') {
                    blank = 0;
                    break;
                }
            if (!blank) {
                printf("=== certificate %lu\n", (unsigned long)line_no);
                c = verify_one(input.b + start, end - start, &o);
                counts[c]++;
                if (severity(c) > severity(code))
                    code = c;
            }
            if (end >= input.n)
                break;
            start = end + 1;
        }
        total = counts[0] + counts[1] + counts[2] + counts[3];
        if (total == 0) {
            printf("NO_CERTIFICATES\n");
            code = EXIT_MALFORMED;
        }
        printf("P02_STREAM_SUMMARY {\"verifier\":\"%s\",\"certificates\":%lu,\"accept\":%lu,"
               "\"accept_zero_square\":%lu,\"reject\":%lu,\"malformed\":%lu,\"exit\":%d}\n",
               VERIFIER_ID, (unsigned long)total, (unsigned long)counts[EXIT_ACCEPT],
               (unsigned long)counts[EXIT_ACCEPT_ZERO_SQUARE], (unsigned long)counts[EXIT_REJECT],
               (unsigned long)counts[EXIT_MALFORMED], code);
    }
    buf_free(&input);
    return finish_output(code);
}
