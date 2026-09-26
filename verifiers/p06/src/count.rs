//! Exact counters for (n,k) Gog and Magog trapezoids.
//!
//! * `count_gog_dp`   : row-by-row transfer (cell-by-cell profile DP) over Z96 Act II's definition.
//! * `count_magog_dp` : column-by-column transfer (cell-by-cell profile DP) over Z96 Act I's definition.
//! * `count_magog_ct` : Z96 Sublemma 1.1 (MagogTotal) constant-term formula, evaluated exactly with a
//!                      small big-integer type (a genuinely different algorithm, used for k <= 4).
//! * `asm_formula`    : prod_{j=0}^{n-1} (3j+1)!/(n+j)!  (the (n,n) and (n,n-1) values).
//! * `catalan`        : (2n)!/(n!(n+1)!)                 (the (n,1) values).
//!
//! All arithmetic is checked; overflow is reported as an error, never wrapped.

use std::collections::HashMap;
use std::hash::{BuildHasherDefault, Hasher};

#[derive(Default)]
pub struct MixHasher(u64);
impl Hasher for MixHasher {
    fn finish(&self) -> u64 {
        // murmur3 fmix64
        let mut h = self.0;
        h ^= h >> 33;
        h = h.wrapping_mul(0xff51afd7ed558ccd);
        h ^= h >> 33;
        h = h.wrapping_mul(0xc4ceb9fe1a85ec53);
        h ^= h >> 33;
        h
    }
    fn write(&mut self, bytes: &[u8]) {
        for &b in bytes {
            self.0 = (self.0.rotate_left(5) ^ b as u64).wrapping_mul(0x517cc1b727220a95);
        }
    }
    fn write_u128(&mut self, x: u128) {
        self.0 = (self.0.rotate_left(5) ^ (x as u64)).wrapping_mul(0x517cc1b727220a95);
        self.0 = (self.0.rotate_left(5) ^ ((x >> 64) as u64)).wrapping_mul(0x517cc1b727220a95);
    }
}
pub type FastMap<K, V> = HashMap<K, V, BuildHasherDefault<MixHasher>>;

/// Profiles are packed 5 bits per entry into a u128 (so entries <= 31 and length <= 25).
pub const DP_NMAX: usize = 25;

#[inline]
fn get(key: u128, idx: usize) -> u64 {
    ((key >> (5 * idx)) & 31) as u64
}
#[inline]
fn set(key: u128, idx: usize, v: u64) -> u128 {
    debug_assert!(v <= 31);
    (key & !(31u128 << (5 * idx))) | ((v as u128) << (5 * idx))
}
fn pack(v: &[u64]) -> u128 {
    let mut key = 0u128;
    for (i, &x) in v.iter().enumerate() {
        key = set(key, i, x);
    }
    key
}
fn add_into(map: &mut FastMap<u128, u128>, key: u128, cnt: u128) -> Result<(), String> {
    let e = map.entry(key).or_insert(0);
    *e = e.checked_add(cnt).ok_or("128-bit overflow in DP")?;
    Ok(())
}
fn truncate(map: FastMap<u128, u128>, len: usize) -> Result<FastMap<u128, u128>, String> {
    let mask: u128 = if len >= 25 { u128::MAX >> 3 } else { (1u128 << (5 * len)) - 1 };
    let mut out: FastMap<u128, u128> = FastMap::default();
    for (key, cnt) in map {
        add_into(&mut out, key & mask, cnt)?;
    }
    Ok(out)
}
fn total(map: &FastMap<u128, u128>) -> Result<u128, String> {
    let mut t: u128 = 0;
    for &c in map.values() {
        t = t.checked_add(c).ok_or("128-bit overflow in DP total")?;
    }
    Ok(t)
}

fn check_nk(n: usize, k: usize) -> Result<(), String> {
    if !(1 <= k && k <= n && n <= DP_NMAX) {
        return Err(format!("DP needs 1 <= k <= n <= {}, got n={} k={}", DP_NMAX, n, k));
    }
    Ok(())
}

