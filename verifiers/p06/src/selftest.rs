//! Self-tests: hand counts, primary-source examples, cross-algorithm counts, validator
//! equivalence between conventions, Bettinelli's bijection, and certificate mutation tests.

use crate::bettinelli;
use crate::cert::{self, Opts, Verdict};
use crate::count;
use crate::defs::{cert_line, convert, encode, fmt_arr, validate, Arr, Conv, Side};
use crate::enumerate;
use crate::gen;
use crate::json::{self, Json};
use crate::sha256;
use std::collections::HashSet;

struct T {
    pass: usize,
    fail: usize,
    failed_names: Vec<String>,
}

impl T {
    fn check(&mut self, name: &str, ok: bool, detail: &str) {
        if ok {
            self.pass += 1;
            println!("PASS  {}", name);
        } else {
            self.fail += 1;
            self.failed_names.push(name.to_string());
            println!("FAIL  {}  -- {}", name, detail);
        }
    }
}

struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        // xorshift64*
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545F4914F6CDD1D)
    }
    fn below(&mut self, m: usize) -> usize {
        (self.next() % (m as u64)) as usize
    }
}

fn run(lines: &[String], opts: &Opts) -> cert::Report {
    let text = lines.join("\n") + "\n";
    cert::check_bytes(text.as_bytes(), opts)
}

fn opts(conv: Conv) -> Opts {
    Opts { conv, ..Opts::default() }
}

/// Certificate lines (as structured pairs, in convention `conv`).
#[derive(Clone)]
struct Cert {
    conv: Conv,
    pairs: Vec<(usize, usize, Arr, Arr)>, // (n, k, gog, magog)
}

impl Cert {
    fn lines(&self) -> Vec<String> {
        self.pairs.iter().map(|(n, k, g, m)| cert_line(self.conv, *n, *k, g, m)).collect()
    }
    fn from_canonical(conv: Conv, n: usize, k: usize, pairs: Vec<(Arr, Arr)>) -> Cert {
        Cert {
            conv,
            pairs: pairs
                .into_iter()
                .map(|(gz, mz)| {
                    (
                        n,
                        k,
                        convert(Conv::Zeilberger, conv, Side::Gog, n, k, &gz),
                        convert(Conv::Zeilberger, conv, Side::Magog, n, k, &mz),
                    )
                })
                .collect(),
        }
    }
}

fn bettinelli_cert(conv: Conv, n: usize) -> Cert {
    Cert {
        conv,
        pairs: gen::bettinelli_pairs(n)
            .into_iter()
            .map(|(gb, mb, _)| {
                (
                    n,
                    2,
                    convert(Conv::Bettinelli, conv, Side::Gog, n, 2, &gb),
                    convert(Conv::Bettinelli, conv, Side::Magog, n, 2, &mb),
                )
            })
            .collect(),
    }
}

