//! p05_verify_rs -- third-author exact verifier for P05 congruence-cover certificates.
//!
//! Written from the definition only (not from any other P05 checker in this repository).
//!
//! Certificate: a JSON object {"n": int, "classes": [[a, m], ...], "family"?: "P"|"N3"|"M3", ...}.
//! Other keys are allowed and ignored (they must still be valid JSON).
//!
//! ACCEPT iff
//!   (1) every modulus m >= --min-modulus,
//!   (2) the moduli are pairwise distinct,
//!   (3) every x in [1, n] satisfies x == a (mod m) for exactly one class,
//!   (4) every class is satisfied by at least --min-hits elements of [1, n],
//!   and optionally
//!   (5) --family-check / --expect-family: family predicate
//!         P : every m >= 3;  N3 : no m divisible by 3;  M3 : every m divisible by 3,
//!   (6) --path-check: n equals the NNNN of a file named nNNNN.json, and the family field equals
//!       the parent directory name when that is P, N3 or M3,
//!   (7) --require-normalized: 1 <= a <= m.
//! The residue a may be any integer; it denotes the congruence class a mod m (Euclidean reduction).
//!
//! Condition (3) is decided by up to three algorithms that share no code beyond the parsed data:
//!   array   : mark every hit x in a byte array of length n (O(n + sum of hits));
//!   crt     : sum of arithmetic hit counts == n AND pairwise disjointness inside [1, n] via CRT
//!             (O(k^2), independent of n);
//!   literal : for each x in [1, n], count classes with x mod m == a mod m (O(n k), small n only).
//! Every algorithm that runs must agree, otherwise the result is INTERNAL_ERROR (exit 3).
//! All integers are exact (i64/u64/i128/u128; overflow checks are on in release builds).
//!
//! Exit status: 0 all ACCEPT; 1 some REJECT; 2 some MALFORMED / CANNOT_VERIFY or usage error;
//! 3 some INTERNAL_ERROR.  Priority 3 > 2 > 1.

use std::fs;
use std::io::{self, Read, Write};
use std::process;

// ------------------------------------------------------------------------------------------
// Minimal strict JSON (RFC 8259) parser
// ------------------------------------------------------------------------------------------

#[derive(Debug, Clone, PartialEq)]
enum Json {
    Null,
    Bool(bool),
    /// `int` is Some only for an integer literal (no fraction, no exponent) that fits in i128.
    Num { int: Option<i128>, integer_literal: bool, raw: String },
    Str(String),
    Arr(Vec<Json>),
    Obj(Vec<(String, Json)>),
}

const MAX_DEPTH: usize = 64;

struct Parser<'a> {
    b: &'a [u8],
    i: usize,
    depth: usize,
}

impl<'a> Parser<'a> {
    fn err<T>(&self, msg: &str) -> Result<T, String> {
        Err(format!("JSON syntax error at byte {}: {}", self.i, msg))
    }
    fn ws(&mut self) {
        while self.i < self.b.len() && matches!(self.b[self.i], b' ' | b'\t' | b'\n' | b'\r') {
            self.i += 1;
        }
    }
    fn peek(&self) -> Option<u8> {
        self.b.get(self.i).copied()
    }
    fn value(&mut self) -> Result<Json, String> {
        self.ws();
        match self.peek() {
            None => self.err("unexpected end of input"),
            Some(b'{') => self.object(),
            Some(b'[') => self.array(),
            Some(b'"') => Ok(Json::Str(self.string()?)),
            Some(b't') => self.lit("true", Json::Bool(true)),
            Some(b'f') => self.lit("false", Json::Bool(false)),
            Some(b'n') => self.lit("null", Json::Null),
            Some(c) if c == b'-' || c.is_ascii_digit() => self.number(),
            Some(c) => self.err(&format!("unexpected character 0x{:02x}", c)),
        }
    }
    fn lit(&mut self, word: &str, v: Json) -> Result<Json, String> {
        if self.b[self.i..].starts_with(word.as_bytes()) {
            self.i += word.len();
            Ok(v)
        } else {
            self.err("invalid literal")
        }
    }
    fn enter(&mut self) -> Result<(), String> {
        self.depth += 1;
        if self.depth > MAX_DEPTH {
            self.err("nesting too deep")
        } else {
            Ok(())
        }
    }
    fn object(&mut self) -> Result<Json, String> {
        self.enter()?;
        self.i += 1;
        let mut items: Vec<(String, Json)> = Vec::new();
        self.ws();
        if self.peek() == Some(b'}') {
            self.i += 1;
            self.depth -= 1;
            return Ok(Json::Obj(items));
        }
        loop {
            self.ws();
            if self.peek() != Some(b'"') {
                return self.err("expected string key");
            }
            let k = self.string()?;
            self.ws();
            if self.peek() != Some(b':') {
                return self.err("expected ':'");
            }
            self.i += 1;
            let v = self.value()?;
            if items.iter().any(|(kk, _)| *kk == k) {
                return self.err(&format!("duplicate key {:?}", k));
            }
            items.push((k, v));
            self.ws();
            match self.peek() {
                Some(b',') => self.i += 1,
                Some(b'}') => {
                    self.i += 1;
                    break;
                }
                _ => return self.err("expected ',' or '}'"),
            }
        }
        self.depth -= 1;
        Ok(Json::Obj(items))
    }
    fn array(&mut self) -> Result<Json, String> {
        self.enter()?;
        self.i += 1;
        let mut items: Vec<Json> = Vec::new();
        self.ws();
        if self.peek() == Some(b']') {
            self.i += 1;
            self.depth -= 1;
            return Ok(Json::Arr(items));
        }
        loop {
            items.push(self.value()?);
            self.ws();
            match self.peek() {
                Some(b',') => self.i += 1,
                Some(b']') => {
                    self.i += 1;
                    break;
                }
                _ => return self.err("expected ',' or ']'"),
            }
        }
        self.depth -= 1;
        Ok(Json::Arr(items))
    }
    fn hex4(&mut self) -> Result<u32, String> {
        if self.i + 4 > self.b.len() {
            return self.err("truncated \\u escape");
        }
        let mut v: u32 = 0;
        for _ in 0..4 {
            let c = self.b[self.i];
            let d = match c {
                b'0'..=b'9' => (c - b'0') as u32,
                b'a'..=b'f' => (c - b'a' + 10) as u32,
                b'A'..=b'F' => (c - b'A' + 10) as u32,
                _ => return self.err("bad hex digit in \\u escape"),
            };
            v = v * 16 + d;
            self.i += 1;
        }
        Ok(v)
    }
    fn string(&mut self) -> Result<String, String> {
        self.i += 1; // opening quote
        let mut out: Vec<u8> = Vec::new();
        loop {
            let c = match self.peek() {
                None => return self.err("unterminated string"),
                Some(c) => c,
            };
            self.i += 1;
            match c {
                b'"' => break,
                b'\\' => {
                    let e = match self.peek() {
                        None => return self.err("unterminated escape"),
                        Some(e) => e,
                    };
                    self.i += 1;
                    match e {
                        b'"' => out.push(b'"'),
                        b'\\' => out.push(b'\\'),
                        b'/' => out.push(b'/'),
                        b'b' => out.push(8),
                        b'f' => out.push(12),
                        b'n' => out.push(b'\n'),
                        b'r' => out.push(b'\r'),
                        b't' => out.push(b'\t'),
                        b'u' => {
                            let u1 = self.hex4()?;
                            let cp = if (0xD800..0xDC00).contains(&u1) {
                                if self.b[self.i..].starts_with(b"\\u") {
                                    self.i += 2;
                                    let u2 = self.hex4()?;
                                    if (0xDC00..0xE000).contains(&u2) {
                                        0x10000 + ((u1 - 0xD800) << 10) + (u2 - 0xDC00)
                                    } else {
                                        return self.err("invalid low surrogate");
                                    }
                                } else {
                                    return self.err("unpaired high surrogate");
                                }
                            } else if (0xDC00..0xE000).contains(&u1) {
                                return self.err("unpaired low surrogate");
                            } else {
                                u1
                            };
                            let ch = match char::from_u32(cp) {
                                Some(ch) => ch,
                                None => return self.err("invalid code point"),
                            };
                            let mut buf = [0u8; 4];
                            out.extend_from_slice(ch.encode_utf8(&mut buf).as_bytes());
                        }
                        _ => return self.err("invalid escape"),
                    }
                }
                c if c < 0x20 => return self.err("unescaped control character in string"),
                c => out.push(c),
            }
        }
        String::from_utf8(out).or_else(|_| self.err("string is not valid UTF-8"))
    }
    fn digits(&mut self) -> usize {
        let s = self.i;
        while let Some(c) = self.peek() {
            if c.is_ascii_digit() {
                self.i += 1;
            } else {
                break;
            }
        }
        self.i - s
    }
    fn number(&mut self) -> Result<Json, String> {
        let start = self.i;
        let neg = self.peek() == Some(b'-');
        if neg {
            self.i += 1;
        }
        let int_start = self.i;
        match self.peek() {
            Some(b'0') => self.i += 1,
            Some(c) if (b'1'..=b'9').contains(&c) => {
                self.digits();
            }
            _ => return self.err("invalid number"),
        }
        let int_end = self.i;
        let mut integer_literal = true;
        if self.peek() == Some(b'.') {
            integer_literal = false;
            self.i += 1;
            if self.digits() == 0 {
                return self.err("digit expected after '.'");
            }
        }
        if matches!(self.peek(), Some(b'e') | Some(b'E')) {
            integer_literal = false;
            self.i += 1;
            if matches!(self.peek(), Some(b'+') | Some(b'-')) {
                self.i += 1;
            }
            if self.digits() == 0 {
                return self.err("digit expected in exponent");
            }
        }
        let raw = String::from_utf8_lossy(&self.b[start..self.i]).into_owned();
        let mut int = None;
        if integer_literal {
            let mut v: i128 = 0;
            let mut ok = true;
            for &d in &self.b[int_start..int_end] {
                match v.checked_mul(10).and_then(|x| x.checked_add((d - b'0') as i128)) {
                    Some(x) => v = x,
                    None => {
                        ok = false;
                        break;
                    }
                }
            }
            if ok {
                int = Some(if neg { -v } else { v });
            }
        }
        Ok(Json::Num { int, integer_literal, raw })
    }
}

