//! Bijection-certificate checker.
//!
//! A certificate is a JSONL file; each non-blank line is one pair
//!   {"n": N, "k": K, "gog": [[...],...], "magog": [[...],...]}
//! (optional "convention": "bettinelli" | "zeilberger", which must match the checker's
//! `--convention`; any other key is ignored).  The pairs of each (n,k) group must form the graph of
//! a bijection between Gog(n,k) and Magog(n,k).  See verifiers/P06_VERIFIERS.md.
//!
//! The input is streamed; per pair only two compact keys and a line number are stored.

use crate::bettinelli;
use crate::count::{self, FastMap};
use crate::defs::{convert, decode, encode, fmt_arr, shape, validate, Arr, Conv, Side};
use crate::enumerate;
use crate::json::{self, Json};
use crate::sha256;
use std::collections::BTreeMap;
use std::io::BufRead;

#[derive(Clone, Copy, PartialEq, Eq, Debug, PartialOrd, Ord)]
pub enum Verdict {
    Accept,
    Reject,
    Malformed,
    Internal,
}

impl Verdict {
    pub fn code(self) -> i32 {
        match self {
            Verdict::Accept => 0,
            Verdict::Reject => 1,
            Verdict::Malformed => 2,
            Verdict::Internal => 3,
        }
    }
    pub fn name(self) -> &'static str {
        match self {
            Verdict::Accept => "ACCEPT",
            Verdict::Reject => "REJECT",
            Verdict::Malformed => "MALFORMED",
            Verdict::Internal => "INTERNAL_ERROR",
        }
    }
}

#[derive(Clone, Debug)]
pub struct Opts {
    pub conv: Conv,
    pub partial: bool,
    pub reference_bettinelli: bool,
    pub max_errors: usize,
    pub max_n: usize,
    pub missing_scan_limit: u128,
    pub digest: bool,
}

impl Default for Opts {
    fn default() -> Self {
        Opts {
            conv: Conv::Bettinelli,
            partial: false,
            reference_bettinelli: false,
            max_errors: 1,
            max_n: count::DP_NMAX,
            missing_scan_limit: 20_000_000,
            digest: true,
        }
    }
}

/// Compact, injective key for a canonical (Zeilberger) row-major byte encoding.  Within one (n,k)
/// group all encodings have the same length, so packing 5 bits per cell (when there are at most
/// 25 cells, all < 32) is injective there; otherwise the bytes are stored.
#[derive(Clone, PartialEq, Eq, Hash, PartialOrd, Ord, Debug)]
pub enum Key {
    P(u128),
    V(Box<[u8]>),
}

impl Key {
    pub fn new(b: &[u8]) -> Key {
        if b.len() <= 25 && b.iter().all(|&x| x < 32) {
            let mut v = 0u128;
            for (i, &x) in b.iter().enumerate() {
                v |= (x as u128) << (5 * i);
            }
            Key::P(v)
        } else {
            Key::V(b.into())
        }
    }
    pub fn bytes(&self, len: usize) -> Vec<u8> {
        match self {
            Key::P(v) => (0..len).map(|i| ((v >> (5 * i)) & 31) as u8).collect(),
            Key::V(b) => b.to_vec(),
        }
    }
}

fn cells(side: Side, n: usize, k: usize) -> usize {
    shape(Conv::Zeilberger, side, n, k).iter().sum()
}

#[derive(Default)]
pub struct Group {
    /// canonical gog key -> line number
    pub gog_line: FastMap<Key, usize>,
    /// canonical magog key -> (canonical gog key, line number)
    pub magog_to: FastMap<Key, (Key, usize)>,
    pub expected: Option<u128>,
}

pub struct Report {
    pub verdict: Verdict,
    pub failures: Vec<String>,
    pub notes: Vec<String>,
    pub groups: BTreeMap<(usize, usize), Group>,
    pub lines: usize,
    pub pairs: usize,
    pub sha256: String,
    pub map_digest: Option<String>,
}