/// Magog (Z96 Act I, c_{i,j}, 1<=i<=k, 1<=j<=n+1-i; 1<=c_{i,j}<=j; columns weakly decreasing
/// downwards; rows weakly increasing).  Transfer column by column, cell by cell.
/// The profile at the start of column j is column j-1 (a virtual column 0 of 1s encodes c >= 1).
/// While column j is being filled, entries 0..i-1 of the profile are already column j and
/// entries i.. are still column j-1.
pub fn count_magog_dp(n: usize, k: usize) -> Result<u128, String> {
    check_nk(n, k)?;
    let mut cur: FastMap<u128, u128> = FastMap::default();
    cur.insert(pack(&vec![1u64; k.min(n)]), 1);
    for j in 1..=n {
        let h = k.min(n + 1 - j); // column j has rows 1..h
        cur = truncate(cur, h)?;
        for i in 0..h {
            let mut next: FastMap<u128, u128> = FastMap::default();
            next.reserve(cur.len() * 2);
            for (&key, &cnt) in cur.iter() {
                let lo = get(key, i); // c_{i+1,j} >= c_{i+1,j-1}  (row weakly increasing)
                let hi = if i == 0 { j as u64 } else { get(key, i - 1) }; // <= j, <= c_{i,j}
                let mut x = lo;
                while x <= hi {
                    add_into(&mut next, set(key, i, x), cnt)?;
                    x += 1;
                }
            }
            cur = next;
        }
    }
    total(&cur)
}

/// Gog (Z96 Act II, d_{i,j}, 1<=i<=n, 1<=j<=min(k,n+1-i)).  Transfer row by row, cell by cell.
/// Row 1 is (1,..,k) by (iv).  While row i+1 is being filled, entries 0..j-1 of the profile are
/// already row i+1 and entries j.. are still row i.
pub fn count_gog_dp(n: usize, k: usize) -> Result<u128, String> {
    check_nk(n, k)?;
    let mut cur: FastMap<u128, u128> = FastMap::default();
    let row1: Vec<u64> = (1..=k as u64).collect();
    cur.insert(pack(&row1), 1);
    for i in 1..n {
        // build row i+1 from row i
        let lprev = k.min(n + 1 - i);
        let l = k.min(n - i);
        for j in 0..l {
            let mut next: FastMap<u128, u128> = FastMap::default();
            next.reserve(cur.len() * 2);
            for (&key, &cnt) in cur.iter() {
                let mut lo = get(key, j); // (ii) d_{i,j} <= d_{i+1,j}
                if j > 0 {
                    lo = lo.max(get(key, j - 1) + 1); // (i) d_{i+1,j-1} < d_{i+1,j}
                }
                let hi = if j + 1 < lprev {
                    get(key, j + 1) // (iii) d_{i+1,j} <= d_{i,j+1}
                } else {
                    // only reachable for column k (l == lprev == k): (v) d_{i+1,k} <= i+k
                    debug_assert!(j + 1 == k);
                    (i + k) as u64
                };
                let mut x = lo;
                while x <= hi {
                    add_into(&mut next, set(key, j, x), cnt)?;
                    x += 1;
                }
            }
            cur = next;
        }
        cur = truncate(cur, l)?;
    }
    total(&cur)
}

// ---------------------------------------------------------------------------------------------
// Minimal unsigned big integer (little-endian u64 limbs): add, sub, mul by u64, compare, decimal.

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct BigU(Vec<u64>);