fn parse_json(bytes: &[u8]) -> Result<Json, String> {
    if let Err(e) = std::str::from_utf8(bytes) {
        return Err(format!("input is not valid UTF-8 ({})", e));
    }
    let mut p = Parser { b: bytes, i: 0, depth: 0 };
    let v = p.value()?;
    p.ws();
    if p.i != bytes.len() {
        return p.err("trailing data after the JSON value");
    }
    Ok(v)
}

// ------------------------------------------------------------------------------------------
// SHA-256 (FIPS 180-4), for reproducibility records
// ------------------------------------------------------------------------------------------

fn sha256_hex(data: &[u8]) -> String {
    const K: [u32; 64] = [
        0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
        0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
        0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
        0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
        0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
        0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
        0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
        0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
    ];
    let mut h: [u32; 8] = [
        0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
    ];
    let mut msg = data.to_vec();
    let bitlen = (data.len() as u64).wrapping_mul(8);
    msg.push(0x80);
    while msg.len() % 64 != 56 {
        msg.push(0);
    }
    msg.extend_from_slice(&bitlen.to_be_bytes());
    let mut w = [0u32; 64];
    for chunk in msg.chunks(64) {
        for t in 0..16 {
            w[t] = u32::from_be_bytes([chunk[4 * t], chunk[4 * t + 1], chunk[4 * t + 2], chunk[4 * t + 3]]);
        }
        for t in 16..64 {
            let s0 = w[t - 15].rotate_right(7) ^ w[t - 15].rotate_right(18) ^ (w[t - 15] >> 3);
            let s1 = w[t - 2].rotate_right(17) ^ w[t - 2].rotate_right(19) ^ (w[t - 2] >> 10);
            w[t] = w[t - 16].wrapping_add(s0).wrapping_add(w[t - 7]).wrapping_add(s1);
        }
        let (mut a, mut b, mut c, mut d, mut e, mut f, mut g, mut hh) =
            (h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7]);
        for t in 0..64 {
            let s1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
            let ch = (e & f) ^ ((!e) & g);
            let t1 = hh.wrapping_add(s1).wrapping_add(ch).wrapping_add(K[t]).wrapping_add(w[t]);
            let s0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
            let maj = (a & b) ^ (a & c) ^ (b & c);
            let t2 = s0.wrapping_add(maj);
            hh = g;
            g = f;
            f = e;
            e = d.wrapping_add(t1);
            d = c;
            c = b;
            b = a;
            a = t1.wrapping_add(t2);
        }
        h[0] = h[0].wrapping_add(a);
        h[1] = h[1].wrapping_add(b);
        h[2] = h[2].wrapping_add(c);
        h[3] = h[3].wrapping_add(d);
        h[4] = h[4].wrapping_add(e);
        h[5] = h[5].wrapping_add(f);
        h[6] = h[6].wrapping_add(g);
        h[7] = h[7].wrapping_add(hh);
    }
    h.iter().map(|x| format!("{:08x}", x)).collect()
}

// ------------------------------------------------------------------------------------------
// Certificate model
// ------------------------------------------------------------------------------------------

/// Supported magnitude for n, a, m: |v| <= 2^62.  Then every intermediate below fits:
/// sums of hit counts <= k * 2^62 < 2^127, lcm <= 2^124, x + m <= 2^63 in u64.
const LIM: i128 = 1i128 << 62;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Family {
    P,
    N3,
    M3,
}