impl Report {
    fn fail(&mut self, v: Verdict, msg: String) {
        if v > self.verdict {
            self.verdict = v;
        }
        self.failures.push(msg);
    }
}

fn as_int(v: &Json) -> Option<i64> {
    match v {
        Json::Int(x) => Some(*x),
        _ => None,
    }
}

fn as_arr2(v: &Json) -> Option<Arr> {
    match v {
        Json::Arr(rows) => {
            let mut out = Vec::with_capacity(rows.len());
            for r in rows {
                match r {
                    Json::Arr(xs) => {
                        let mut row = Vec::with_capacity(xs.len());
                        for x in xs {
                            row.push(as_int(x)?);
                        }
                        out.push(row);
                    }
                    _ => return None,
                }
            }
            Some(out)
        }
        _ => None,
    }
}

/// Canonical certificate line used for the map digest (Bettinelli convention, fixed key order,
/// no whitespace, terminated by "\n").
pub fn canonical_line(n: usize, k: usize, gog_z: &[u8], magog_z: &[u8]) -> String {
    let g = decode(Conv::Zeilberger, Side::Gog, n, k, gog_z);
    let m = decode(Conv::Zeilberger, Side::Magog, n, k, magog_z);
    let gb = convert(Conv::Zeilberger, Conv::Bettinelli, Side::Gog, n, k, &g);
    let mb = convert(Conv::Zeilberger, Conv::Bettinelli, Side::Magog, n, k, &m);
    format!("{{\"n\":{},\"k\":{},\"gog\":{},\"magog\":{}}}\n", n, k, fmt_arr(&gb), fmt_arr(&mb))
}

/// Visit the canonical lines of all pairs in bytewise-sorted order.  Groups are visited in the
/// order of their line prefix `{"n":N,"k":K,"gog":` (no such prefix is a proper prefix of
/// another), and lines are sorted within each group, which equals a global bytewise sort while
/// holding only one group's lines in memory.
pub fn for_each_canonical_line(rep: &Report, f: &mut dyn FnMut(&str)) {
    let mut order: Vec<(String, (usize, usize))> =
        rep.groups.keys().map(|&(n, k)| (format!("{{\"n\":{},\"k\":{},\"gog\":", n, k), (n, k))).collect();
    order.sort();
    for (_, (n, k)) in order {
        let g = &rep.groups[&(n, k)];
        let (lg, lm) = (cells(Side::Gog, n, k), cells(Side::Magog, n, k));
        let mut lines: Vec<String> = g
            .magog_to
            .iter()
            .map(|(mk, (gk, _))| canonical_line(n, k, &gk.bytes(lg), &mk.bytes(lm)))
            .collect();
        lines.sort_unstable();
        for l in &lines {
            f(l);
        }
    }
}