impl BigU {
    pub fn zero() -> Self {
        BigU(vec![])
    }
    pub fn from_u128(x: u128) -> Self {
        let mut v = vec![x as u64, (x >> 64) as u64];
        while v.last() == Some(&0) {
            v.pop();
        }
        BigU(v)
    }
    pub fn is_zero(&self) -> bool {
        self.0.is_empty()
    }
    pub fn add(&mut self, o: &BigU) {
        let mut carry = 0u128;
        let n = self.0.len().max(o.0.len());
        self.0.resize(n, 0);
        for i in 0..n {
            let s = self.0[i] as u128 + *o.0.get(i).unwrap_or(&0) as u128 + carry;
            self.0[i] = s as u64;
            carry = s >> 64;
        }
        if carry > 0 {
            self.0.push(carry as u64);
        }
    }
    pub fn mul_small(&self, m: u64) -> BigU {
        if m == 0 {
            return BigU::zero();
        }
        let mut out = Vec::with_capacity(self.0.len() + 1);
        let mut carry = 0u128;
        for &l in &self.0 {
            let p = l as u128 * m as u128 + carry;
            out.push(p as u64);
            carry = p >> 64;
        }
        if carry > 0 {
            out.push(carry as u64);
        }
        BigU(out)
    }
    pub fn cmp(&self, o: &BigU) -> std::cmp::Ordering {
        if self.0.len() != o.0.len() {
            return self.0.len().cmp(&o.0.len());
        }
        for i in (0..self.0.len()).rev() {
            if self.0[i] != o.0[i] {
                return self.0[i].cmp(&o.0[i]);
            }
        }
        std::cmp::Ordering::Equal
    }
    /// self - o, requires self >= o.
    pub fn sub(&self, o: &BigU) -> Option<BigU> {
        if self.cmp(o) == std::cmp::Ordering::Less {
            return None;
        }
        let mut out = self.0.clone();
        let mut borrow = 0i128;
        for i in 0..out.len() {
            let d = out[i] as i128 - *o.0.get(i).unwrap_or(&0) as i128 - borrow;
            if d < 0 {
                out[i] = (d + (1i128 << 64)) as u64;
                borrow = 1;
            } else {
                out[i] = d as u64;
                borrow = 0;
            }
        }
        while out.last() == Some(&0) {
            out.pop();
        }
        Some(BigU(out))
    }
    pub fn to_u128(&self) -> Option<u128> {
        match self.0.len() {
            0 => Some(0),
            1 => Some(self.0[0] as u128),
            2 => Some(self.0[0] as u128 | ((self.0[1] as u128) << 64)),
            _ => None,
        }
    }
    pub fn to_dec(&self) -> String {
        if self.is_zero() {
            return "0".into();
        }
        let mut limbs = self.0.clone();
        let mut parts: Vec<u64> = Vec::new();
        const BASE: u128 = 10_000_000_000_000_000_000; // 1e19
        while !limbs.is_empty() {
            let mut rem = 0u128;
            for i in (0..limbs.len()).rev() {
                let cur = (rem << 64) | limbs[i] as u128;
                limbs[i] = (cur / BASE) as u64;
                rem = cur % BASE;
            }
            parts.push(rem as u64);
            while limbs.last() == Some(&0) {
                limbs.pop();
            }
        }
        let mut s = parts.last().unwrap().to_string();
        for p in parts.iter().rev().skip(1) {
            s.push_str(&format!("{:019}", p));
        }
        s
    }
}

// ---------------------------------------------------------------------------------------------
// Z96 Sublemma 1.1 (MagogTotal):
//   b_k(n) = CT_{x_1..x_k} Delta_k(x) / ( prod_i x_i^{n+k-i-1} (1-x_i)^{n+k+1} prod_{i<j} (1 - x_i x_j) ),
//   Delta_k(x) = prod_i (1-2x_i) prod_{i<j} (x_j-x_i)(x_j+x_i-1)       (Z96 uses xbar := 1-x).
// CT is taken with (1-x)^{-1} and (1-x_i x_j)^{-1} expanded as power series, so
//   b_k(n) = [x^E] Delta_k(x) * prod_i (1-x_i)^{-B} * prod_{i<j} (1-x_i x_j)^{-1},
//   E_i = n+k-i-1, B = n+k+1.

type Poly = HashMap<Vec<u32>, i64>;

fn poly_mul(a: &Poly, b: &Poly) -> Result<Poly, String> {
    let mut out: Poly = HashMap::new();
    for (ea, &ca) in a {
        for (eb, &cb) in b {
            let e: Vec<u32> = ea.iter().zip(eb.iter()).map(|(x, y)| x + y).collect();
            let c = ca.checked_mul(cb).ok_or("poly overflow")?;
            let slot = out.entry(e).or_insert(0);
            *slot = slot.checked_add(c).ok_or("poly overflow")?;
        }
    }
    out.retain(|_, c| *c != 0);
    Ok(out)
}