impl Family {
    fn parse(s: &str) -> Option<Family> {
        match s {
            "P" => Some(Family::P),
            "N3" => Some(Family::N3),
            "M3" => Some(Family::M3),
            _ => None,
        }
    }
    fn name(self) -> &'static str {
        match self {
            Family::P => "P",
            Family::N3 => "N3",
            Family::M3 => "M3",
        }
    }
    fn holds(self, m: i64) -> bool {
        match self {
            Family::P => m >= 3,
            Family::N3 => m % 3 != 0,
            Family::M3 => m % 3 == 0,
        }
    }
    fn rule(self) -> &'static str {
        match self {
            Family::P => "every modulus >= 3",
            Family::N3 => "no modulus divisible by 3",
            Family::M3 => "every modulus divisible by 3",
        }
    }
}

#[derive(Debug, Clone)]
struct Cert {
    n: i64,
    classes: Vec<(i64, i64)>, // (a as written, m)
    family: Option<Family>,
}

fn json_int(v: &Json, what: &str) -> Result<i64, String> {
    match v {
        Json::Num { int: Some(x), .. } => {
            if *x < -LIM || *x > LIM {
                Err(format!("{} = {} is outside the supported range |v| <= 2^62", what, x))
            } else {
                Ok(*x as i64)
            }
        }
        Json::Num { integer_literal: true, raw, .. } => {
            Err(format!("{} = {} is outside the supported range |v| <= 2^62", what, raw))
        }
        Json::Num { raw, .. } => Err(format!("{} = {} is not an integer literal", what, raw)),
        other => Err(format!("{} must be an integer, found {}", what, kind(other))),
    }
}

fn kind(v: &Json) -> &'static str {
    match v {
        Json::Null => "null",
        Json::Bool(_) => "boolean",
        Json::Num { .. } => "number",
        Json::Str(_) => "string",
        Json::Arr(_) => "array",
        Json::Obj(_) => "object",
    }
}

fn cert_from_json(v: &Json) -> Result<Cert, String> {
    let items = match v {
        Json::Obj(items) => items,
        other => return Err(format!("top level must be an object, found {}", kind(other))),
    };
    let get = |k: &str| items.iter().find(|(kk, _)| kk == k).map(|(_, v)| v);
    let n = match get("n") {
        None => return Err("missing key \"n\"".into()),
        Some(v) => json_int(v, "n")?,
    };
    if n < 1 {
        return Err(format!("n = {} must be a positive integer", n));
    }
    let arr = match get("classes") {
        None => return Err("missing key \"classes\"".into()),
        Some(Json::Arr(a)) => a,
        Some(other) => return Err(format!("\"classes\" must be an array, found {}", kind(other))),
    };
    let mut classes = Vec::with_capacity(arr.len());
    for (i, c) in arr.iter().enumerate() {
        match c {
            Json::Arr(p) if p.len() == 2 => {
                let a = json_int(&p[0], &format!("classes[{}][0] (residue)", i))?;
                let m = json_int(&p[1], &format!("classes[{}][1] (modulus)", i))?;
                classes.push((a, m));
            }
            Json::Arr(p) => {
                return Err(format!("classes[{}] must have exactly 2 entries [a, m], found {}", i, p.len()))
            }
            other => return Err(format!("classes[{}] must be an array [a, m], found {}", i, kind(other))),
        }
    }
    let family = match get("family") {
        None => None,
        Some(Json::Str(s)) => match Family::parse(s) {
            Some(f) => Some(f),
            None => return Err(format!("\"family\" = {:?} is not one of \"P\", \"N3\", \"M3\"", s)),
        },
        Some(other) => return Err(format!("\"family\" must be a string, found {}", kind(other))),
    };
    Ok(Cert { n, classes, family })
}

// ------------------------------------------------------------------------------------------
// Exact arithmetic helpers
// ------------------------------------------------------------------------------------------

fn gcd_u64(mut a: u64, mut b: u64) -> u64 {
    while b != 0 {
        let t = a % b;
        a = b;
        b = t;
    }
    a
}

/// Inverse of a modulo m (m >= 1, gcd(a, m) = 1), result in [0, m).
fn inv_mod(a: i128, m: i128) -> i128 {
    if m == 1 {
        return 0;
    }
    let (mut old_r, mut r) = (a.rem_euclid(m), m);
    let (mut old_s, mut s) = (1i128, 0i128);
    while r != 0 {
        let q = old_r / r;
        let t = old_r - q * r;
        old_r = r;
        r = t;
        let t = old_s - q * s;
        old_s = s;
        s = t;
    }
    debug_assert_eq!(old_r, 1);
    old_s.rem_euclid(m)
}

/// Least positive element of the residue class a mod m (m >= 1), i.e. in [1, m].
fn least_pos(a: i64, m: i64) -> i64 {
    let r = a.rem_euclid(m);
    if r == 0 {
        m
    } else {
        r
    }
}

/// |{x in [1, n] : x == a (mod m)}| by arithmetic.
fn hits_arith(a: i64, m: i64, n: i64) -> i64 {
    let f = least_pos(a, m);
    if f > n {
        0
    } else {
        (n - f) / m + 1
    }
}

/// Least x >= 1 with x == a1 (mod m1) and x == a2 (mod m2), or None if the system is unsolvable.
/// Result is exact (u128/i128); it can be as large as lcm(m1, m2) <= 2^124.
fn crt_least_pos(a1: i64, m1: i64, a2: i64, m2: i64) -> Option<i128> {
    let r1 = a1.rem_euclid(m1) as i128;
    let r2 = a2.rem_euclid(m2) as i128;
    let g = gcd_u64(m1 as u64, m2 as u64) as i128;
    let diff = r2 - r1;
    if diff.rem_euclid(g) != 0 {
        return None;
    }
    let m1g = m1 as i128 / g;
    let m2g = m2 as i128 / g;
    let t = ((diff / g).rem_euclid(m2g) * inv_mod(m1g, m2g)).rem_euclid(m2g);
    let x0 = r1 + (m1 as i128) * t; // in [0, lcm)
    let l = (m1 as i128) * m2g;
    Some(if x0 == 0 { l } else { x0 })
}

// ------------------------------------------------------------------------------------------
// Verification
// ------------------------------------------------------------------------------------------

#[derive(Debug, Clone)]
struct Opts {
    min_modulus: i64,
    min_hits: i64,
    family_check: bool,
    expect_family: Option<Family>,
    expect_n: Option<i64>,
    path_check: bool,
    require_normalized: bool,
    literal_max: i64,
    literal_budget: i128,
    array_max: i64,
    pairwise_max: usize,
    methods_required: usize,
    jsonl: bool,
    quiet: bool,
}

impl Default for Opts {
    fn default() -> Self {
        Opts {
            min_modulus: 2,
            min_hits: 2,
            family_check: false,
            expect_family: None,
            expect_n: None,
            path_check: false,
            require_normalized: false,
            literal_max: 5000,
            literal_budget: 50_000_000,
            array_max: 400_000_000,
            pairwise_max: 20_000,
            methods_required: 1,
            jsonl: false,
            quiet: false,
        }
    }
}

#[derive(Debug)]
enum Outcome {
    Accept(String),
    Reject(Vec<String>),
    CannotVerify(String),
    Internal(String),
}