/// Check one non-blank line; on success the pair is recorded in `rep`.
fn check_line(line: &[u8], lineno: usize, opts: &Opts, rep: &mut Report) -> Result<(), (Verdict, String)> {
    let conv = opts.conv;
    let mal = |m: String| Err((Verdict::Malformed, format!("line {}: {}", lineno, m)));
    let v = match json::parse(line) {
        Ok(v) => v,
        Err(e) => return mal(format!("JSON error: {}", e)),
    };
    if !matches!(v, Json::Obj(_)) {
        return mal("expected a JSON object".into());
    }
    for key in ["n", "k", "gog", "magog"] {
        if v.get(key).is_none() {
            return mal(format!("missing key \"{}\"", key));
        }
    }
    if let Some(c) = v.get("convention") {
        if !matches!(c, Json::Str(s) if Conv::parse(s) == Some(conv)) {
            return mal(format!(
                "\"convention\" is {:?} but the checker runs with --convention {}; rerun with the matching --convention",
                c,
                conv.name()
            ));
        }
    }
    let (n, k) = match (as_int(v.get("n").unwrap()), as_int(v.get("k").unwrap())) {
        (Some(n), Some(k)) => (n, k),
        _ => return mal("\"n\" and \"k\" must be integers".into()),
    };
    let gog = match as_arr2(v.get("gog").unwrap()) {
        Some(a) => a,
        None => return mal("\"gog\" must be an array of arrays of integers".into()),
    };
    let magog = match as_arr2(v.get("magog").unwrap()) {
        Some(a) => a,
        None => return mal("\"magog\" must be an array of arrays of integers".into()),
    };
    let rej = |m: String| Err((Verdict::Reject, format!("line {}: {}", lineno, m)));
    if !(1 <= k && k <= n) {
        return rej(format!("(n,k) = ({},{}) is not a valid pair (need 1 <= k <= n)", n, k));
    }
    if n as u64 > opts.max_n as u64 {
        return mal(format!("cannot verify n = {} > {} (counter limit)", n, opts.max_n));
    }
    let (n, k) = (n as usize, k as usize);
    if let Err(e) = validate(conv, Side::Gog, n, k, &gog) {
        return rej(format!(
            "\"gog\" is not an ({},{}) Gog trapezoid [{} convention]: {}; gog = {}",
            n,
            k,
            conv.name(),
            e,
            fmt_arr(&gog)
        ));
    }
    if let Err(e) = validate(conv, Side::Magog, n, k, &magog) {
        return rej(format!(
            "\"magog\" is not an ({},{}) Magog trapezoid [{} convention]: {}; magog = {}",
            n,
            k,
            conv.name(),
            e,
            fmt_arr(&magog)
        ));
    }
    let gz = convert(conv, Conv::Zeilberger, Side::Gog, n, k, &gog);
    let mz = convert(conv, Conv::Zeilberger, Side::Magog, n, k, &magog);
    if opts.reference_bettinelli {
        if !(k == 2 && n >= 3) {
            return mal(format!("--reference bettinelli is defined only for k = 2 and n >= 3, got ({},{})", n, k));
        }
        let mb = convert(Conv::Zeilberger, Conv::Bettinelli, Side::Magog, n, k, &mz);
        let gb = convert(Conv::Zeilberger, Conv::Bettinelli, Side::Gog, n, k, &gz);
        let (img, case) = bettinelli::phi(n, &mb);
        if img != gb {
            return rej(format!(
                "pair disagrees with the reference rule: Bettinelli Phi_{}(magog) = {} (case {}), certificate gog = {} \
                 (both in Bettinelli coordinates)",
                n,
                fmt_arr(&img),
                case,
                fmt_arr(&gb)
            ));
        }
    }
    let gkey = Key::new(&encode(&gz));
    let mkey = Key::new(&encode(&mz));
    let grp = rep.groups.entry((n, k)).or_default();
    if let Some((_, prev)) = grp.magog_to.get(&mkey) {
        return rej(format!(
            "\"magog\" repeats the magog of line {} (each ({},{}) Magog trapezoid must occur exactly once); magog = {}",
            prev,
            n,
            k,
            fmt_arr(&magog)
        ));
    }
    if let Some(prev) = grp.gog_line.get(&gkey) {
        return rej(format!("\"gog\" repeats the gog of line {} (map not injective); gog = {}", prev, fmt_arr(&gog)));
    }
    grp.gog_line.insert(gkey.clone(), lineno);
    grp.magog_to.insert(mkey, (gkey, lineno));
    rep.pairs += 1;
    Ok(())
}