fn delta_poly(k: usize) -> Result<Poly, String> {
    let mono = |pairs: &[(usize, u32)], c: i64| -> (Vec<u32>, i64) {
        let mut e = vec![0u32; k];
        for &(i, p) in pairs {
            e[i] += p;
        }
        (e, c)
    };
    let mut p: Poly = HashMap::new();
    p.insert(vec![0u32; k], 1);
    for i in 0..k {
        let f: Poly = [mono(&[], 1), mono(&[(i, 1)], -2)].into_iter().collect();
        p = poly_mul(&p, &f)?;
    }
    for i in 0..k {
        for j in i + 1..k {
            let f1: Poly = [mono(&[(j, 1)], 1), mono(&[(i, 1)], -1)].into_iter().collect();
            let f2: Poly = [mono(&[(j, 1)], 1), mono(&[(i, 1)], 1), mono(&[], -1)].into_iter().collect();
            p = poly_mul(&p, &f1)?;
            p = poly_mul(&p, &f2)?;
        }
    }
    Ok(p)
}

fn binom_table(max: usize) -> Vec<Vec<u128>> {
    let mut t = vec![vec![0u128; max + 1]; max + 1];
    for a in 0..=max {
        t[a][0] = 1;
        for b in 1..=a {
            t[a][b] = t[a - 1][b - 1].checked_add(t[a - 1][b]).expect("binomial overflow");
        }
    }
    t
}

struct SeriesCoeff {
    k: usize,
    b: usize,
    pairs: Vec<(usize, usize)>,
    binom: Vec<Vec<u128>>,
    memo: HashMap<(usize, Vec<u32>), BigU>,
}

impl SeriesCoeff {
    /// [x^beta] prod_i (1-x_i)^{-B} * prod_{pairs p >= idx} (1 - x_i x_j)^{-1}
    fn coeff(&mut self, idx: usize, beta: Vec<u32>) -> BigU {
        if idx == self.pairs.len() {
            let mut r = BigU::from_u128(1);
            for i in 0..self.k {
                let a = beta[i] as usize + self.b - 1;
                let c = self.binom[a][self.b - 1];
                let c64 = u64::try_from(c).expect("binomial exceeds u64");
                r = r.mul_small(c64);
            }
            return r;
        }
        if let Some(v) = self.memo.get(&(idx, beta.clone())) {
            return v.clone();
        }
        let (i, j) = self.pairs[idx];
        let mut acc = BigU::zero();
        let mut bb = beta.clone();
        loop {
            let v = self.coeff(idx + 1, bb.clone());
            acc.add(&v);
            if bb[i] == 0 || bb[j] == 0 {
                break;
            }
            bb[i] -= 1;
            bb[j] -= 1;
        }
        self.memo.insert((idx, beta), acc.clone());
        acc
    }
}

pub fn count_magog_ct(n: usize, k: usize) -> Result<BigU, String> {
    if !(1 <= k && k <= n) {
        return Err("need 1 <= k <= n".into());
    }
    let delta = delta_poly(k)?;
    let e: Vec<u32> = (1..=k).map(|i| (n + k - i - 1) as u32).collect();
    let b = n + k + 1;
    let maxa = *e.iter().max().unwrap() as usize + b;
    let mut sc = SeriesCoeff {
        k,
        b,
        pairs: (0..k).flat_map(|i| (i + 1..k).map(move |j| (i, j))).collect(),
        binom: binom_table(maxa + 1),
        memo: HashMap::new(),
    };
    let mut pos = BigU::zero();
    let mut neg = BigU::zero();
    let mut monos: Vec<(&Vec<u32>, &i64)> = delta.iter().collect();
    monos.sort();
    for (alpha, &c) in monos {
        if alpha.iter().zip(e.iter()).any(|(a, ei)| a > ei) {
            continue;
        }
        let beta: Vec<u32> = alpha.iter().zip(e.iter()).map(|(a, ei)| ei - a).collect();
        let s = sc.coeff(0, beta);
        let term = s.mul_small(c.unsigned_abs());
        if c > 0 {
            pos.add(&term);
        } else {
            neg.add(&term);
        }
    }
    pos.sub(&neg).ok_or_else(|| "constant term came out negative".to_string())
}

// ---------------------------------------------------------------------------------------------
// Closed formulas via prime factorisations (Legendre), checked u128.

