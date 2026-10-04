// Red-team Rust tool for PS-L017 (independent of the discovery agent's venum.c / pdef.py).
// Exact paths use u128 with CHECKED arithmetic (any overflow panics; nothing can wrap silently).
// Objective via the inside-out block-sum recursion (state P, L, R, T), not the K_j recurrence used by venum.c.
//   attach x on the left : L' = x(1+L), R' = R + xP, T' = T + x(1+L), P' = xP
//   attach x on the right: R' = x(1+R), L' = L + xP, T' = T + x(1+R), P' = xP
//   F = (n+1) + T  (n = number of positions 1..n; a_0 = max never enters).
// Subcommands:
//   regular N                 exact optimum of a=(N+1,...,2) (N coefficients), count of optima, optimal sequences
//   table1 Ntot lo hi inst seed   histogram of |V_II| for Ntot coefficients drawn w/o repetition from {lo..hi}
//                                (Ntot counts all coefficients incl. a_0, which is the max and is removed)
//   p4hunt ...               floating-point adversarial search for P4 violations (filter only; exact re-check in node)
use std::env;

fn ck_mul(a: u128, b: u128) -> u128 { a.checked_mul(b).expect("u128 overflow (mul)") }
fn ck_add(a: u128, b: u128) -> u128 { a.checked_add(b).expect("u128 overflow (add)") }

struct Exact { asc: Vec<u128>, best: u128, nbest: u64, reps: Vec<u64>, leaves: u64 }

// DFS over attach decisions for asc[1..]; bit i of `path` = 1 if asc[i] attached on the left
fn dfs(e: &mut Exact, k: usize, p: u128, l: u128, r: u128, t: u128, path: u64) {
    if k == e.asc.len() {
        e.leaves += 1;
        if e.nbest == 0 || t < e.best { e.best = t; e.nbest = 1; e.reps.clear(); e.reps.push(path); }
        else if t == e.best { e.nbest += 1; if e.reps.len() < 16 { e.reps.push(path); } }
        return;
    }
    let x = e.asc[k];
    let xp = ck_mul(x, p);
    // left
    let l2 = ck_mul(x, ck_add(1, l));
    dfs(e, k + 1, xp, l2, ck_add(r, xp), ck_add(t, l2), path | (1u64 << k));
    // right
    let r2 = ck_mul(x, ck_add(1, r));
    dfs(e, k + 1, xp, ck_add(l, xp), r2, ck_add(t, r2), path);
}

fn seq_from_path(asc: &Vec<u128>, path: u64) -> Vec<u128> {
    let mut left = vec![]; let mut right = vec![];
    for i in 1..asc.len() { if path >> i & 1 == 1 { left.push(asc[i]); } else { right.push(asc[i]); } }
    left.reverse();
    let mut s = left; s.push(asc[0]); s.extend(right); s
}

fn regular(nn: usize) {
    // coefficients N+1, N, ..., 2 (N of them); a_0 = N+1; positions hold N, ..., 2  (n = N-1 positions)
    let asc: Vec<u128> = (2..=(nn as u128)).collect();
    let n = asc.len();
    let mut e = Exact { asc: asc.clone(), best: 0, nbest: 0, reps: vec![], leaves: 0 };
    let a0 = asc[0];
    // first element attached alone: P=L=R=T=a0
    dfs(&mut e, 1, a0, a0, a0, a0, 0);
    let opt = ck_add(e.best, (n as u128) + 1);
    print!("N={} n={} leaves={} opt={} nopt={}", nn, n, e.leaves, opt, e.nbest);
    for &pth in e.reps.iter() {
        let s = seq_from_path(&e.asc, pth);
        // rank pattern: for sorted descending c_1 > c_2 > ..., side L if position < pos(min) else R; min = M
        let mpos = s.iter().position(|&v| v == asc[0]).unwrap();
        let mut pat = String::new();
        for v in (2..=(nn as u128)).rev() {
            let p = s.iter().position(|&w| w == v).unwrap();
            pat.push(if p < mpos { 'L' } else if p > mpos { 'R' } else { 'M' });
        }
        print!(" | seq=({},{}) pattern(desc ranks)={}", nn + 1, s.iter().map(|v| v.to_string()).collect::<Vec<_>>().join(","), pat);
    }
    println!();
}