pub fn check_reader(rd: &mut dyn BufRead, opts: &Opts) -> Report {
    let mut rep = Report {
        verdict: Verdict::Accept,
        failures: vec![],
        notes: vec![],
        groups: BTreeMap::new(),
        lines: 0,
        pairs: 0,
        sha256: String::new(),
        map_digest: None,
    };
    let mut hasher = sha256::Sha256::new();
    let mut buf: Vec<u8> = Vec::with_capacity(1 << 12);
    let mut lineno = 0usize;
    loop {
        buf.clear();
        match rd.read_until(b'\n', &mut buf) {
            Ok(0) => break,
            Ok(_) => {}
            Err(e) => {
                rep.fail(Verdict::Malformed, format!("read error after line {}: {}", lineno, e));
                break;
            }
        }
        hasher.update(&buf);
        lineno += 1;
        if rep.failures.len() >= opts.max_errors {
            continue; // keep reading only to finish the file hash
        }
        let is_ws = |b: &u8| matches!(*b, b' ' | b'\t' | b'\r' | b'\n');
        let s = match buf.iter().position(|b| !is_ws(b)) {
            None => continue, // blank line
            Some(s) => s,
        };
        let e = buf.iter().rposition(|b| !is_ws(b)).unwrap();
        rep.lines += 1;
        let line = buf[s..=e].to_vec();
        if let Err((v, msg)) = check_line(&line, lineno, opts, &mut rep) {
            rep.fail(v, msg);
        }
    }
    rep.sha256 = hasher.hex();
    if !rep.failures.is_empty() {
        return rep;
    }
    if rep.pairs == 0 {
        rep.fail(Verdict::Reject, "certificate contains no pairs".into());
        return rep;
    }
    // Completeness: compare with independently counted sizes.
    let keys: Vec<(usize, usize)> = rep.groups.keys().cloned().collect();
    for (n, k) in keys {
        if rep.failures.len() >= opts.max_errors {
            break;
        }
        let (gc, mc) = match (count::count_gog_dp(n, k), count::count_magog_dp(n, k)) {
            (Ok(a), Ok(b)) => (a, b),
            (e1, e2) => {
                rep.fail(Verdict::Malformed, format!("group ({},{}): cannot count: {:?} / {:?}", n, k, e1.err(), e2.err()));
                continue;
            }
        };
        if gc != mc {
            rep.fail(
                Verdict::Internal,
                format!("group ({},{}): counters disagree, #Gog = {} but #Magog = {} (contradicts Z96 Lemma 1: bug)", n, k, gc, mc),
            );
            continue;
        }
        let p = rep.groups[&(n, k)].magog_to.len() as u128;
        rep.groups.get_mut(&(n, k)).unwrap().expected = Some(gc);
        if p > gc {
            rep.fail(
                Verdict::Internal,
                format!("group ({},{}): {} distinct valid pairs exceed the counted size {} (validator/counter bug)", n, k, p, gc),
            );
            continue;
        }
        if p < gc {
            if opts.partial {
                rep.notes.push(format!("group ({},{}): partial map, {} of {} objects covered", n, k, p, gc));
                continue;
            }
            let mut msg = format!(
                "group ({},{}): only {} pairs but #Gog(n,k) = #Magog(n,k) = {} (transfer counts); {} missing",
                n,
                k,
                p,
                gc,
                gc - p
            );
            if gc <= opts.missing_scan_limit {
                let g = &rep.groups[&(n, k)];
                let mut first_m: Option<Arr> = None;
                enumerate::for_each(Side::Magog, n, k, &mut |a| {
                    if first_m.is_none() && !g.magog_to.contains_key(&Key::new(&encode(a))) {
                        first_m = Some(a.clone());
                    }
                });
                let mut first_g: Option<Arr> = None;
                enumerate::for_each(Side::Gog, n, k, &mut |a| {
                    if first_g.is_none() && !g.gog_line.contains_key(&Key::new(&encode(a))) {
                        first_g = Some(a.clone());
                    }
                });
                if let Some(m) = first_m {
                    let mc = convert(Conv::Zeilberger, opts.conv, Side::Magog, n, k, &m);
                    msg.push_str(&format!("; first missing magog ({} convention): {}", opts.conv.name(), fmt_arr(&mc)));
                }
                if let Some(g) = first_g {
                    let gc2 = convert(Conv::Zeilberger, opts.conv, Side::Gog, n, k, &g);
                    msg.push_str(&format!("; first missing gog ({} convention): {}", opts.conv.name(), fmt_arr(&gc2)));
                }
            }
            rep.fail(Verdict::Reject, msg);
        }
    }
    if rep.failures.is_empty() && opts.digest {
        let mut h = sha256::Sha256::new();
        for_each_canonical_line(&rep, &mut |l| h.update(l.as_bytes()));
        rep.map_digest = Some(h.hex());
    }
    rep
}