fn primes_upto(m: usize) -> Vec<usize> {
    (2..=m).filter(|&p| (2..p).take_while(|d| d * d <= p).all(|d| p % d != 0)).collect()
}
fn legendre(n: usize, p: usize) -> i64 {
    let mut e = 0i64;
    let mut q = p;
    while q <= n {
        e += (n / q) as i64;
        match q.checked_mul(p) {
            Some(x) => q = x,
            None => break,
        }
    }
    e
}
fn from_exponents(ex: &[(usize, i64)]) -> Option<u128> {
    let mut r: u128 = 1;
    for &(p, e) in ex {
        if e < 0 {
            return None; // not an integer: would be a bug
        }
        for _ in 0..e {
            r = r.checked_mul(p as u128)?;
        }
    }
    Some(r)
}

/// A_n = prod_{j=0}^{n-1} (3j+1)! / (n+j)!   (None on overflow).
pub fn asm_formula(n: usize) -> Option<u128> {
    let ps = primes_upto(3 * n + 1);
    let ex: Vec<(usize, i64)> = ps
        .iter()
        .map(|&p| (p, (0..n).map(|j| legendre(3 * j + 1, p) - legendre(n + j, p)).sum()))
        .collect();
    from_exponents(&ex)
}

/// C_n = (2n)! / (n! (n+1)!)
pub fn catalan(n: usize) -> Option<u128> {
    let ps = primes_upto(2 * n + 1);
    let ex: Vec<(usize, i64)> =
        ps.iter().map(|&p| (p, legendre(2 * n, p) - legendre(n, p) - legendre(n + 1, p))).collect();
    from_exponents(&ex)
}

/// OEIS A006947 "Two-rowed truncated monotone triangles", offset 1: a(m) = #(m+1, 2).
pub const A006947: [u128; 20] = [
    2,
    7,
    35,
    219,
    1594,
    12935,
    113945,
    1070324,
    10586856,
    109259633,
    1168384157,
    12877168147,
    145656436074,
    1685157199175,
    19886174611045,
    238819338399054,
    2913166800256664,
    36036122671902718,
    451429953643336590,
    5720172601392931006,
];

/// OEIS A005130 (Robbins numbers), a(0..17).
pub const A005130: [u128; 18] = [
    1,
    1,
    2,
    7,
    42,
    429,
    7436,
    218348,
    10850216,
    911835460,
    129534272700,
    31095744852375,
    12611311859677500,
    8639383518297652500,
    9995541355448167482000,
    19529076234661277104897200,
    64427185703425689356896743840,
    358869201916137601447486156417296,
];

// ---------------------------------------------------------------------------------------------