fn cls(c: &[(i64, i64)], i: usize) -> String {
    format!("#{} [{},{}]", i, c[i].0, c[i].1)
}

/// Coverage verdict of one algorithm: (exact?, human-readable reasons if not exact).
struct Coverage {
    exact: bool,
    reasons: Vec<String>,
}

fn coverage_array(c: &[(i64, i64)], n: i64, hits: &[i64]) -> Result<Coverage, String> {
    let nn = n as usize;
    let mut cnt = vec![0u8; nn + 1];
    for (i, &(a, m)) in c.iter().enumerate() {
        let mut x = least_pos(a, m) as u64;
        let step = m as u64;
        let mut h: i64 = 0;
        while x <= n as u64 {
            let slot = &mut cnt[x as usize];
            *slot = slot.saturating_add(1);
            h += 1;
            x += step;
        }
        if h != hits[i] {
            return Err(format!(
                "array hit count {} != arithmetic hit count {} for class {}",
                h,
                hits[i],
                cls(c, i)
            ));
        }
    }
    let mut uncovered = 0u64;
    let mut first_uncovered = 0i64;
    let mut multi = 0u64;
    let mut first_multi = 0i64;
    for x in 1..=nn {
        match cnt[x] {
            0 => {
                if uncovered == 0 {
                    first_uncovered = x as i64;
                }
                uncovered += 1;
            }
            1 => {}
            _ => {
                if multi == 0 {
                    first_multi = x as i64;
                }
                multi += 1;
            }
        }
    }
    let mut reasons = Vec::new();
    if uncovered > 0 {
        reasons.push(format!(
            "x={} is covered by no class ({} uncovered point(s) in [1,{}])",
            first_uncovered, uncovered, n
        ));
    }
    if multi > 0 {
        let who: Vec<String> = (0..c.len())
            .filter(|&i| (first_multi - c[i].0).rem_euclid(c[i].1) == 0)
            .map(|i| cls(c, i))
            .collect();
        reasons.push(format!(
            "x={} is covered by {} classes: {} ({} multiply covered point(s))",
            first_multi,
            who.len(),
            who.join(", "),
            multi
        ));
    }
    Ok(Coverage { exact: reasons.is_empty(), reasons })
}

fn coverage_crt(c: &[(i64, i64)], n: i64, hits: &[i64]) -> Coverage {
    let total: i128 = hits.iter().map(|&h| h as i128).sum();
    let mut reasons = Vec::new();
    let mut overlaps = 0u64;
    let mut first: Option<(usize, usize, i128)> = None;
    for i in 0..c.len() {
        if hits[i] == 0 {
            continue;
        }
        for j in (i + 1)..c.len() {
            if hits[j] == 0 {
                continue;
            }
            if let Some(x) = crt_least_pos(c[i].0, c[i].1, c[j].0, c[j].1) {
                if x <= n as i128 {
                    overlaps += 1;
                    if first.map_or(true, |(_, _, fx)| x < fx) {
                        first = Some((i, j, x));
                    }
                }
            }
        }
    }
    if let Some((i, j, x)) = first {
        reasons.push(format!(
            "classes {} and {} both contain x={} in [1,{}] ({} overlapping pair(s))",
            cls(c, i),
            cls(c, j),
            x,
            n,
            overlaps
        ));
    }
    if total != n as i128 {
        reasons.push(format!("sum of hit counts {} != n = {}", total, n));
    }
    Coverage { exact: reasons.is_empty(), reasons }
}

fn coverage_literal(c: &[(i64, i64)], n: i64, hits: &[i64]) -> Result<Coverage, String> {
    let res: Vec<(u64, u64)> = c.iter().map(|&(a, m)| (a.rem_euclid(m) as u64, m as u64)).collect();
    let mut per_class = vec![0i64; c.len()];
    let mut uncovered = 0u64;
    let mut multi = 0u64;
    let mut first_bad: Option<(i64, usize)> = None;
    for x in 1..=(n as u64) {
        let mut k = 0usize;
        for (i, &(r, m)) in res.iter().enumerate() {
            if x % m == r {
                k += 1;
                per_class[i] += 1;
            }
        }
        if k != 1 {
            if k == 0 {
                uncovered += 1;
            } else {
                multi += 1;
            }
            if first_bad.is_none() {
                first_bad = Some((x as i64, k));
            }
        }
    }
    for i in 0..c.len() {
        if per_class[i] != hits[i] {
            return Err(format!(
                "literal hit count {} != arithmetic hit count {} for class {}",
                per_class[i],
                hits[i],
                cls(c, i)
            ));
        }
    }
    let mut reasons = Vec::new();
    if let Some((x, k)) = first_bad {
        reasons.push(format!(
            "x={} satisfies {} congruences ({} uncovered, {} multiply covered point(s))",
            x, k, uncovered, multi
        ));
    }
    Ok(Coverage { exact: reasons.is_empty(), reasons })
}

