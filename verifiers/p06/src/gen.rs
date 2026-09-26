//! Certificate generators (test fixtures) and format converters.
//!
//! * `gen bettinelli N`  : Bettinelli's Phi_N on every (N,2) Magog trapezoid (a real bijection).
//! * `gen sorted N K`    : i-th Magog <-> i-th Gog in lexicographic order (a valid but arbitrary
//!                         bijection; a FIXTURE for testing the checker, not a candidate rule).
//! * `gen identity N`    : k = 1, g_{1,j} = m_{1,j} (the two (N,1) families coincide).
//! * `convert`           : re-emit a certificate in the other convention (each line validated).
//! * `normalize`         : print the canonical sorted certificate whose SHA-256 is the map digest.

use crate::bettinelli;
use crate::cert;
use crate::defs::{cert_line, convert, validate, Arr, Conv, Side};
use crate::enumerate;
use crate::json::{self, Json};
use std::io::Write;

pub fn bettinelli_pairs(n: usize) -> Vec<(Arr, Arr, u8)> {
    // returns (gog_b, magog_b, case), in Bettinelli coordinates
    let mut out = Vec::new();
    enumerate::for_each(Side::Magog, n, 2, &mut |mz| {
        let mb = convert(Conv::Zeilberger, Conv::Bettinelli, Side::Magog, n, 2, mz);
        let (gb, case) = bettinelli::phi(n, &mb);
        out.push((gb, mb, case));
    });
    out
}

pub fn sorted_pairs(n: usize, k: usize) -> Vec<(Arr, Arr)> {
    // canonical (Zeilberger) arrays
    let gs = enumerate::all(Side::Gog, n, k);
    let ms = enumerate::all(Side::Magog, n, k);
    assert_eq!(gs.len(), ms.len(), "Gog and Magog counts differ at ({},{})", n, k);
    gs.into_iter().zip(ms).collect()
}

pub fn identity_pairs(n: usize) -> Vec<(Arr, Arr)> {
    // canonical: Magog c_{1,j}; Gog d_{j,1}.  Identity in Bettinelli coordinates: g_{1,j} = m_{1,j}.
    enumerate::all(Side::Magog, n, 1)
        .into_iter()
        .map(|c| {
            let d: Arr = c[0].iter().map(|&x| vec![x]).collect();
            (d, c)
        })
        .collect()
}

fn parse_conv_flag(args: &[String], i: &mut usize, conv: &mut Conv) -> bool {
    if args[*i] == "--convention" {
        match args.get(*i + 1).and_then(|s| Conv::parse(s)) {
            Some(c) => {
                *conv = c;
                *i += 2;
                true
            }
            None => false,
        }
    } else {
        false
    }
}

pub fn gen_cli(args: &[String]) -> i32 {
    let usage = || {
        eprintln!("usage: p06_verify gen bettinelli N | sorted N K | identity N  [--convention bettinelli|zeilberger]");
        2
    };
    if args.is_empty() {
        return usage();
    }
    let what = args[0].clone();
    let mut nums: Vec<usize> = Vec::new();
    let mut conv = Conv::Bettinelli;
    let mut i = 1;
    while i < args.len() {
        if args[i].starts_with("--") {
            if !parse_conv_flag(args, &mut i, &mut conv) {
                return usage();
            }
        } else {
            match args[i].parse::<usize>() {
                Ok(x) => nums.push(x),
                Err(_) => return usage(),
            }
            i += 1;
        }
    }
    let stdout = std::io::stdout();
    let mut out = std::io::BufWriter::new(stdout.lock());
    match (what.as_str(), nums.as_slice()) {
        ("bettinelli", &[n]) if n >= 3 && n <= 14 => {
            for (gb, mb, _) in bettinelli_pairs(n) {
                let g = convert(Conv::Bettinelli, conv, Side::Gog, n, 2, &gb);
                let m = convert(Conv::Bettinelli, conv, Side::Magog, n, 2, &mb);
                writeln!(out, "{}", cert_line(conv, n, 2, &g, &m)).unwrap();
            }
        }
        ("sorted", &[n, k]) if 1 <= k && k <= n && n <= 9 => {
            for (gz, mz) in sorted_pairs(n, k) {
                let g = convert(Conv::Zeilberger, conv, Side::Gog, n, k, &gz);
                let m = convert(Conv::Zeilberger, conv, Side::Magog, n, k, &mz);
                writeln!(out, "{}", cert_line(conv, n, k, &g, &m)).unwrap();
            }
        }
        ("identity", &[n]) if n >= 1 && n <= 16 => {
            for (gz, mz) in identity_pairs(n) {
                let g = convert(Conv::Zeilberger, conv, Side::Gog, n, 1, &gz);
                let m = convert(Conv::Zeilberger, conv, Side::Magog, n, 1, &mz);
                writeln!(out, "{}", cert_line(conv, n, 1, &g, &m)).unwrap();
            }
        }
        _ => return usage(),
    }
    0
}