pub fn check_bytes(data: &[u8], opts: &Opts) -> Report {
    let mut rd = std::io::Cursor::new(data);
    check_reader(&mut rd, opts)
}

/// Compare two reports: same groups, same magog -> gog map.
pub fn compare(a: &Report, b: &Report) -> Result<(), String> {
    let ka: Vec<_> = a.groups.keys().collect();
    let kb: Vec<_> = b.groups.keys().collect();
    if ka != kb {
        return Err(format!("the certificates cover different (n,k) groups: {:?} vs {:?}", ka, kb));
    }
    for (nk, ga) in &a.groups {
        let gb = &b.groups[nk];
        if ga.magog_to.len() != gb.magog_to.len() {
            return Err(format!("group {:?}: {} pairs vs {} pairs", nk, ga.magog_to.len(), gb.magog_to.len()));
        }
        let mut diffs: Vec<(&Key, &(Key, usize))> =
            ga.magog_to.iter().filter(|(m, (g, _))| gb.magog_to.get(*m).map(|x| &x.0) != Some(g)).collect();
        diffs.sort_by_key(|(_, (_, line))| *line);
        if let Some((m, (g, la))) = diffs.first() {
            let (n, k) = *nk;
            let (lg, lm) = (cells(Side::Gog, n, k), cells(Side::Magog, n, k));
            let to_b = |side: Side, key: &Key, len: usize| {
                let z = decode(Conv::Zeilberger, side, n, k, &key.bytes(len));
                fmt_arr(&convert(Conv::Zeilberger, Conv::Bettinelli, side, n, k, &z))
            };
            let other = match gb.magog_to.get(*m) {
                Some((g2, lb)) => format!("line {} of the comparison file maps it to gog {}", lb, to_b(Side::Gog, g2, lg)),
                None => "the comparison file does not contain it".to_string(),
            };
            return Err(format!(
                "group ({},{}): {} of {} pairs differ; first (by line): magog {} is mapped to gog {} on line {}, but {} \
                 (Bettinelli coordinates)",
                n,
                k,
                diffs.len(),
                ga.magog_to.len(),
                to_b(Side::Magog, m, lm),
                to_b(Side::Gog, g, lg),
                la,
                other
            ));
        }
    }
    Ok(())
}

fn check_path(path: &str, opts: &Opts) -> Result<Report, String> {
    if path == "-" {
        let stdin = std::io::stdin();
        let mut lock = stdin.lock();
        Ok(check_reader(&mut lock, opts))
    } else {
        let f = std::fs::File::open(path).map_err(|e| format!("cannot read {}: {}", path, e))?;
        let mut rd = std::io::BufReader::with_capacity(1 << 20, f);
        Ok(check_reader(&mut rd, opts))
    }
}

pub fn print_report(path: &str, opts: &Opts, rep: &Report) {
    println!("P06 bijection-certificate check (verifiers/p06, Rust)");
    println!("file: {}", path);
    println!("sha256: {}", rep.sha256);
    println!(
        "convention: {}   mode: {}{}",
        opts.conv.name(),
        if opts.partial { "partial (validity + injectivity only)" } else { "bijection" },
        if opts.reference_bettinelli { "   reference: bettinelli Phi_n" } else { "" }
    );
    println!("non-blank lines read: {}   valid distinct pairs: {}", rep.lines, rep.pairs);
    for (&(n, k), g) in &rep.groups {
        let exp = g.expected.map(|x| x.to_string()).unwrap_or_else(|| "?".into());
        println!("group (n={},k={}): pairs {}   #Gog = #Magog = {} (transfer DP)", n, k, g.magog_to.len(), exp);
    }
    for note in &rep.notes {
        println!("note: {}", note);
    }
    for f in &rep.failures {
        println!("FAIL: {}", f);
    }
    if let Some(d) = &rep.map_digest {
        println!("map digest (sha256 of canonical sorted certificate): {}", d);
    }
}