// splitmix64
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 { self.0 = self.0.wrapping_add(0x9E3779B97F4A7C15); let mut z = self.0; z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9); z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB); z ^ (z >> 31) }
    fn below(&mut self, m: u64) -> u64 { self.next() % m } // modulo bias negligible for m <= 100
    fn unif(&mut self) -> f64 { (self.next() >> 11) as f64 / (1u64 << 53) as f64 }
}

// |V_II| for positions `rest` (integers, D = 1).  V_II: V-shaped, 1 < m < n, neither adjacent swap of the minimum
// strictly decreases F.  Swap sign computed from the identity
//   F(swap r,r+1) - F = (a_{r+1} - a_r) * ( sum_{s=1}^{r} P(s..r-1) - sum_{t=r+1}^{n} P(r+2..t) )
// (derived independently from the block-sum form; empty products = 1).  Returns (|V_I|, |V_II|).
fn count_vii(rest_desc: &Vec<u128>) -> (u64, u64) {
    let n = rest_desc.len();
    let mn = rest_desc[n - 1];
    let k = n - 1;
    let mut nvii = 0u64; let mut nvi = 0u64;
    let mut s = vec![0u128; n];
    for mask in 0u64..(1u64 << k) {
        nvi += 1;
        let mut idx = 0;
        for i in 0..k { if mask >> i & 1 == 1 { s[idx] = rest_desc[i]; idx += 1; } }
        let m = idx; // 0-based position of min
        s[idx] = mn; idx += 1;
        for i in (0..k).rev() { if mask >> i & 1 == 0 { s[idx] = rest_desc[i]; idx += 1; } }
        if m == 0 || m == n - 1 { continue; }
        // bracket for swap (r, r+1) with 0-based r: left = sum_{s=0}^{r} P(s..r-1) (empty prod at s=r),
        // right = sum_{t=r+1}^{n-1} P(r+2..t)
        let br = |r: usize| -> (u128, u128) {
            let mut acc: u128 = 0; // sum_{s<=j} P(s..j) over s
            for j in 0..r { acc = ck_mul(s[j], ck_add(acc, 1)); }
            let left = ck_add(acc, 1);
            let mut right: u128 = 1; let mut pr: u128 = 1;
            for t in (r + 2)..n { pr = ck_mul(pr, s[t]); right = ck_add(right, pr); }
            (left, right)
        };
        // swap (m, m+1): a_{m+1} > a_m -> non-improving iff left >= right
        let (l1, r1) = br(m);
        // swap (m-1, m): a_m < a_{m-1} -> non-improving iff left <= right
        let (l2, r2) = br(m - 1);
        if l1 >= r1 && l2 <= r2 { nvii += 1; }
    }
    (nvi, nvii)
}

fn table1(ntot: usize, lo: u64, hi: u64, inst: usize, seed: u64) {
    let mut rng = Rng(seed);
    let pool: Vec<u64> = (lo..=hi).collect();
    let mut hist = vec![0u64; (1usize << (ntot - 3)) + 1];
    let mut nvi_seen = 0;
    for _ in 0..inst {
        // sample ntot distinct values (partial Fisher-Yates)
        let mut p = pool.clone();
        for i in 0..ntot { let j = i + rng.below((p.len() - i) as u64) as usize; p.swap(i, j); }
        let mut v: Vec<u128> = p[..ntot].iter().map(|&x| x as u128).collect();
        v.sort_unstable_by(|a, b| b.cmp(a));
        let rest = v[1..].to_vec();
        let (nvi, nvii) = count_vii(&rest);
        nvi_seen = nvi;
        hist[nvii as usize] += 1;
    }
    print!("table1 Ntot={} pool={}..{} inst={} seed={} |V_I|={} hist:", ntot, lo, hi, inst, seed, nvi_seen);
    for (i, &h) in hist.iter().enumerate() { if h > 0 { print!(" {}:{}", i, h); } }
    println!();
}