fn verify(cert: &Cert, o: &Opts, path_n: Option<i64>, path_family: Option<Family>) -> Outcome {
    let c = &cert.classes;
    let n = cert.n;
    let mut reasons: Vec<String> = Vec::new();

    // Identity checks (file name / command line vs content).
    if let Some(pn) = path_n {
        if pn != n {
            reasons.push(format!("json n = {} does not match the file name (n = {})", n, pn));
        }
    }
    if let Some(e) = o.expect_n {
        if e != n {
            reasons.push(format!("json n = {} != --expect-n {}", n, e));
        }
    }
    if let Some(pf) = path_family {
        match cert.family {
            Some(f) if f == pf => {}
            Some(f) => reasons.push(format!(
                "json family \"{}\" does not match the directory name \"{}\"",
                f.name(),
                pf.name()
            )),
            None => reasons.push(format!(
                "json has no \"family\" field but the directory name says \"{}\"",
                pf.name()
            )),
        }
    }
    let mut pred: Option<Family> = None;
    if let Some(ef) = o.expect_family {
        if let Some(f) = cert.family {
            if f != ef {
                reasons.push(format!("json family \"{}\" != --expect-family {}", f.name(), ef.name()));
            }
        }
        pred = Some(ef);
    }
    if o.family_check {
        match cert.family {
            Some(f) => {
                if pred.is_none() {
                    pred = Some(f);
                }
            }
            None => reasons.push("no \"family\" field (required by --family-check)".into()),
        }
    }

    if c.is_empty() {
        reasons.push("empty class list".into());
        return Outcome::Reject(reasons);
    }

    // (1) minimum modulus
    let low: Vec<usize> = (0..c.len()).filter(|&i| c[i].1 < o.min_modulus).collect();
    if !low.is_empty() {
        reasons.push(format!(
            "modulus below --min-modulus {}: {} ({} such class(es))",
            o.min_modulus,
            cls(c, low[0]),
            low.len()
        ));
    }
    // (5) family predicate (only meaningful for m >= 1)
    if let Some(f) = pred {
        let bad: Vec<usize> = (0..c.len()).filter(|&i| !f.holds(c[i].1)).collect();
        if !bad.is_empty() {
            reasons.push(format!(
                "family {} predicate ({}) violated by {} ({} such class(es))",
                f.name(),
                f.rule(),
                cls(c, bad[0]),
                bad.len()
            ));
        }
    }
    // (2) pairwise distinct moduli
    let mut idx: Vec<usize> = (0..c.len()).collect();
    idx.sort_by_key(|&i| (c[i].1, i));
    let mut dup_groups = 0usize;
    let mut first_dup: Option<(usize, usize)> = None;
    for w in idx.windows(2) {
        if c[w[0]].1 == c[w[1]].1 {
            dup_groups += 1;
            if first_dup.is_none() {
                first_dup = Some((w[0], w[1]));
            }
        }
    }
    if let Some((i, j)) = first_dup {
        reasons.push(format!(
            "modulus {} used twice: {} and {} ({} repeated pair(s) of equal moduli)",
            c[i].1,
            cls(c, i),
            cls(c, j),
            dup_groups
        ));
    }
    // (7) normalization
    let non_norm = (0..c.len()).filter(|&i| !(1 <= c[i].0 && c[i].0 <= c[i].1)).count();
    if o.require_normalized && non_norm > 0 {
        let i = (0..c.len()).find(|&i| !(1 <= c[i].0 && c[i].0 <= c[i].1)).unwrap();
        reasons.push(format!(
            "residue not normalized to 1 <= a <= m: {} ({} such class(es))",
            cls(c, i),
            non_norm
        ));
    }
    // A modulus < 1 has no residue classes to count; stop here (min_modulus >= 1 guarantees a
    // reason was already recorded).
    if c.iter().any(|&(_, m)| m < 1) {
        return Outcome::Reject(reasons);
    }

    // (4) hit counts
    let hits: Vec<i64> = c.iter().map(|&(a, m)| hits_arith(a, m, n)).collect();
    let few: Vec<usize> = (0..c.len()).filter(|&i| hits[i] < o.min_hits).collect();
    if !few.is_empty() {
        reasons.push(format!(
            "class {} has {} point(s) in [1,{}] (< --min-hits {}); {} such class(es)",
            cls(c, few[0]),
            hits[few[0]],
            n,
            o.min_hits,
            few.len()
        ));
    }

    // (3) exact cover, by every applicable algorithm
    let mut verdicts: Vec<(&'static str, Coverage)> = Vec::new();
    if n <= o.array_max {
        match coverage_array(c, n, &hits) {
            Ok(v) => verdicts.push(("array", v)),
            Err(e) => return Outcome::Internal(e),
        }
    }
    if c.len() <= o.pairwise_max {
        verdicts.push(("crt", coverage_crt(c, n, &hits)));
    }
    if n <= o.literal_max && (n as i128) * (c.len() as i128) <= o.literal_budget {
        match coverage_literal(c, n, &hits) {
            Ok(v) => verdicts.push(("literal", v)),
            Err(e) => return Outcome::Internal(e),
        }
    }
    if verdicts.len() < o.methods_required {
        return Outcome::CannotVerify(format!(
            "only {} coverage algorithm(s) applicable (n = {}, k = {}); --methods-required {}",
            verdicts.len(),
            n,
            c.len(),
            o.methods_required
        ));
    }
    let e0 = verdicts[0].1.exact;
    if verdicts.iter().any(|(_, v)| v.exact != e0) {
        let s: Vec<String> = verdicts.iter().map(|(nm, v)| format!("{}={}", nm, v.exact)).collect();
        return Outcome::Internal(format!("coverage algorithms disagree: {}", s.join(" ")));
    }
    if !e0 {
        // Report the reasons of the first algorithm (array if it ran), plus the crt ones.
        for (nm, v) in &verdicts {
            for r in &v.reasons {
                reasons.push(format!("[{}] {}", nm, r));
            }
            if *nm == "array" {
                break;
            }
        }
    }

    if !reasons.is_empty() {
        return Outcome::Reject(reasons);
    }
    let minm = c.iter().map(|x| x.1).min().unwrap();
    let maxm = c.iter().map(|x| x.1).max().unwrap();
    let minh = *hits.iter().min().unwrap();
    let methods: Vec<&str> = verdicts.iter().map(|(nm, _)| *nm).collect();
    let fam = match (cert.family, pred) {
        (_, Some(p)) => format!("{}(checked)", p.name()),
        (Some(f), None) => format!("{}(unchecked)", f.name()),
        (None, None) => "-".into(),
    };
    Outcome::Accept(format!(
        "n={} k={} family={} moduli=[{}..{}] min_hits_seen={} non_normalized={} methods={}",
        n,
        c.len(),
        fam,
        minm,
        maxm,
        minh,
        non_norm,
        methods.join("+")
    ))
}

// ------------------------------------------------------------------------------------------
// CLI
// ------------------------------------------------------------------------------------------

const USAGE: &str = "usage: p05_verify_rs [options] FILE... ('-' = stdin)
  --min-modulus M        every modulus must be >= M (default 2; M >= 1)
  --min-hits H           every class must hit [1,n] at least H times (default 2; H >= 1)
  --family-check         enforce the predicate of the file's \"family\" field (field required)
                         P: every m >= 3; N3: 3 does not divide m; M3: 3 divides m
  --expect-family F      enforce family F's predicate; a family field, if present, must equal F
  --expect-n N           json n must equal N
  --path-check           json n must equal NNNN of a file named nNNNN.json; json family must equal
                         the parent directory name when that is P, N3 or M3
  --require-normalized   reject residues outside 1 <= a <= m (default: any integer a is allowed)
  --jsonl                each non-blank line of each input is one certificate
  --literal-max N        run the literal O(n k) check when n <= N (default 5000)
  --literal-budget B     ... and n*k <= B (default 50000000)
  --array-max N          run the byte-array check when n <= N (default 400000000)
  --pairwise-max K       run the CRT pairwise check when k <= K (default 20000)
  --methods-required R   CANNOT_VERIFY unless >= R coverage algorithms ran (default 1)
  --quiet                print only non-ACCEPT lines and the summary
exit: 0 all ACCEPT, 1 some REJECT, 2 some MALFORMED/CANNOT_VERIFY or usage error, 3 INTERNAL_ERROR";

fn usage_exit(msg: &str) -> ! {
    eprintln!("error: {}\n{}", msg, USAGE);
    process::exit(2);
}

fn parse_num_arg(args: &[String], i: usize, name: &str) -> i128 {
    match args.get(i) {
        None => usage_exit(&format!("{} needs a value", name)),
        Some(s) => match s.parse::<i128>() {
            Ok(v) => v,
            Err(_) => usage_exit(&format!("{} needs an integer, got {:?}", name, s)),
        },
    }
}

/// (expected n, expected family) derived from a path like .../M3/n0109.json
fn path_expectations(path: &str) -> Result<(Option<i64>, Option<Family>), String> {
    let p = std::path::Path::new(path);
    let base = p.file_name().and_then(|s| s.to_str()).unwrap_or("");
    let digits = base
        .strip_prefix('n')
        .and_then(|s| s.strip_suffix(".json"))
        .filter(|s| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit()));
    let pn = match digits {
        None => return Err(format!("--path-check: file name {:?} is not of the form nNNNN.json", base)),
        Some(d) => match d.parse::<i64>() {
            Ok(v) => Some(v),
            Err(_) => return Err(format!("--path-check: file name number {:?} out of range", d)),
        },
    };
    let pf = p
        .parent()
        .and_then(|d| d.file_name())
        .and_then(|s| s.to_str())
        .and_then(Family::parse);
    Ok((pn, pf))
}