pub fn cli(args: &[String]) -> i32 {
    let mut opts = Opts::default();
    let mut path: Option<String> = None;
    let mut compare_path: Option<String> = None;
    let mut compare_conv: Option<Conv> = None;
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        match a {
            "--convention" | "--compare-convention" => {
                match args.get(i + 1).and_then(|s| Conv::parse(s)) {
                    Some(c) if a == "--convention" => opts.conv = c,
                    Some(c) => compare_conv = Some(c),
                    None => {
                        eprintln!("check: {} needs bettinelli|zeilberger", a);
                        return 2;
                    }
                }
                i += 2;
            }
            "--partial" => {
                opts.partial = true;
                i += 1;
            }
            "--no-digest" => {
                opts.digest = false;
                i += 1;
            }
            "--reference" => {
                if args.get(i + 1).map(|s| s.as_str()) != Some("bettinelli") {
                    eprintln!("check: the only built-in reference rule is 'bettinelli' (k = 2)");
                    return 2;
                }
                opts.reference_bettinelli = true;
                i += 2;
            }
            "--compare" => {
                compare_path = args.get(i + 1).cloned();
                if compare_path.is_none() {
                    eprintln!("check: --compare needs a file");
                    return 2;
                }
                i += 2;
            }
            "--max-errors" => {
                match args.get(i + 1).and_then(|s| s.parse::<usize>().ok()) {
                    Some(m) if m >= 1 => opts.max_errors = m,
                    _ => {
                        eprintln!("check: --max-errors needs a positive integer");
                        return 2;
                    }
                }
                i += 2;
            }
            _ if path.is_none() && (!a.starts_with("--") || a == "-") => {
                path = Some(a.to_string());
                i += 1;
            }
            _ => {
                eprintln!("check: unexpected argument {}", a);
                return 2;
            }
        }
    }
    let path = match path {
        Some(p) => p,
        None => {
            eprintln!("check: missing certificate path (use - for stdin)");
            return 2;
        }
    };
    let t0 = std::time::Instant::now();
    let mut rep = match check_path(&path, &opts) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("check: {}", e);
            println!("RESULT: MALFORMED");
            return 2;
        }
    };
    if let Some(cp) = &compare_path {
        if rep.verdict == Verdict::Accept {
            let mut o2 = opts.clone();
            o2.reference_bettinelli = false;
            if let Some(c) = compare_conv {
                o2.conv = c;
            }
            match check_path(cp, &o2) {
                Err(e) => rep.fail(Verdict::Malformed, format!("--compare: {}", e)),
                Ok(rep2) => {
                    if rep2.verdict != Verdict::Accept {
                        rep.fail(
                            Verdict::Reject,
                            format!(
                                "--compare: the comparison certificate {} is not accepted ({}): {}",
                                cp,
                                rep2.verdict.name(),
                                rep2.failures.first().cloned().unwrap_or_default()
                            ),
                        );
                    } else if let Err(e) = compare(&rep, &rep2) {
                        rep.fail(Verdict::Reject, format!("--compare {}: maps differ: {}", cp, e));
                    } else {
                        rep.notes.push(format!(
                            "--compare {}: identical map (digest {})",
                            cp,
                            rep2.map_digest.clone().unwrap_or_default()
                        ));
                    }
                }
            }
            if rep.verdict != Verdict::Accept {
                rep.map_digest = None;
            }
        }
    }
    print_report(&path, &opts, &rep);
    println!("wall time: {:.2} s", t0.elapsed().as_secs_f64());
    let res = if rep.verdict == Verdict::Accept && opts.partial {
        "ACCEPT (partial: valid, injective, no duplicates; surjectivity NOT checked)".to_string()
    } else {
        rep.verdict.name().to_string()
    };
    println!("RESULT: {}", res);
    rep.verdict.code()
}