// ---------- floating-point P4 adversarial search (filter only) ----------
// For rates a (positions only, a_0 = max implicit), compute min F over V-shapes with the two largest on opposite
// ends (P4-compliant) and with both on the same branch (violating).  Returns (best_ok, best_bad).
fn p4_eval(asc: &Vec<f64>) -> (f64, f64) {
    let n = asc.len();
    let mut best_ok = f64::INFINITY; let mut best_bad = f64::INFINITY;
    // iterative DFS over first n-2 attachments, then the two largest handled explicitly
    fn rec(asc: &Vec<f64>, k: usize, p: f64, l: f64, r: f64, t: f64, ok: &mut f64, bad: &mut f64) {
        let n = asc.len();
        if k == n - 2 {
            let c2 = asc[n - 2]; let c1 = asc[n - 1];
            // all four side combinations for (c2, c1); compliant = opposite sides, violating = same side.
            // (asc[1] is fixed on the left by mirror symmetry, so all four combos are distinct shapes.)
            for s2 in 0..2 { for s1 in 0..2 {
                let (mut pp, mut ll, mut rr, mut tt) = (p, l, r, t);
                for (x, side) in [(c2, s2), (c1, s1)] {
                    let xp = x * pp;
                    if side == 0 { let l2 = x * (1.0 + ll); tt += l2; rr += xp; ll = l2; }
                    else { let r2 = x * (1.0 + rr); tt += r2; ll += xp; rr = r2; }
                    pp = xp;
                }
                if s1 != s2 { if tt < *ok { *ok = tt; } } else { if tt < *bad { *bad = tt; } }
            } }
            return;
        }
        let x = asc[k];
        let xp = x * p;
        let l2 = x * (1.0 + l); rec(asc, k + 1, xp, l2, r + xp, t + l2, ok, bad);
        let r2 = x * (1.0 + r); rec(asc, k + 1, xp, l + xp, r2, t + r2, ok, bad);
    }
    let a0 = asc[0];
    if n == 2 { return (0.0, 0.0); }
    if n - 2 == 1 { // only the min before c2,c1
        rec(asc, 1, a0, a0, a0, a0, &mut best_ok, &mut best_bad);
    } else {
        // fix asc[1] on the left (mirror symmetry of the whole V halves work) -- careful: mirror maps
        // compliant->compliant and violating->violating, so restricting asc[1] to one side is safe.
        let x = asc[1]; let xp = x * a0; let l2 = x * (1.0 + a0);
        rec(asc, 2, xp, l2, a0 + xp, a0 + l2, &mut best_ok, &mut best_bad);
    }
    (best_ok, best_bad)
}