#[derive(Default)]
struct Tally {
    total: u64,
    accept: u64,
    reject: u64,
    malformed: u64,
    cannot: u64,
    internal: u64,
}

fn handle_one(label: &str, bytes: &[u8], o: &Opts, pexp: (Option<i64>, Option<Family>), t: &mut Tally, out: &mut impl Write) {
    t.total += 1;
    let sha = sha256_hex(bytes);
    let line = match parse_json(bytes).and_then(|v| cert_from_json(&v)) {
        Err(e) => {
            t.malformed += 1;
            format!("MALFORMED {} {} sha256={}", label, e, sha)
        }
        Ok(cert) => match verify(&cert, o, pexp.0, pexp.1) {
            Outcome::Accept(s) => {
                t.accept += 1;
                if o.quiet {
                    return;
                }
                format!("ACCEPT {} {} sha256={}", label, s, sha)
            }
            Outcome::Reject(rs) => {
                t.reject += 1;
                format!("REJECT {} n={} k={} :: {} sha256={}", label, cert.n, cert.classes.len(), rs.join(" | "), sha)
            }
            Outcome::CannotVerify(s) => {
                t.cannot += 1;
                format!("CANNOT_VERIFY {} {} sha256={}", label, s, sha)
            }
            Outcome::Internal(s) => {
                t.internal += 1;
                format!("INTERNAL_ERROR {} {} sha256={}", label, s, sha)
            }
        },
    };
    let _ = writeln!(out, "{}", line);
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut o = Opts::default();
    let mut files: Vec<String> = Vec::new();
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        match a {
            "-h" | "--help" => {
                println!("{}", USAGE);
                return;
            }
            "--min-modulus" => {
                i += 1;
                let v = parse_num_arg(&args, i, a);
                if !(1..=LIM).contains(&v) {
                    usage_exit("--min-modulus must be in [1, 2^62]");
                }
                o.min_modulus = v as i64;
            }
            "--min-hits" => {
                i += 1;
                let v = parse_num_arg(&args, i, a);
                if !(1..=LIM).contains(&v) {
                    usage_exit("--min-hits must be in [1, 2^62]");
                }
                o.min_hits = v as i64;
            }
            "--expect-n" => {
                i += 1;
                let v = parse_num_arg(&args, i, a);
                if !(1..=LIM).contains(&v) {
                    usage_exit("--expect-n must be in [1, 2^62]");
                }
                o.expect_n = Some(v as i64);
            }
            "--literal-max" => {
                i += 1;
                o.literal_max = parse_num_arg(&args, i, a).clamp(0, LIM) as i64;
            }
            "--literal-budget" => {
                i += 1;
                o.literal_budget = parse_num_arg(&args, i, a).max(0);
            }
            "--array-max" => {
                i += 1;
                o.array_max = parse_num_arg(&args, i, a).clamp(0, 4_000_000_000) as i64;
            }
            "--pairwise-max" => {
                i += 1;
                o.pairwise_max = parse_num_arg(&args, i, a).clamp(0, 10_000_000) as usize;
            }
            "--methods-required" => {
                i += 1;
                o.methods_required = parse_num_arg(&args, i, a).clamp(1, 3) as usize;
            }
            "--expect-family" => {
                i += 1;
                match args.get(i).and_then(|s| Family::parse(s)) {
                    Some(f) => o.expect_family = Some(f),
                    None => usage_exit("--expect-family needs P, N3 or M3"),
                }
            }
            "--family-check" => o.family_check = true,
            "--path-check" => o.path_check = true,
            "--require-normalized" => o.require_normalized = true,
            "--jsonl" => o.jsonl = true,
            "--quiet" => o.quiet = true,
            _ if a.starts_with("--") => usage_exit(&format!("unknown option {}", a)),
            _ => files.push(a.to_string()),
        }
        i += 1;
    }
    if files.is_empty() {
        usage_exit("no input files");
    }
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut t = Tally::default();
    for f in &files {
        let data = if f == "-" {
            let mut v = Vec::new();
            io::stdin().read_to_end(&mut v).map(|_| v)
        } else {
            fs::read(f)
        };
        let data = match data {
            Ok(d) => d,
            Err(e) => {
                t.total += 1;
                t.malformed += 1;
                let _ = writeln!(out, "MALFORMED {} cannot read file: {}", f, e);
                continue;
            }
        };
        let pexp = if o.path_check && !o.jsonl {
            match path_expectations(f) {
                Ok(p) => p,
                Err(e) => {
                    t.total += 1;
                    t.malformed += 1;
                    let _ = writeln!(out, "MALFORMED {} {}", f, e);
                    continue;
                }
            }
        } else {
            (None, None)
        };
        if o.jsonl {
            for (ln, raw) in data.split(|&b| b == b'\n').enumerate() {
                let raw = raw.strip_suffix(b"\r").unwrap_or(raw);
                if raw.iter().all(|b| matches!(b, b' ' | b'\t')) {
                    continue;
                }
                handle_one(&format!("{}:{}", f, ln + 1), raw, &o, (None, None), &mut t, &mut out);
            }
        } else {
            handle_one(f, &data, &o, pexp, &mut t, &mut out);
        }
    }
    let _ = writeln!(
        out,
        "SUMMARY certificates={} accept={} reject={} malformed={} cannot_verify={} internal_error={} \
         min_modulus={} min_hits={} family_check={} expect_family={} path_check={} require_normalized={} verifier=p05_verify_rs",
        t.total,
        t.accept,
        t.reject,
        t.malformed,
        t.cannot,
        t.internal,
        o.min_modulus,
        o.min_hits,
        o.family_check,
        o.expect_family.map_or("-", |f| f.name()),
        o.path_check,
        o.require_normalized
    );
    let _ = out.flush();
    drop(out);
    let code = if t.internal > 0 {
        3
    } else if t.malformed > 0 || t.cannot > 0 {
        2
    } else if t.reject > 0 {
        1
    } else {
        0
    };
    process::exit(code);
}