pub fn cli(args: &[String]) -> i32 {
    let mut nmax = 14usize;
    let mut enum_nmax = 7usize;
    let mut ct_kmax = 4usize;
    let mut ct_nmax = 14usize;
    let mut i = 0;
    let num = |s: Option<&String>| -> usize {
        s.and_then(|x| x.parse().ok()).unwrap_or_else(|| {
            eprintln!("count: bad numeric argument");
            std::process::exit(2)
        })
    };
    while i < args.len() {
        match args[i].as_str() {
            "--nmax" => {
                nmax = num(args.get(i + 1));
                i += 2
            }
            "--enum-nmax" => {
                enum_nmax = num(args.get(i + 1));
                i += 2
            }
            "--ct-kmax" => {
                ct_kmax = num(args.get(i + 1));
                i += 2
            }
            "--ct-nmax" => {
                ct_nmax = num(args.get(i + 1));
                i += 2
            }
            a => {
                eprintln!("count: unknown argument {}", a);
                return 2;
            }
        }
    }
    if nmax < 1 || nmax > DP_NMAX {
        eprintln!("count: --nmax must be in 1..={}", DP_NMAX);
        return 2;
    }
    let t0 = std::time::Instant::now();
    println!("# P06 count table, verifiers/p06 (Rust). Conventions: Z96 = Zeilberger 1996, arXiv:math/9407211.");
    println!("# G  = #Gog(n,k)   by row-transfer DP over Z96 Act II (i)-(v)");
    println!("# M  = #Magog(n,k) by column-transfer DP over Z96 Act I (i)-(iii)");
    println!("# E  = naive enumeration of both families from the definitions (n <= {})", enum_nmax);
    println!("# CT = Z96 Sublemma 1.1 (MagogTotal) constant term (k <= {}, n <= {})", ct_kmax, ct_nmax);
    println!("# F  = closed formula / OEIS: k=1 Catalan (A000108); k>=n-1 ASM product (A005130); k=2 A006947");
    println!("# columns: n k G M G==M E CT F");
    let mut ok_all = true;
    let mut table: Vec<Vec<Option<u128>>> = vec![vec![None; nmax + 1]; nmax + 1];
    for n in 1..=nmax {
        for k in 1..=n {
            let g = count_gog_dp(n, k);
            let m = count_magog_dp(n, k);
            let (gs, ms) = (
                g.as_ref().map(|x| x.to_string()).unwrap_or_else(|e| format!("ERR({})", e)),
                m.as_ref().map(|x| x.to_string()).unwrap_or_else(|e| format!("ERR({})", e)),
            );
            let eq = match (&g, &m) {
                (Ok(a), Ok(b)) => {
                    if a == b {
                        "yes"
                    } else {
                        ok_all = false;
                        "NO"
                    }
                }
                _ => "n/a",
            };
            let e = if n <= enum_nmax {
                let eg = crate::enumerate::count(crate::defs::Side::Gog, n, k);
                let em = crate::enumerate::count(crate::defs::Side::Magog, n, k);
                let good = g.as_ref().ok() == Some(&(eg as u128)) && m.as_ref().ok() == Some(&(em as u128));
                if !good {
                    ok_all = false;
                }
                if good { "ok".to_string() } else { format!("MISMATCH(G={},M={})", eg, em) }
            } else {
                "-".to_string()
            };
            let ct = if k <= ct_kmax && n <= ct_nmax {
                match count_magog_ct(n, k) {
                    Ok(v) => {
                        let good = m.as_ref().ok().map(|&x| BigU::from_u128(x)) == Some(v.clone());
                        if !good {
                            ok_all = false;
                        }
                        if good { "ok".to_string() } else { format!("MISMATCH({})", v.to_dec()) }
                    }
                    Err(er) => format!("ERR({})", er),
                }
            } else {
                "-".to_string()
            };
            let mut fs: Vec<&str> = Vec::new();
            let mut fbad = false;
            let mut chk = |ok: bool, name: &'static str| {
                if ok {
                    fs.push(name)
                } else {
                    fbad = true
                }
            };
            if k == 1 {
                chk(catalan(n).is_some() && g.as_ref().ok() == catalan(n).as_ref(), "Catalan");
            }
            if k + 1 >= n {
                if let Some(a) = asm_formula(n) {
                    chk(g.as_ref().ok() == Some(&a), "ASM");
                }
                if n < A005130.len() {
                    chk(g.as_ref().ok() == Some(&A005130[n]), "A005130");
                }
            }
            if k == 2 && n >= 2 && n - 1 <= A006947.len() {
                chk(g.as_ref().ok() == Some(&A006947[n - 2]), "A006947");
            }
            if fbad {
                ok_all = false;
            }
            let f = if fbad {
                "MISMATCH".to_string()
            } else if fs.is_empty() {
                "-".to_string()
            } else {
                fs.join("+")
            };
            println!("{} {} {} {} {} {} {} {}", n, k, gs, ms, eq, e, ct, f);
            if let (Ok(a), Ok(b)) = (&g, &m) {
                if a == b {
                    table[n][k] = Some(*a);
                }
            }
        }
    }
    println!();
    println!("# #Gog(n,k) = #Magog(n,k), rows n, columns k:");
    for n in 1..=nmax {
        let row: Vec<String> =
            (1..=n).map(|k| table[n][k].map(|x| x.to_string()).unwrap_or_else(|| "?".into())).collect();
        println!("n={:>2}: {}", n, row.join(" "));
    }
    println!();
    println!("# wall time {:.2} s", t0.elapsed().as_secs_f64());
    if ok_all {
        println!("RESULT: all computed cross-checks agree");
        0
    } else {
        println!("RESULT: DISAGREEMENT (see rows marked NO / MISMATCH)");
        1
    }
}