/// convert --from C1 --to C2 FILE : validates every line in C1 and prints it in C2.
pub fn convert_cli(args: &[String]) -> i32 {
    let mut from: Option<Conv> = None;
    let mut to: Option<Conv> = None;
    let mut path: Option<String> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--from" => {
                from = args.get(i + 1).and_then(|s| Conv::parse(s));
                i += 2
            }
            "--to" => {
                to = args.get(i + 1).and_then(|s| Conv::parse(s));
                i += 2
            }
            p if path.is_none() => {
                path = Some(p.to_string());
                i += 1
            }
            _ => {
                eprintln!("convert: unexpected argument");
                return 2;
            }
        }
    }
    let (from, to, path) = match (from, to, path) {
        (Some(a), Some(b), Some(p)) => (a, b, p),
        _ => {
            eprintln!("usage: p06_verify convert --from bettinelli|zeilberger --to bettinelli|zeilberger FILE|-");
            return 2;
        }
    };
    let data = if path == "-" {
        let mut v = Vec::new();
        use std::io::Read;
        std::io::stdin().read_to_end(&mut v).unwrap();
        v
    } else {
        match std::fs::read(&path) {
            Ok(d) => d,
            Err(e) => {
                eprintln!("convert: {}", e);
                return 2;
            }
        }
    };
    let stdout = std::io::stdout();
    let mut out = std::io::BufWriter::new(stdout.lock());
    for (idx, line) in data.split(|&b| b == b'\n').enumerate() {
        if line.iter().all(|b| b.is_ascii_whitespace()) {
            continue;
        }
        let v = match json::parse(line.strip_suffix(b"\r").unwrap_or(line)) {
            Ok(v) => v,
            Err(e) => {
                eprintln!("convert: line {}: {}", idx + 1, e);
                return 2;
            }
        };
        let get_i = |key: &str| match v.get(key) {
            Some(Json::Int(x)) if *x >= 1 && *x <= 64 => Some(*x as usize),
            _ => None,
        };
        let get_a = |key: &str| -> Option<Arr> {
            match v.get(key) {
                Some(Json::Arr(rows)) => rows
                    .iter()
                    .map(|r| match r {
                        Json::Arr(xs) => xs.iter().map(|x| if let Json::Int(y) = x { Some(*y) } else { None }).collect(),
                        _ => None,
                    })
                    .collect(),
                _ => None,
            }
        };
        let (n, k, g, m) = match (get_i("n"), get_i("k"), get_a("gog"), get_a("magog")) {
            (Some(n), Some(k), Some(g), Some(m)) if k <= n => (n, k, g, m),
            _ => {
                eprintln!("convert: line {}: bad schema", idx + 1);
                return 2;
            }
        };
        if let Some(c) = v.get("convention") {
            if !matches!(c, Json::Str(s) if Conv::parse(s) == Some(from)) {
                eprintln!("convert: line {}: convention key does not match --from", idx + 1);
                return 2;
            }
        }
        for (side, a) in [(Side::Gog, &g), (Side::Magog, &m)] {
            if let Err(e) = validate(from, side, n, k, a) {
                eprintln!("convert: line {}: invalid {}: {}", idx + 1, side.name(), e);
                return 1;
            }
        }
        let g2 = convert(from, to, Side::Gog, n, k, &g);
        let m2 = convert(from, to, Side::Magog, n, k, &m);
        writeln!(out, "{}", cert_line(to, n, k, &g2, &m2)).unwrap();
    }
    0
}

/// normalize FILE [--convention C]: check the certificate and print its canonical sorted form.
pub fn normalize_cli(args: &[String]) -> i32 {
    let mut opts = cert::Opts::default();
    let mut path: Option<String> = None;
    let mut i = 0;
    while i < args.len() {
        if args[i] == "--convention" {
            match args.get(i + 1).and_then(|s| Conv::parse(s)) {
                Some(c) => opts.conv = c,
                None => return 2,
            }
            i += 2;
        } else if args[i] == "--partial" {
            opts.partial = true;
            i += 1;
        } else if path.is_none() {
            path = Some(args[i].clone());
            i += 1;
        } else {
            return 2;
        }
    }
    let path = match path {
        Some(p) => p,
        None => return 2,
    };
    let f = match std::fs::File::open(&path) {
        Ok(f) => f,
        Err(e) => {
            eprintln!("normalize: {}", e);
            return 2;
        }
    };
    let rep = cert::check_reader(&mut std::io::BufReader::new(f), &opts);
    if rep.verdict != cert::Verdict::Accept {
        eprintln!("normalize: certificate not accepted: {:?}", rep.failures.first());
        return rep.verdict.code();
    }
    let stdout = std::io::stdout();
    let mut out = std::io::BufWriter::new(stdout.lock());
    cert::for_each_canonical_line(&rep, &mut |l| out.write_all(l.as_bytes()).unwrap());
    0
}