// ------------------------------------------------------------------------------------------
// Tests: `cargo test --release`
// ------------------------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    struct Rng(u64);
    impl Rng {
        fn next(&mut self) -> u64 {
            // splitmix64
            self.0 = self.0.wrapping_add(0x9E3779B97F4A7C15);
            let mut z = self.0;
            z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
            z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB);
            z ^ (z >> 31)
        }
        fn below(&mut self, k: u64) -> u64 {
            self.next() % k
        }
    }

    fn check(json: &str, o: &Opts) -> Result<Outcome, String> {
        let v = parse_json(json.as_bytes())?;
        let c = cert_from_json(&v)?;
        Ok(verify(&c, o, None, None))
    }
    fn is_accept(r: &Result<Outcome, String>) -> bool {
        matches!(r, Ok(Outcome::Accept(_)))
    }
    fn is_reject(r: &Result<Outcome, String>) -> bool {
        matches!(r, Ok(Outcome::Reject(_)))
    }
    fn all_methods() -> Opts {
        Opts { literal_max: 1 << 40, literal_budget: 1 << 60, ..Opts::default() }
    }

    /// Hand-verified cover of [1,17] with moduli 4,5,7,8,9,10,12 (worked out by hand below).
    /// x:  1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17
    /// 3 mod 4 : 3 7 11 15 ; 4 mod 5 : 4 9 14 ; 6 mod 7 : 6 13 ; 8 mod 8 : 8 16 ;
    /// 1 mod 9 : 1 10 ; 2 mod 10 : 2 12 ; 5 mod 12 : 5 17.
    const N17: &str = r#"{"n": 17, "classes": [[3,4],[4,5],[6,7],[8,8],[1,9],[2,10],[5,12]]}"#;

    #[test]
    fn sha256_vectors() {
        assert_eq!(sha256_hex(b""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
        assert_eq!(sha256_hex(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
        assert_eq!(
            sha256_hex(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
            "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
        );
        let m = vec![b'a'; 1_000_000];
        assert_eq!(sha256_hex(&m), "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0");
    }

    #[test]
    fn json_strictness() {
        for bad in [
            "", "{", "{\"n\":1,}", "[1,]", "{\"n\":01}", "{\"n\":-}", "{\"n\":1.}", "{\"n\":.5}",
            "{\"n\":1e}", "{\"a\":\"\\x\"}", "{\"a\":\"\x01\"}", "{\"a\":1} x", "{\"a\":1,\"a\":2}",
            "{'a':1}", "{\"a\":tru}", "{\"a\":\"\\ud800\"}", "{\"a\":\"\\udc00\"}", "NaN", "{\"a\":Infinity}",
            "// c\n{}",
        ] {
            assert!(parse_json(bad.as_bytes()).is_err(), "should fail: {:?}", bad);
        }
        let deep = "[".repeat(100) + &"]".repeat(100);
        assert!(parse_json(deep.as_bytes()).is_err());
        for good in ["{}", "[]", " {\"a\" : [1, -0, 2.5e-3, true, null, \"\\u00e9\\ud83d\\ude00\"]} \n", "0"] {
            assert!(parse_json(good.as_bytes()).is_ok(), "should parse: {:?}", good);
        }
        assert!(parse_json(&[b'"', 0xff, b'"']).is_err());
    }

    #[test]
    fn cert_shape() {
        let o = Opts::default();
        for bad in [
            r#"[]"#,
            r#"{"classes": [[1,2]]}"#,
            r#"{"n": 17}"#,
            r#"{"n": 17.0, "classes": [[1,2]]}"#,
            r#"{"n": 1.7e1, "classes": [[1,2]]}"#,
            r#"{"n": "17", "classes": [[1,2]]}"#,
            r#"{"n": true, "classes": [[1,2]]}"#,
            r#"{"n": 0, "classes": []}"#,
            r#"{"n": -3, "classes": []}"#,
            r#"{"n": 4, "classes": [[1,2,3]]}"#,
            r#"{"n": 4, "classes": [[1]]}"#,
            r#"{"n": 4, "classes": [[1,2.0],[2,2]]}"#,
            r#"{"n": 4, "classes": [[1,true]]}"#,
            r#"{"n": 4, "classes": {"0":[1,2]}}"#,
            r#"{"n": 4, "classes": [[1,2],[2,4]], "family": "X"}"#,
            r#"{"n": 4, "classes": [[1,2],[2,4]], "family": 3}"#,
            r#"{"n": 4611686018427387905, "classes": [[1,2]]}"#,
            r#"{"n": 4, "classes": [[1,99999999999999999999999999999999999999999999]]}"#,
        ] {
            assert!(check(bad, &o).is_err(), "should be malformed: {}", bad);
        }
    }

    #[test]
    fn known_positive_and_mutants() {
        let o = all_methods();
        assert!(is_accept(&check(N17, &o)));
        let o3 = Opts { min_modulus: 3, family_check: false, ..all_methods() };
        assert!(is_accept(&check(N17, &o3)));
        // min-modulus 5 rejects (modulus 4 present)
        assert!(is_reject(&check(N17, &Opts { min_modulus: 5, ..all_methods() })));
        // family predicates: the cover has 9 and 12 (div by 3) and 4 (not) -> neither N3 nor M3
        let with = |f: &str| N17.replace("{\"n\": 17,", &format!("{{\"n\": 17, \"family\": \"{}\",", f));
        let fc = Opts { family_check: true, ..all_methods() };
        assert!(is_accept(&check(&with("P"), &fc)));
        assert!(is_reject(&check(&with("N3"), &fc)));
        assert!(is_reject(&check(&with("M3"), &fc)));
        assert!(is_reject(&check(N17, &fc))); // family field missing
        // equivalent residues outside [1,m] are accepted unless --require-normalized
        let shifted = N17.replace("[8,8]", "[0,8]").replace("[1,9]", "[-8,9]").replace("[5,12]", "[29,12]");
        assert!(is_accept(&check(&shifted, &o)));
        assert!(is_reject(&check(&shifted, &Opts { require_normalized: true, ..all_methods() })));
        // min-hits 3 rejects (e.g. 6 mod 7 has 2 hits)
        assert!(is_reject(&check(N17, &Opts { min_hits: 3, ..all_methods() })));
        // n = 16 / 18 with the same classes: 18 uncovered; 16 leaves 5 mod 12 with 1 hit
        assert!(is_reject(&check(&N17.replace("17", "18"), &o)));
        assert!(is_reject(&check(&N17.replace("17", "16"), &o)));
        // every single-entry mutation of the cover (residue +-1, modulus +-1, drop, duplicate) rejects
        let base: Vec<(i64, i64)> = vec![(3, 4), (4, 5), (6, 7), (8, 8), (1, 9), (2, 10), (5, 12)];
        let run = |cl: Vec<(i64, i64)>| verify(&Cert { n: 17, classes: cl, family: None }, &o, None, None);
        assert!(matches!(run(base.clone()), Outcome::Accept(_)));
        let mut count = 0;
        for i in 0..base.len() {
            for (da, dm) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
                let mut cl = base.clone();
                cl[i] = (cl[i].0 + da, cl[i].1 + dm);
                // (a, m) -> (a, m-1) etc. may accidentally stay a cover; verify it by brute force
                let r = run(cl.clone());
                let brute = brute_ok(&cl, 17, 2, 2);
                assert_eq!(matches!(r, Outcome::Accept(_)), brute, "mutant {:?}", cl);
                count += 1;
            }
            let mut cl = base.clone();
            cl.remove(i);
            assert!(matches!(run(cl), Outcome::Reject(_)));
            let mut cl = base.clone();
            cl.push(base[i]);
            assert!(matches!(run(cl), Outcome::Reject(_)));
        }
        assert_eq!(count, 28);
    }

    /// Straight-from-the-definition oracle used only in tests.
    fn brute_ok(cl: &[(i64, i64)], n: i64, min_mod: i64, min_hits: i64) -> bool {
        if cl.is_empty() {
            return false;
        }
        for i in 0..cl.len() {
            if cl[i].1 < min_mod {
                return false;
            }
            for j in 0..i {
                if cl[i].1 == cl[j].1 {
                    return false;
                }
            }
        }
        let mut hits = vec![0i64; cl.len()];
        for x in 1..=n {
            let mut k = 0;
            for (i, &(a, m)) in cl.iter().enumerate() {
                if (x - a) % m == 0 {
                    k += 1;
                    hits[i] += 1;
                }
            }
            if k != 1 {
                return false;
            }
        }
        hits.iter().all(|&h| h >= min_hits)
    }

    #[test]
    fn crt_vs_brute() {
        let mut r = Rng(12345);
        for _ in 0..200_000 {
            let m1 = 1 + r.below(60) as i64;
            let m2 = 1 + r.below(60) as i64;
            let a1 = r.below(200) as i64 - 100;
            let a2 = r.below(200) as i64 - 100;
            let brute = (1..=4000i64).find(|&x| (x - a1).rem_euclid(m1) == 0 && (x - a2).rem_euclid(m2) == 0);
            assert_eq!(crt_least_pos(a1, m1, a2, m2), brute.map(|x| x as i128), "{} {} {} {}", a1, m1, a2, m2);
        }
        // large moduli: lcm near 2^124 must not overflow
        let big = (1i64 << 62) - 57; // odd
        let big2 = (1i64 << 62) - 1;
        let x = crt_least_pos(5, big, 7, big2).expect("coprime moduli always solvable");
        assert!(x >= 1 && x <= (big as i128) * (big2 as i128));
        assert_eq!((x - 5).rem_euclid(big as i128), 0);
        assert_eq!((x - 7).rem_euclid(big2 as i128), 0);
        assert_eq!(crt_least_pos(1, 1i64 << 62, 1 + (1i64 << 61), 1i64 << 61), Some(1));
        assert_eq!(crt_least_pos(0, 1i64 << 62, 1, 1i64 << 61), None);
        assert_eq!(crt_least_pos(0, 1i64 << 62, 0, 3), Some(3 * (1i128 << 62)));
        assert_eq!(hits_arith(1, 1i64 << 62, 1i64 << 62), 1);
        assert_eq!(hits_arith(0, 1i64 << 62, 1i64 << 62), 1);
        assert_eq!(hits_arith(0, 1i64 << 62, (1i64 << 62) - 1), 0);
    }

    /// Random class lists (many of them exact covers built by residue splitting, many not):
    /// all three coverage algorithms and the brute-force oracle must agree.
    #[test]
    fn random_agreement() {
        let mut r = Rng(20260924);
        let o = Opts { min_modulus: 1, min_hits: 1, ..all_methods() };
        let mut exact = 0;
        let mut accepted = 0;
        for trial in 0..20_000 {
            let n = 1 + r.below(120) as i64;
            let mut cl: Vec<(i64, i64)> = Vec::new();
            if trial % 2 == 0 {
                // residue splitting from (0 mod 1): a partition of Z, possibly with repeated moduli
                let mut parts: Vec<(i64, i64)> = vec![(0, 1)];
                let steps = r.below(8);
                for _ in 0..steps {
                    let i = r.below(parts.len() as u64) as usize;
                    let (a, m) = parts.swap_remove(i);
                    let s = 2 + r.below(3) as i64;
                    if m * s > 200 {
                        parts.push((a, m));
                        continue;
                    }
                    for j in 0..s {
                        parts.push((a + j * m, m * s));
                    }
                }
                cl = parts.into_iter().map(|(a, m)| (a + m * (r.below(3) as i64 - 1), m)).collect();
                if r.below(4) == 0 && !cl.is_empty() {
                    let i = r.below(cl.len() as u64) as usize;
                    cl[i].0 += 1;
                }
            } else {
                let k = 1 + r.below(8);
                for _ in 0..k {
                    let m = 1 + r.below(30) as i64;
                    cl.push((r.below(40) as i64 - 5, m));
                }
            }
            let brute = brute_ok(&cl, n, 1, 1);
            let hits: Vec<i64> = cl.iter().map(|&(a, m)| hits_arith(a, m, n)).collect();
            // brute hits
            for (i, &(a, m)) in cl.iter().enumerate() {
                let h = (1..=n).filter(|&x| (x - a).rem_euclid(m) == 0).count() as i64;
                assert_eq!(h, hits[i]);
            }
            let va = coverage_array(&cl, n, &hits).unwrap().exact;
            let vb = coverage_crt(&cl, n, &hits).exact;
            let vc = coverage_literal(&cl, n, &hits).unwrap().exact;
            let exact_brute = (1..=n).all(|x| cl.iter().filter(|&&(a, m)| (x - a).rem_euclid(m) == 0).count() == 1);
            assert_eq!(va, exact_brute);
            assert_eq!(vb, exact_brute);
            assert_eq!(vc, exact_brute);
            if exact_brute {
                exact += 1;
            }
            let res = verify(&Cert { n, classes: cl.clone(), family: None }, &o, None, None);
            assert_eq!(matches!(res, Outcome::Accept(_)), brute, "{:?} n={}", cl, n);
            if brute {
                accepted += 1;
            }
        }
        assert!(exact > 1000, "too few exact covers generated: {}", exact);
        assert!(accepted > 300, "too few accepted: {}", accepted);
    }

    #[test]
    fn modulus_one_and_nonpositive() {
        let o1 = Opts { min_modulus: 1, min_hits: 1, ..all_methods() };
        assert!(is_accept(&check(r#"{"n": 5, "classes": [[7,1]]}"#, &o1)));
        assert!(is_reject(&check(r#"{"n": 5, "classes": [[7,1]]}"#, &Opts::default())));
        assert!(is_reject(&check(r#"{"n": 5, "classes": [[1,0]]}"#, &o1)));
        assert!(is_reject(&check(r#"{"n": 5, "classes": [[1,-2],[2,2]]}"#, &o1)));
        assert!(is_reject(&check(r#"{"n": 5, "classes": []}"#, &o1)));
    }

    #[test]
    fn path_expectations_parse() {
        assert_eq!(path_expectations("results/P05/base/M3/n0109.json").unwrap(), (Some(109), Some(Family::M3)));
        assert_eq!(path_expectations("x/n17.json").unwrap(), (Some(17), None));
        assert!(path_expectations("x/foo.json").is_err());
        assert!(path_expectations("x/n.json").is_err());
        assert!(path_expectations("x/n12a.json").is_err());
    }
}