pub fn cli(args: &[String]) -> i32 {
    let full = args.iter().any(|a| a == "--full");
    let t0 = std::time::Instant::now();
    let mut t = T { pass: 0, fail: 0, failed_names: vec![] };
    let enum_nmax = if full { 8 } else { 7 };
    let bet_nmax = if full { 10 } else { 9 };

    // ---------------------------------------------------------------- SHA-256
    t.check(
        "sha256 empty",
        sha256::hex(b"") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "",
    );
    t.check(
        "sha256 abc",
        sha256::hex(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        "",
    );
    t.check(
        "sha256 448-bit",
        sha256::hex(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq")
            == "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1",
        "",
    );
    {
        let mut h = sha256::Sha256::new();
        let chunk = vec![b'a'; 997];
        let mut left = 1_000_000usize;
        while left > 0 {
            let take = left.min(997);
            h.update(&chunk[..take]);
            left -= take;
        }
        t.check(
            "sha256 million a (streamed)",
            h.hex() == "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0",
            "",
        );
    }

    // ---------------------------------------------------------------- JSON parser
    {
        let good: &[&str] = &[
            r#"{"a":1}"#,
            r#" { "a" : [ 1 , -2 , [ 3 ] ] , "b" : "xé😀\n" , "c" : null , "d" : true } "#,
            r#"{"a":-9223372036854775808,"b":9223372036854775807,"c":-0}"#,
            r#"[]"#,
        ];
        for s in good {
            t.check(&format!("json accepts {}", s), json::parse(s.as_bytes()).is_ok(), &format!("{:?}", json::parse(s.as_bytes())));
        }
        let v = json::parse(r#"{"b":"xé😀"}"#.as_bytes()).unwrap();
        t.check("json decodes escapes", v.get("b") == Some(&Json::Str("x\u{e9}\u{1F600}".into())), "");
        let bad: &[&str] = &[
            r#"{"a":1,}"#,
            r#"{"a":1.0}"#,
            r#"{"a":1e2}"#,
            r#"{"a":01}"#,
            r#"{"a":1}{"#,
            r#"{"a":1,"a":2}"#,
            r#"{"a":9223372036854775808}"#,
            r#"{"a":-9223372036854775809}"#,
            r#"{"a":NaN}"#,
            r#"{"a":Infinity}"#,
            r#"[1,2"#,
            r#""\ud800""#,
            r#"{'a':1}"#,
            "{\"a\":\"x\ty\"}",
            r#"{"a":+1}"#,
            r#"{"a":.5}"#,
            r#"{"a":tru}"#,
            "",
        ];
        for s in bad {
            t.check(&format!("json rejects {:?}", s), json::parse(s.as_bytes()).is_err(), "");
        }
        let deep = "[".repeat(100) + &"]".repeat(100);
        t.check("json rejects nesting depth 100", json::parse(deep.as_bytes()).is_err(), "");
        t.check("json rejects invalid UTF-8", json::parse(&[b'"', 0xff, b'"']).is_err(), "");
    }

    // ---------------------------------------------------------------- hand counts, n <= 4
    // (n,1): Catalan 1,2,5,14; (n,n) and (n,n-1): 1,2,7,42; (4,2) = 35 computed by hand
    // (Magog: sum over rows (1,a,b,c) of #{(1,x,y)} = 16 + 19; Gog: 14 + 14 + 7 over row 2).
    let hand: &[(usize, usize, u128)] = &[
        (1, 1, 1),
        (2, 1, 2),
        (2, 2, 2),
        (3, 1, 5),
        (3, 2, 7),
        (3, 3, 7),
        (4, 1, 14),
        (4, 2, 35),
        (4, 3, 42),
        (4, 4, 42),
    ];
    for &(n, k, want) in hand {
        let g = count::count_gog_dp(n, k).unwrap();
        let m = count::count_magog_dp(n, k).unwrap();
        let eg = enumerate::count(Side::Gog, n, k) as u128;
        let em = enumerate::count(Side::Magog, n, k) as u128;
        let ct = count::count_magog_ct(n, k).unwrap().to_u128().unwrap();
        t.check(
            &format!("hand count ({},{}) = {}", n, k, want),
            g == want && m == want && eg == want && em == want && ct == want,
            &format!("dpG={} dpM={} enG={} enM={} ct={}", g, m, eg, em, ct),
        );
    }

    // ---------------------------------------------------------------- Z96 worked examples
    {
        let z = Conv::Zeilberger;
        let gtri: Arr = vec![vec![1, 2, 3, 4, 5], vec![1, 3, 4, 5], vec![2, 4, 5], vec![3, 5], vec![4]];
        let gtrap: Arr = vec![vec![1, 2, 3], vec![1, 3, 4], vec![2, 4, 5], vec![3, 5], vec![4]];
        let mtri: Arr = vec![vec![1, 2, 3, 3, 5], vec![1, 2, 2, 3], vec![1, 2, 2], vec![1, 2], vec![1]];
        let mtrap: Arr = mtri[..3].to_vec();
        t.check("Z96 5-Gog triangle example is valid", validate(z, Side::Gog, 5, 5, &gtri).is_ok(), "");
        t.check("Z96 5x3 Gog trapezoid example is valid", validate(z, Side::Gog, 5, 3, &gtrap).is_ok(), "");
        t.check("Z96 5-Magog triangle example is valid", validate(z, Side::Magog, 5, 5, &mtri).is_ok(), "");
        t.check("Z96 5x3 Magog trapezoid example is valid", validate(z, Side::Magog, 5, 3, &mtrap).is_ok(), "");
        for (side, k, a) in [(Side::Gog, 5, &gtri), (Side::Gog, 3, &gtrap), (Side::Magog, 5, &mtri), (Side::Magog, 3, &mtrap)] {
            let b = convert(z, Conv::Bettinelli, side, 5, k, a);
            t.check(
                &format!("Z96 example ({} k={}) valid after conversion to Bettinelli coords", side.name(), k),
                validate(Conv::Bettinelli, side, 5, k, &b).is_ok() && convert(Conv::Bettinelli, z, side, 5, k, &b) == *a,
                "",
            );
        }
        t.check(
            "Z96: #(5,3) = 387 on both sides",
            count::count_gog_dp(5, 3) == Ok(387) && count::count_magog_dp(5, 3) == Ok(387),
            "",
        );
        t.check(
            "Z96: #(5,5) = 429 on both sides",
            count::count_gog_dp(5, 5) == Ok(429) && count::count_magog_dp(5, 5) == Ok(429),
            "",
        );
        // each defining condition is detected
        let neg: Vec<(&str, Side, usize, Arr, &str)> = vec![
            ("Gog (iv)", Side::Gog, 3, vec![vec![1, 3, 4], vec![1, 3, 4], vec![2, 4, 5], vec![3, 5], vec![4]], "(iv)"),
            ("Gog (i)", Side::Gog, 3, vec![vec![1, 2, 3], vec![2, 2, 4], vec![2, 4, 5], vec![3, 5], vec![4]], "(i)"),
            ("Gog (ii)", Side::Gog, 3, vec![vec![1, 2, 3], vec![1, 3, 4], vec![2, 4, 5], vec![3, 5], vec![2]], "(ii)"),
            ("Gog (iii)", Side::Gog, 3, vec![vec![1, 2, 3], vec![1, 3, 4], vec![2, 4, 5], vec![5, 5], vec![5]], "(iii)"),
            ("Gog (v)", Side::Gog, 3, vec![vec![1, 2, 3], vec![1, 3, 5], vec![2, 4, 5], vec![3, 5], vec![4]], "(v)"),
            ("Magog (i) upper", Side::Magog, 3, vec![vec![1, 3, 3, 3, 5], vec![1, 2, 2, 3], vec![1, 2, 2]], "(i)"),
            ("Magog (i) lower", Side::Magog, 3, vec![vec![1, 2, 3, 3, 5], vec![1, 2, 2, 3], vec![0, 2, 2]], "(i)"),
            ("Magog (ii)", Side::Magog, 3, vec![vec![1, 2, 3, 3, 5], vec![1, 2, 2, 3], vec![1, 2, 3]], "(ii)"),
            ("Magog (iii)", Side::Magog, 3, vec![vec![1, 2, 3, 3, 5], vec![1, 2, 2, 1], vec![1, 1, 1]], "(iii)"),
        ];
        for (name, side, k, a, tag) in neg {
            let r = validate(z, side, 5, k, &a);
            t.check(
                &format!("Z96 validator flags {}", name),
                matches!(&r, Err(e) if e.contains(tag)),
                &format!("{:?}", r),
            );
        }
        // wrong shapes
        t.check("shape: short row rejected", validate(z, Side::Gog, 5, 3, &gtrap[..4].to_vec()).is_err(), "");
        let mut long = gtrap.clone();
        long[4].push(5);
        t.check("shape: long row rejected", validate(z, Side::Gog, 5, 3, &long).is_err(), "");
    }

    // ---------------------------------------------------------------- Bettinelli paper examples
    {
        let b = Conv::Bettinelli;
        // Figure 1: an (8,2) Gog and an (8,2) Magog trapezoid (3 is the only bug of the Magog).
        let g_fig1: Arr = vec![vec![1, 1, 2, 4, 4, 5, 7, 7], vec![2, 2, 4, 5, 6, 7, 8]];
        let m_fig1: Arr = vec![vec![1, 1, 2, 4, 4, 5, 7], vec![1, 2, 2, 4, 4, 6, 7, 7]];
        t.check("Bet16 Fig.1 Gog is valid", validate(b, Side::Gog, 8, 2, &g_fig1).is_ok(), "");
        t.check("Bet16 Fig.1 Magog is valid", validate(b, Side::Magog, 8, 2, &m_fig1).is_ok(), "");
        let bugs: Vec<usize> = (1..=6).filter(|&j| m_fig1[0][j] > m_fig1[1][j - 1] + 1).collect();
        t.check("Bet16 Fig.1 Magog has exactly the bug 3", bugs == vec![3], &format!("{:?}", bugs));
        // Figure 2: the three cases of Phi_8.
        let vecs: Vec<(Arr, Arr, u8)> = vec![
            (
                vec![vec![1, 1, 2, 4, 4, 6, 7], vec![1, 2, 2, 4, 4, 6, 7, 7]],
                vec![vec![1, 1, 2, 2, 2, 2, 4, 5], vec![2, 3, 4, 4, 6, 7, 7]],
                1,
            ),
            (
                vec![vec![1, 1, 2, 3, 4, 4, 5], vec![1, 2, 2, 4, 4, 6, 6, 8]],
                vec![vec![1, 1, 2, 3, 4, 4, 5, 6], vec![2, 3, 3, 5, 5, 7, 8]],
                2,
            ),
            (
                vec![vec![1, 1, 2, 3, 4, 4, 5], vec![1, 2, 2, 4, 4, 6, 6, 6]],
                vec![vec![1, 1, 2, 3, 4, 4, 5, 7], vec![2, 3, 3, 5, 5, 7, 7]],
                3,
            ),
        ];
        for (m, g, case) in vecs {
            let (img, c) = bettinelli::phi(8, &m);
            let (pre, c2) = bettinelli::psi(8, &g);
            t.check(
                &format!("Bet16 Fig.2 case {}: Phi_8 and Psi_8 reproduce the figure", case),
                img == g && c == case && pre == m && c2 == case
                    && validate(b, Side::Gog, 8, 2, &g).is_ok()
                    && validate(b, Side::Magog, 8, 2, &m).is_ok(),
                &format!("phi={:?} case {} psi={:?} case {}", img, c, pre, c2),
            );
        }
        // Bettinelli-convention validators flag each condition
        let bneg: Vec<(&str, Side, Arr, &str)> = vec![
            ("(G1)", Side::Gog, vec![vec![1, 1, 2, 4, 3, 5, 7, 7], vec![2, 2, 4, 5, 6, 7, 8]], "(G1)"),
            ("(G2)", Side::Gog, vec![vec![1, 1, 2, 4, 4, 5, 7, 7], vec![2, 2, 4, 4, 6, 7, 8]], "(G2)"),
            ("(G3)", Side::Gog, vec![vec![1, 1, 2, 4, 4, 5, 7, 7], vec![2, 2, 4, 5, 6, 7, 9]], "(G3)"),
            ("(G4)", Side::Gog, vec![vec![1, 1, 2, 4, 4, 6, 7, 7], vec![2, 2, 4, 5, 5, 7, 8]], "(G4)"),
            ("positivity gog", Side::Gog, vec![vec![0, 1, 2, 4, 4, 5, 7, 7], vec![2, 2, 4, 5, 6, 7, 8]], "positive"),
            ("(M1)", Side::Magog, vec![vec![1, 1, 2, 4, 3, 5, 7], vec![1, 2, 2, 4, 4, 6, 7, 7]], "(M1)"),
            ("(M2)", Side::Magog, vec![vec![1, 1, 3, 4, 4, 5, 7], vec![1, 2, 2, 4, 4, 6, 7, 7]], "(M2)"),
            ("(M3)", Side::Magog, vec![vec![1, 1, 2, 4, 4, 5, 7], vec![1, 2, 2, 4, 4, 6, 7, 9]], "(M3)"),
            ("positivity magog", Side::Magog, vec![vec![0, 1, 2, 4, 4, 5, 7], vec![1, 2, 2, 4, 4, 6, 7, 7]], "positive"),
        ];
        for (name, side, a, tag) in bneg {
            let r = validate(b, side, 8, 2, &a);
            t.check(&format!("Bet16 validator flags {}", name), matches!(&r, Err(e) if e.contains(tag)), &format!("{:?}", r));
        }
    }

    // ---------------------------------------------------------------- DP vs enumeration vs CT
    {
        let mut bad = vec![];
        for n in 1..=enum_nmax {
            for k in 1..=n {
                let g = count::count_gog_dp(n, k).unwrap();
                let m = count::count_magog_dp(n, k).unwrap();
                let eg = enumerate::count(Side::Gog, n, k) as u128;
                let em = enumerate::count(Side::Magog, n, k) as u128;
                if !(g == eg && m == em && g == m) {
                    bad.push(format!("({},{}): dpG={} enG={} dpM={} enM={}", n, k, g, eg, m, em));
                }
            }
        }
        t.check(&format!("transfer DP = naive enumeration, both sides, all k <= n <= {}", enum_nmax), bad.is_empty(), &bad.join("; "));
        let mut bad = vec![];
        for n in 1..=12 {
            for k in 1..=n.min(3) {
                let m = count::count_magog_dp(n, k).unwrap();
                let ct = count::count_magog_ct(n, k).unwrap();
                if ct.to_u128() != Some(m) {
                    bad.push(format!("({},{}) ct={} dp={}", n, k, ct.to_dec(), m));
                }
            }
        }
        for n in 4..=9 {
            let m = count::count_magog_dp(n, 4).unwrap();
            let ct = count::count_magog_ct(n, 4).unwrap();
            if ct.to_u128() != Some(m) {
                bad.push(format!("({},4) ct={} dp={}", n, ct.to_dec(), m));
            }
        }
        t.check("Z96 (MagogTotal) constant term = Magog DP (k<=3, n<=12; k=4, n<=9)", bad.is_empty(), &bad.join("; "));
        let mut bad = vec![];
        for n in 1..=17 {
            let a = count::asm_formula(n);
            let oeis = count::A005130[n];
            let g = count::count_gog_dp(n, n).ok();
            let m = count::count_magog_dp(n, n).ok();
            let g1 = if n >= 2 { count::count_gog_dp(n, n - 1).ok() } else { g };
            let m1 = if n >= 2 { count::count_magog_dp(n, n - 1).ok() } else { m };
            if !(a == Some(oeis) && g == a && m == a && g1 == a && m1 == a) {
                bad.push(format!("n={}: formula={:?} oeis={} G={:?} M={:?} G(n-1)={:?} M(n-1)={:?}", n, a, oeis, g, m, g1, m1));
            }
        }
        t.check("triangles and (n,n-1): DP = ASM product formula = OEIS A005130, n <= 17", bad.is_empty(), &bad.join("; "));
        let mut bad = vec![];
        for n in 1..=20 {
            let c = count::catalan(n);
            if !(count::count_gog_dp(n, 1).ok() == c && count::count_magog_dp(n, 1).ok() == c) {
                bad.push(format!("n={}", n));
            }
        }
        t.check("(n,1): DP = Catalan, n <= 20", bad.is_empty(), &bad.join("; "));
        let mut bad = vec![];
        for n in 2..=21 {
            let want = count::A006947[n - 2];
            if !(count::count_gog_dp(n, 2) == Ok(want) && count::count_magog_dp(n, 2) == Ok(want)) {
                bad.push(format!("n={}", n));
            }
        }
        t.check("(n,2): DP = OEIS A006947, n <= 21", bad.is_empty(), &bad.join("; "));
    }

    // ---------------------------------------------------------------- validators: conventions agree
    {
        // exhaustive grids: every array of the Bettinelli shape with entries in [lo,hi]
        let mut bad = vec![];
        for n in 1..=4usize {
            for k in 1..=n {
                for side in [Side::Gog, Side::Magog] {
                    let (lo, hi) = if n <= 3 { (0i64, n as i64 + 1) } else { (1i64, n as i64) };
                    let sh = crate::defs::shape(Conv::Bettinelli, side, n, k);
                    let cells: usize = sh.iter().sum();
                    let base = (hi - lo + 1) as u64;
                    let total = base.pow(cells as u32);
                    let mut acc_b = 0u64;
                    let mut disagreements = 0u64;
                    let mut seen: HashSet<Vec<u8>> = HashSet::new();
                    for code in 0..total {
                        let mut c = code;
                        let mut a: Arr = Vec::new();
                        for &len in &sh {
                            let mut row = Vec::with_capacity(len);
                            for _ in 0..len {
                                row.push(lo + (c % base) as i64);
                                c /= base;
                            }
                            a.push(row);
                        }
                        let vb = validate(Conv::Bettinelli, side, n, k, &a).is_ok();
                        let z = convert(Conv::Bettinelli, Conv::Zeilberger, side, n, k, &a);
                        let vz = validate(Conv::Zeilberger, side, n, k, &z).is_ok();
                        if vb != vz {
                            disagreements += 1;
                        }
                        if vb {
                            acc_b += 1;
                            seen.insert(encode(&z));
                        }
                    }
                    let mut en: HashSet<Vec<u8>> = HashSet::new();
                    enumerate::for_each(side, n, k, &mut |a| {
                        en.insert(encode(a));
                    });
                    let dp = match side {
                        Side::Gog => count::count_gog_dp(n, k).unwrap(),
                        Side::Magog => count::count_magog_dp(n, k).unwrap(),
                    };
                    if disagreements > 0 || acc_b as u128 != dp || seen != en {
                        bad.push(format!(
                            "({},{}) {}: disagreements={} accepted={} dp={} enum={}",
                            n,
                            k,
                            side.name(),
                            disagreements,
                            acc_b,
                            dp,
                            en.len()
                        ));
                    }
                }
            }
        }
        t.check(
            "exhaustive grid n<=4: Bettinelli validator == Zeilberger validator; accepted set == enumeration; size == DP",
            bad.is_empty(),
            &bad.join("; "),
        );
        // random perturbations of valid objects, n = 5..7
        let mut rng = Rng(0x9E3779B97F4A7C15);
        let mut dis = 0;
        let mut tried = 0;
        for n in 5..=7usize {
            for k in 1..=n {
                for side in [Side::Gog, Side::Magog] {
                    let objs = enumerate::all(side, n, k);
                    for _ in 0..300 {
                        let z = &objs[rng.below(objs.len())];
                        let mut b = convert(Conv::Zeilberger, Conv::Bettinelli, side, n, k, z);
                        let r = rng.below(b.len());
                        let c = rng.below(b[r].len());
                        let delta = [-2i64, -1, 1, 2][rng.below(4)];
                        b[r][c] += delta;
                        let vb = validate(Conv::Bettinelli, side, n, k, &b).is_ok();
                        let vz = validate(
                            Conv::Zeilberger,
                            side,
                            n,
                            k,
                            &convert(Conv::Bettinelli, Conv::Zeilberger, side, n, k, &b),
                        )
                        .is_ok();
                        tried += 1;
                        if vb != vz {
                            dis += 1;
                        }
                    }
                }
            }
        }
        t.check(&format!("random perturbations n=5..7 ({} arrays): both validators agree", tried), dis == 0, &format!("{} disagreements", dis));
        // every enumerated object passes the full validator, in both conventions
        let mut bad = 0;
        for n in 1..=6usize {
            for k in 1..=n {
                for side in [Side::Gog, Side::Magog] {
                    enumerate::for_each(side, n, k, &mut |a| {
                        if validate(Conv::Zeilberger, side, n, k, a).is_err()
                            || validate(Conv::Bettinelli, side, n, k, &convert(Conv::Zeilberger, Conv::Bettinelli, side, n, k, a)).is_err()
                        {
                            bad += 1;
                        }
                    });
                }
            }
        }
        t.check("every enumerated object (n<=6) passes both validators", bad == 0, &format!("{} failures", bad));
    }

    // ---------------------------------------------------------------- truncation property (Z96 "chopping")
    {
        let mut bad = vec![];
        for n in 1..=6usize {
            let gt = enumerate::all(Side::Gog, n, n);
            let mt = enumerate::all(Side::Magog, n, n);
            for k in 1..=n {
                let tg: HashSet<Vec<u8>> = gt
                    .iter()
                    .map(|a| encode(&a.iter().map(|r| r[..r.len().min(k)].to_vec()).collect::<Arr>()))
                    .collect();
                let tm: HashSet<Vec<u8>> = mt.iter().map(|a| encode(&a[..k].to_vec())).collect();
                let eg: HashSet<Vec<u8>> = enumerate::all(Side::Gog, n, k).iter().map(encode).collect();
                let em: HashSet<Vec<u8>> = enumerate::all(Side::Magog, n, k).iter().map(encode).collect();
                if tg != eg || tm != em {
                    bad.push(format!("({},{})", n, k));
                }
            }
        }
        t.check(
            "Gog(n,k) = first k columns of Gog triangles; Magog(n,k) = first k rows of Magog triangles (n<=6)",
            bad.is_empty(),
            &bad.join(" "),
        );
    }

    // ---------------------------------------------------------------- Bettinelli's bijection
    {
        let mut bad = vec![];
        let mut case_line = String::new();
        for n in 3..=bet_nmax {
            let pairs = gen::bettinelli_pairs(n);
            let mut images: HashSet<Vec<u8>> = HashSet::new();
            let mut cases = [0u64; 4];
            for (gb, mb, case) in &pairs {
                cases[*case as usize] += 1;
                if validate(Conv::Bettinelli, Side::Gog, n, 2, gb).is_err() {
                    bad.push(format!("n={} Phi image invalid: {:?}", n, gb));
                    break;
                }
                let (back, c2) = bettinelli::psi(n, gb);
                if &back != mb || c2 != *case {
                    bad.push(format!("n={} Psi(Phi(m)) != m for m={:?}", n, mb));
                    break;
                }
                images.insert(encode(&convert(Conv::Bettinelli, Conv::Zeilberger, Side::Gog, n, 2, gb)));
            }
            let dp = count::count_gog_dp(n, 2).unwrap();
            if images.len() as u128 != dp || pairs.len() as u128 != dp {
                bad.push(format!("n={}: {} distinct images, {} magogs, #Gog={}", n, images.len(), pairs.len(), dp));
            }
            let mut psi_bad = 0;
            enumerate::for_each(Side::Gog, n, 2, &mut |gz| {
                let gb = convert(Conv::Zeilberger, Conv::Bettinelli, Side::Gog, n, 2, gz);
                let (mb, _) = bettinelli::psi(n, &gb);
                let ok = validate(Conv::Bettinelli, Side::Magog, n, 2, &mb).is_ok() && bettinelli::phi(n, &mb).0 == gb;
                if !ok {
                    psi_bad += 1;
                }
            });
            if psi_bad > 0 {
                bad.push(format!("n={}: Phi(Psi(g)) != g for {} gogs", n, psi_bad));
            }
            case_line = format!("n={}: cases 1/2/3 = {}/{}/{}", n, cases[1], cases[2], cases[3]);
        }
        println!("      Bettinelli {}", case_line);
        t.check(
            &format!("Bettinelli Phi_n/Psi_n are mutually inverse bijections Magog(n,2) <-> Gog(n,2), n = 3..{}", bet_nmax),
            bad.is_empty(),
            &bad.join("; "),
        );
    }

    // ---------------------------------------------------------------- certificate checker: positives
    let accept = |r: &cert::Report| r.verdict == Verdict::Accept;
    {
        for conv in [Conv::Bettinelli, Conv::Zeilberger] {
            for n in 3..=7 {
                let c = bettinelli_cert(conv, n);
                let r = run(&c.lines(), &opts(conv));
                t.check(&format!("cert: Bettinelli ({},2) [{}] accepted", n, conv.name()), accept(&r), &format!("{:?}", r.failures));
                let mut o = opts(conv);
                o.reference_bettinelli = true;
                let r = run(&c.lines(), &o);
                t.check(&format!("cert: Bettinelli ({},2) [{}] matches --reference bettinelli", n, conv.name()), accept(&r), &format!("{:?}", r.failures));
            }
            for &(n, k) in &[(1, 1), (2, 1), (2, 2), (3, 1), (3, 3), (4, 4), (5, 3), (5, 5), (6, 3), (6, 4), (7, 3)] {
                let c = Cert::from_canonical(conv, n, k, gen::sorted_pairs(n, k));
                let r = run(&c.lines(), &opts(conv));
                t.check(&format!("cert: sorted-order fixture ({},{}) [{}] accepted", n, k, conv.name()), accept(&r), &format!("{:?}", r.failures));
            }
            for n in 1..=7 {
                let c = Cert::from_canonical(conv, n, 1, gen::identity_pairs(n));
                let r = run(&c.lines(), &opts(conv));
                t.check(&format!("cert: identity ({},1) [{}] accepted", n, conv.name()), accept(&r), &format!("{:?}", r.failures));
            }
        }
        // multi-group file, shuffled, CRLF line ends, blank lines, extra keys
        let mut lines = Vec::new();
        for n in 3..=5 {
            lines.extend(bettinelli_cert(Conv::Bettinelli, n).lines());
        }
        lines.extend(Cert::from_canonical(Conv::Bettinelli, 5, 3, gen::sorted_pairs(5, 3)).lines());
        let mut rng = Rng(12345);
        for i in (1..lines.len()).rev() {
            let j = rng.below(i + 1);
            lines.swap(i, j);
        }
        let mut text = String::new();
        for (i, l) in lines.iter().enumerate() {
            let l2 = if i % 7 == 0 { l.replacen('{', "{\"note\":\"extra key\",\"meta\":[1,2,{\"x\":null}],", 1) } else { l.clone() };
            text.push_str(&l2);
            text.push_str(if i % 3 == 0 { "\r\n" } else { "\n" });
            if i % 11 == 0 {
                text.push_str("   \n");
            }
        }
        let r = cert::check_bytes(text.as_bytes(), &opts(Conv::Bettinelli));
        t.check(
            "cert: multi-group shuffled file with CRLF, blank lines and extra keys accepted (4 groups)",
            accept(&r) && r.groups.len() == 4,
            &format!("{:?}", r.failures),
        );
        // map digest is independent of order and convention
        let a = run(&bettinelli_cert(Conv::Bettinelli, 6).lines(), &opts(Conv::Bettinelli));
        let mut zl = bettinelli_cert(Conv::Zeilberger, 6).lines();
        zl.reverse();
        let b = run(&zl, &opts(Conv::Zeilberger));
        t.check(
            "cert: map digest identical for the same map in both conventions and orders",
            accept(&a) && accept(&b) && a.map_digest.is_some() && a.map_digest == b.map_digest,
            "",
        );
        t.check("cert: compare() of the two identical maps succeeds", cert::compare(&a, &b).is_ok(), "");
        let s = run(&Cert::from_canonical(Conv::Bettinelli, 6, 2, gen::sorted_pairs(6, 2)).lines(), &opts(Conv::Bettinelli));
        t.check(
            "cert: compare() of two different bijections of (6,2) fails",
            accept(&s) && cert::compare(&a, &s).is_err() && s.map_digest != a.map_digest,
            "",
        );
    }

    // ---------------------------------------------------------------- certificate checker: mutations
    {
        let base_list: Vec<Cert> = vec![
            bettinelli_cert(Conv::Bettinelli, 6),
            bettinelli_cert(Conv::Zeilberger, 5),
            Cert::from_canonical(Conv::Bettinelli, 5, 3, gen::sorted_pairs(5, 3)),
            Cert::from_canonical(Conv::Zeilberger, 5, 3, gen::sorted_pairs(5, 3)),
            Cert::from_canonical(Conv::Bettinelli, 4, 4, gen::sorted_pairs(4, 4)),
            Cert::from_canonical(Conv::Bettinelli, 6, 1, gen::identity_pairs(6)),
        ];
        let mut rng = Rng(0xDEADBEEF);
        for base in &base_list {
            let (n, k) = (base.pairs[0].0, base.pairs[0].1);
            let tag = format!("({},{}) [{}]", n, k, base.conv.name());
            let o = opts(base.conv);
            let len = base.pairs.len();
            // drop a pair
            let mut ok = true;
            for _ in 0..5 {
                let mut c = base.clone();
                c.pairs.remove(rng.below(len));
                ok &= run(&c.lines(), &o).verdict == Verdict::Reject;
            }
            t.check(&format!("mutation {}: drop a pair -> REJECT", tag), ok, "");
            // duplicate a line
            let mut c = base.clone();
            let p = c.pairs[rng.below(len)].clone();
            c.pairs.push(p);
            t.check(&format!("mutation {}: duplicate a line -> REJECT", tag), run(&c.lines(), &o).verdict == Verdict::Reject, "");
            // duplicate an image (magog of line b copied into line a), and the same for gog
            let (a, b) = (rng.below(len), rng.below(len - 1));
            let b = if b >= a { b + 1 } else { b };
            let mut c = base.clone();
            c.pairs[a].3 = c.pairs[b].3.clone();
            let r1 = run(&c.lines(), &o);
            let mut c = base.clone();
            c.pairs[a].2 = c.pairs[b].2.clone();
            let r2 = run(&c.lines(), &o);
            t.check(
                &format!("mutation {}: duplicate an image (magog / gog) -> REJECT", tag),
                r1.verdict == Verdict::Reject && r2.verdict == Verdict::Reject,
                &format!("{:?} {:?}", r1.failures, r2.failures),
            );
            // perturb an entry
            let mut accepted = 0;
            for _ in 0..200 {
                let mut c = base.clone();
                let li = rng.below(len);
                let side = rng.below(2);
                let arr = if side == 0 { &mut c.pairs[li].2 } else { &mut c.pairs[li].3 };
                let r = rng.below(arr.len());
                let col = rng.below(arr[r].len());
                let delta = [-3i64, -2, -1, 1, 2, 3, n as i64][rng.below(7)];
                arr[r][col] += delta;
                if run(&c.lines(), &o).verdict == Verdict::Accept {
                    accepted += 1;
                }
            }
            t.check(&format!("mutation {}: 200 random single-entry perturbations -> none accepted", tag), accepted == 0, &format!("{} accepted", accepted));
            // swap two unequal entries inside one row
            let mut accepted = 0;
            let mut tried = 0;
            for _ in 0..200 {
                let mut c = base.clone();
                let li = rng.below(len);
                let side = rng.below(2);
                let arr = if side == 0 { &mut c.pairs[li].2 } else { &mut c.pairs[li].3 };
                let r = rng.below(arr.len());
                if arr[r].len() < 2 {
                    continue;
                }
                let i1 = rng.below(arr[r].len());
                let i2 = rng.below(arr[r].len());
                if arr[r][i1] == arr[r][i2] {
                    continue;
                }
                arr[r].swap(i1, i2);
                tried += 1;
                if run(&c.lines(), &o).verdict == Verdict::Accept {
                    accepted += 1;
                }
            }
            t.check(
                &format!("mutation {}: {} swaps of two unequal entries in a row -> none accepted", tag, tried),
                accepted == 0,
                &format!("{} accepted", accepted),
            );
            // swap two images: still a bijection (ACCEPT), but differs from the reference map
            let mut c = base.clone();
            let (a, b) = (0, len - 1);
            let tmp = c.pairs[a].3.clone();
            c.pairs[a].3 = c.pairs[b].3.clone();
            c.pairs[b].3 = tmp;
            let rs = run(&c.lines(), &o);
            let rb = run(&base.lines(), &o);
            t.check(
                &format!("mutation {}: swap two images -> still a bijection (plain check ACCEPTs, digest changes)", tag),
                rs.verdict == Verdict::Accept && rb.verdict == Verdict::Accept && rs.map_digest != rb.map_digest,
                &format!("{:?}", rs.failures),
            );
            t.check(
                &format!("mutation {}: swap two images -> --compare with the original REJECTs", tag),
                cert::compare(&rs, &rb).is_err(),
                "",
            );
            if k == 2 && n >= 3 {
                let mut o2 = o.clone();
                o2.reference_bettinelli = true;
                t.check(
                    &format!("mutation {}: swap two images -> --reference bettinelli REJECTs", tag),
                    run(&c.lines(), &o2).verdict == Verdict::Reject,
                    "",
                );
            }
            // swap the gog and magog fields of a line
            let mut c = base.clone();
            let li = rng.below(len);
            let (g, m) = (c.pairs[li].2.clone(), c.pairs[li].3.clone());
            c.pairs[li].2 = m;
            c.pairs[li].3 = g;
            t.check(
                &format!("mutation {}: swap gog and magog fields -> not accepted", tag),
                run(&c.lines(), &o).verdict != Verdict::Accept || (k == 1 && base.conv == Conv::Bettinelli),
                "",
            );
            // change n or k on one line
            let mut ok = true;
            for (dn, dk) in [(1i64, 0i64), (-1, 0), (0, 1), (0, -1)] {
                let mut c = base.clone();
                let li = rng.below(len);
                let nn = c.pairs[li].0 as i64 + dn;
                let kk = c.pairs[li].1 as i64 + dk;
                if nn < 0 || kk < 0 {
                    continue;
                }
                c.pairs[li].0 = nn as usize;
                c.pairs[li].1 = kk as usize;
                ok &= run(&c.lines(), &o).verdict != Verdict::Accept;
            }
            t.check(&format!("mutation {}: change n or k on one line -> not accepted", tag), ok, "");
            // shape damage: drop last entry of a row, add an entry, add a row, drop a row
            let mut ok = true;
            for kind in 0..4 {
                for side in 0..2 {
                    let mut c = base.clone();
                    let li = rng.below(len);
                    let arr = if side == 0 { &mut c.pairs[li].2 } else { &mut c.pairs[li].3 };
                    match kind {
                        0 => {
                            let r = arr.len() - 1;
                            arr[r].pop();
                        }
                        1 => {
                            let r = rng.below(arr.len());
                            let last = *arr[r].last().unwrap();
                            arr[r].push(last);
                        }
                        2 => arr.push(vec![1]),
                        _ => {
                            arr.pop();
                        }
                    }
                    ok &= run(&c.lines(), &o).verdict != Verdict::Accept;
                }
            }
            t.check(&format!("mutation {}: shape damage (8 kinds) -> not accepted", tag), ok, "");
            // wrong convention
            let other = if base.conv == Conv::Bettinelli { Conv::Zeilberger } else { Conv::Bettinelli };
            let stripped: Vec<String> = base.lines().iter().map(|l| l.replace(&format!(",\"convention\":\"{}\"", base.conv.name()), "")).collect();
            let rw = run(&stripped, &opts(other));
            let degenerate = n == 1;
            t.check(
                &format!("mutation {}: read with the other --convention (no convention key) -> not accepted", tag),
                rw.verdict != Verdict::Accept || degenerate,
                &format!("{:?}", rw.verdict),
            );
            let rk = run(&base.lines(), &opts(other));
            t.check(
                &format!("mutation {}: convention key contradicts --convention -> MALFORMED", tag),
                rk.verdict == Verdict::Malformed,
                "",
            );
            // an entry 0 / negative / huge
            let mut ok = true;
            for v in [0i64, -1, i64::MAX, i64::MIN] {
                let mut c = base.clone();
                let li = rng.below(len);
                c.pairs[li].3[0][0] = v;
                ok &= run(&c.lines(), &o).verdict == Verdict::Reject;
            }
            t.check(&format!("mutation {}: entries 0, -1, i64::MAX, i64::MIN -> REJECT", tag), ok, "");
            // JSON-level damage
            let lines = base.lines();
            let li = rng.below(len);
            let mut ok = true;
            let mut tweaks: Vec<String> = vec![
                lines[li].replacen("[[1", "[[1.0", 1),
                lines[li].replacen("[[1", "[[1e0", 1),
                lines[li].replacen("[[1", "[[99999999999999999999", 1),
                lines[li].replacen("}", ",}", 1),
                lines[li].replacen("{", &format!("{{\"n\":{},", n), 1),
                lines[li].replacen("\"magog\"", "\"Magog\"", 1),
                lines[li].replacen("\"gog\":[", "\"gog\":[1,", 1),
                lines[li][..lines[li].len() - 3].to_string(),
                lines[li].replacen(&format!("\"n\":{}", n), &format!("\"n\":\"{}\"", n), 1),
                "[1,2,3]".to_string(),
            ];
            tweaks.retain(|s| s != &lines[li]);
            for tw in &tweaks {
                let mut l2 = lines.clone();
                l2[li] = tw.clone();
                let v = run(&l2, &o).verdict;
                ok &= v == Verdict::Malformed;
            }
            t.check(&format!("mutation {}: {} JSON/schema damages -> MALFORMED", tag, tweaks.len()), ok, "");
            // partial mode
            let mut c = base.clone();
            c.pairs.truncate((len + 1) / 2);
            let mut op = o.clone();
            op.partial = true;
            let rp = run(&c.lines(), &op);
            let p = c.pairs[0].clone();
            c.pairs.push(p);
            let rp2 = run(&c.lines(), &op);
            t.check(
                &format!("partial mode {}: half the pairs -> ACCEPT(partial); plus a duplicate -> REJECT", tag),
                (rp.verdict == Verdict::Accept || len == 1) && rp2.verdict == Verdict::Reject,
                &format!("{:?} {:?}", rp.failures, rp2.failures),
            );
        }
        // whole-file cases
        t.check("cert: empty file -> REJECT", cert::check_bytes(b"", &Opts::default()).verdict == Verdict::Reject, "");
        t.check("cert: only blank lines -> REJECT", cert::check_bytes(b"\n  \n\r\n", &Opts::default()).verdict == Verdict::Reject, "");
        let bad_nk = r#"{"n":2,"k":3,"gog":[[1]],"magog":[[1]]}"#;
        t.check("cert: k > n -> REJECT", cert::check_bytes(bad_nk.as_bytes(), &Opts::default()).verdict == Verdict::Reject, "");
        let big = r#"{"n":40,"k":1,"gog":[[1]],"magog":[[1]]}"#;
        t.check("cert: n beyond counter limit -> MALFORMED (cannot verify)", cert::check_bytes(big.as_bytes(), &Opts::default()).verdict == Verdict::Malformed, "");
        let ref_k3 = Cert::from_canonical(Conv::Bettinelli, 4, 3, gen::sorted_pairs(4, 3));
        let mut o = opts(Conv::Bettinelli);
        o.reference_bettinelli = true;
        t.check("cert: --reference bettinelli on k = 3 -> MALFORMED", run(&ref_k3.lines(), &o).verdict == Verdict::Malformed, "");
        // incomplete certificate reports the first missing objects
        let mut c = bettinelli_cert(Conv::Bettinelli, 4);
        c.pairs.remove(0);
        let r = run(&c.lines(), &opts(Conv::Bettinelli));
        t.check(
            "cert: incomplete certificate names a missing magog and gog",
            r.verdict == Verdict::Reject && r.failures.iter().any(|f| f.contains("first missing magog") && f.contains("first missing gog")),
            &format!("{:?}", r.failures),
        );
        // max-errors collects several failures
        let mut c = bettinelli_cert(Conv::Bettinelli, 5);
        for i in 0..5 {
            c.pairs[i].3[0][0] = 0;
        }
        let mut o = opts(Conv::Bettinelli);
        o.max_errors = 10;
        let r = run(&c.lines(), &o);
        t.check("cert: --max-errors 10 reports all 5 bad lines", r.failures.len() == 5, &format!("{}", r.failures.len()));

        // p06-gogmagog-bijection-v1 files (the src/p06/gogmagog.py format) are read directly
        let py_file = |hdr: &str, pairs: &[(Arr, Arr)]| -> String {
            let mut s = format!("{}\n", hdr);
            for (g, m) in pairs {
                s.push_str(&format!("{{\"gog\":{},\"magog\":{}}}\n", fmt_arr(g), fmt_arr(m)));
            }
            s
        };
        let py_hdr = |n: usize, k: usize, count: usize| {
            format!(
                "{{\"count\": {}, \"direction\": \"gog->magog\", \"format\": \"{}\", \"k\": {}, \"map\": \"t\", \"n\": {}}}",
                count,
                cert::PY_FORMAT,
                k,
                n
            )
        };
        let oz = opts(Conv::Zeilberger);
        let v_of = |s: &str, o: &Opts| cert::check_bytes(s.as_bytes(), o).verdict;
        for &(n, k) in &[(1, 1), (3, 2), (4, 4), (5, 3), (6, 3)] {
            let p = gen::sorted_pairs(n, k);
            let text = py_file(&py_hdr(n, k, p.len()), &p);
            let r = cert::check_bytes(text.as_bytes(), &oz);
            let keyed = run(&Cert::from_canonical(Conv::Bettinelli, n, k, p.clone()).lines(), &opts(Conv::Bettinelli));
            t.check(
                &format!("p06v1: ({},{}) accepted with --convention zeilberger; same map digest as keyed; file sha256", n, k),
                accept(&r) && accept(&keyed) && r.map_digest == keyed.map_digest && r.sha256 == sha256::hex(text.as_bytes()),
                &format!("{:?}", r.failures),
            );
        }
        let (n, k) = (5, 3);
        let p = gen::sorted_pairs(n, k);
        let c = p.len();
        let good = py_file(&py_hdr(n, k, c), &p);
        t.check("p06v1: default (bettinelli) convention -> MALFORMED", v_of(&good, &opts(Conv::Bettinelli)) == Verdict::Malformed, "");
        t.check("p06v1: header count too large -> REJECT", v_of(&py_file(&py_hdr(n, k, c + 1), &p), &oz) == Verdict::Reject, "");
        t.check("p06v1: pair dropped, count adjusted -> REJECT", v_of(&py_file(&py_hdr(n, k, c - 1), &p[1..]), &oz) == Verdict::Reject, "");
        let mut dup = p.clone();
        dup.push(p[7].clone());
        t.check("p06v1: duplicated pair -> REJECT", v_of(&py_file(&py_hdr(n, k, c + 1), &dup), &oz) == Verdict::Reject, "");
        let mut sw = p.clone();
        let (m3, m4) = (sw[3].1.clone(), sw[4].1.clone());
        sw[3].1 = m4;
        sw[4].1 = m3;
        t.check("p06v1: two images swapped -> ACCEPT (still a bijection)", v_of(&py_file(&py_hdr(n, k, c), &sw), &oz) == Verdict::Accept, "");
        t.check("p06v1: header claims (5,2) -> REJECT", v_of(&py_file(&py_hdr(5, 2, c), &p), &oz) == Verdict::Reject, "");
        t.check("p06v1: header only -> REJECT", v_of(&py_file(&py_hdr(n, k, 0), &[]), &oz) == Verdict::Reject, "");
        let extra = good.replacen("\n{\"gog\"", "\n{\"note\":1,\"gog\"", 1);
        t.check("p06v1: pair line with an extra key -> MALFORMED", v_of(&extra, &oz) == Verdict::Malformed, "");
        let keyed_line = good.replacen("\n{\"gog\"", "\n{\"n\":5,\"k\":3,\"gog\"", 1);
        t.check("p06v1: pair line with n,k keys -> MALFORMED", v_of(&keyed_line, &oz) == Verdict::Malformed, "");
        let dupkey = good.replacen("\n{\"gog\":", "\n{\"gog\":[[9]],\"gog\":", 1);
        t.check("p06v1: duplicate JSON key in a pair line -> MALFORMED", v_of(&dupkey, &oz) == Verdict::Malformed, "");
        for (what, h) in [
            ("unknown format", good.replacen(cert::PY_FORMAT, "p06-gogmagog-bijection-v0", 1)),
            ("wrong direction", good.replacen("gog->magog", "magog->gog", 1)),
            ("non-integer count", good.replacen(&format!("\"count\": {}", c), &format!("\"count\": \"{}\"", c), 1)),
            ("k > n", py_file(&py_hdr(2, 3, c), &p)),
        ] {
            t.check(&format!("p06v1: header with {} -> MALFORMED", what), v_of(&h, &oz) == Verdict::Malformed, "");
        }
        let second = format!("{}{}", good, py_hdr(n, k, c));
        t.check("p06v1: a second header line -> MALFORMED", v_of(&second, &oz) == Verdict::Malformed, "");
        let keyed_first = format!("{}\n{}", Cert::from_canonical(Conv::Zeilberger, n, k, p.clone()).lines().join("\n"), py_hdr(n, k, c));
        t.check("p06v1: a header after keyed lines -> MALFORMED", v_of(&keyed_first, &oz) == Verdict::Malformed, "");
    }

    println!();
    println!("selftest: {} passed, {} failed ({:.1} s)", t.pass, t.fail, t0.elapsed().as_secs_f64());
    if t.fail > 0 {
        for n in &t.failed_names {
            println!("  failed: {}", n);
        }
        println!("RESULT: SELFTEST FAILED");
        1
    } else {
        println!("RESULT: SELFTEST PASSED");
        0
    }
}