fn p4hunt(seed: u64, iters: usize, nmin: usize, nmax: usize, restarts: usize) {
    let mut rng = Rng(seed);
    let mut global_best = f64::INFINITY;
    for rs in 0..restarts {
        let n = nmin + (rng.below((nmax - nmin + 1) as u64) as usize);
        // random family: mixture of scales
        let mode = rng.below(6);
        let mut a: Vec<f64> = (0..n).map(|_| match mode {
            0 => 1.0 + 0.5 * rng.unif(),
            1 => 1.0 + 3.0 * rng.unif(),
            2 => (rng.unif() * 3.0).exp(),
            3 => 1.0 + 0.05 * rng.unif() + if rng.below(3) == 0 { 1.0 * rng.unif() } else { 0.0 },
            // targeted at the region not covered by the strengthened L1 (min rate near 1, many near-1 rates,
            // a few mid-size rates): u close to 1 and c1 < sum_t u^-t
            4 => if rng.below(2) == 0 { 1.0 + 0.002 * rng.unif() } else { 1.5 + 2.0 * rng.unif() },
            _ => 1.0 + 0.0005 * rng.unif() + (rng.below(n as u64) as f64) * 0.3 * rng.unif(),
        }).collect();
        a.sort_by(|x, y| x.partial_cmp(y).unwrap());
        let gap = |a: &Vec<f64>| -> f64 { let (ok, bad) = p4_eval(a); (bad - ok) / ok };
        let mut g = gap(&a);
        let mut step = 0.3;
        for it in 0..iters {
            let mut b = a.clone();
            let i = rng.below(n as u64) as usize;
            if rng.below(2) == 0 { b[i] = 1.0 + (b[i] - 1.0) * (step * (2.0 * rng.unif() - 1.0)).exp(); }
            else { b[i] = 1.0 + (b[i] - 1.0) + step * (2.0 * rng.unif() - 1.0) * (b[i] - 1.0 + 0.01); }
            if b[i] <= 1.0 + 1e-9 { continue; }
            b.sort_by(|x, y| x.partial_cmp(y).unwrap());
            let mut distinct = true; for j in 1..n { if b[j] - b[j - 1] < 1e-6 { distinct = false; } }
            if !distinct { continue; }
            let gb = gap(&b);
            if gb < g { a = b; g = gb; }
            if it % 200 == 199 { step *= 0.8; if step < 0.01 { step = 0.3; } }
        }
        if g < global_best { global_best = g; }
        let c1 = a[n - 1]; let u = a[0];
        let mut sb = 0.0; let mut q = 1.0; for _ in 0..(n.saturating_sub(3)) { q /= u; sb += q; }
        println!("restart={} n={} mode={} final_gap={:.6e} c1={:.4} n-3>c1={} outside_strengthenedL1={} rates={}", rs, n, mode, g, c1, (n as f64 - 3.0) > c1, c1 < sb,
                 a.iter().map(|x| format!("{:.6}", x)).collect::<Vec<_>>().join(","));
        if g <= 0.0 { println!("CANDIDATE_P4_VIOLATION (float) restart={}", rs); }
    }
    println!("p4hunt done: restarts={} min gap (bad-ok)/ok = {:.6e}", restarts, global_best);
}

fn main() {
    let args: Vec<String> = env::args().collect();
    match args[1].as_str() {
        "regular" => { let a: usize = args[2].parse().unwrap(); let b: usize = args[3].parse().unwrap(); for nn in a..=b { regular(nn); } }
        "viireg" => { let a: usize = args[2].parse().unwrap(); let b: usize = args[3].parse().unwrap();
            for nn in a..=b { let rest: Vec<u128> = (2..=(nn as u128)).rev().collect(); let (vi, vii) = count_vii(&rest); println!("viireg N={} |V_I|={} |V_II|={}", nn, vi, vii); } }
        "viilist" => { let mut v: Vec<u128> = args[2..].iter().map(|x| x.parse().unwrap()).collect(); v.sort_unstable_by(|a, b| b.cmp(a)); let rest = v[1..].to_vec(); let (vi, vii) = count_vii(&rest); println!("viilist |V_I|={} |V_II|={}", vi, vii); }
        "p4eval" => { let mut a: Vec<f64> = args[2..].iter().map(|x| x.parse().unwrap()).collect(); a.sort_by(|x, y| x.partial_cmp(y).unwrap()); let (ok, bad) = p4_eval(&a); println!("p4eval ok={:.17e} bad={:.17e}", ok + a.len() as f64 + 1.0, bad + a.len() as f64 + 1.0); }
        "table1" => table1(args[2].parse().unwrap(), args[3].parse().unwrap(), args[4].parse().unwrap(), args[5].parse().unwrap(), args[6].parse().unwrap()),
        "p4hunt" => p4hunt(args[2].parse().unwrap(), args[3].parse().unwrap(), args[4].parse().unwrap(), args[5].parse().unwrap(), args[6].parse().unwrap()),
        _ => panic!("unknown"),
    }
}
