//! Definitions of (n,k) Gog and Magog trapezoids, transcribed from the primary sources.
//!
//! Two index conventions are supported.
//!
//! * `Zeilberger` (Z96 = D. Zeilberger, "Proof of the alternating sign matrix conjecture",
//!   Electron. J. Combin. 3(2) (1996) R13, arXiv:math/9407211, "Act I" and "Act II"):
//!   - Gog  d_{i,j}, 1 <= i <= n, 1 <= j <= min(k, n+1-i)  (n rows; the first k columns of a
//!     monotone triangle whose first row is 1..n);
//!   - Magog c_{i,j}, 1 <= i <= k, 1 <= j <= n+1-i        (k rows).
//! * `Bettinelli` (Bet16 = J. Bettinelli, "A simple explicit bijection between (n,2) Gog and
//!   Magog trapezoids", arXiv:1512.03305, Definitions 1 and 2, written for k = 2 and extended
//!   here to general k in the only way compatible with the dictionary below):
//!   - Gog  g_{i,j}, 1 <= i <= k, 1 <= j <= n+1-i        with g_{i,j} = d_{j,i};
//!   - Magog m_{i,j}, 1 <= i <= k, 1 <= j <= n-k+i        with m_{i,j} = c_{k+1-i,j}.
//!
//! Arrays are row-major `Vec<Vec<i64>>`; row r of the Rust vector is row r+1 of the paper.

pub type Arr = Vec<Vec<i64>>;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Conv {
    Bettinelli,
    Zeilberger,
}

impl Conv {
    pub fn name(self) -> &'static str {
        match self {
            Conv::Bettinelli => "bettinelli",
            Conv::Zeilberger => "zeilberger",
        }
    }
    pub fn parse(s: &str) -> Option<Conv> {
        match s {
            "bettinelli" => Some(Conv::Bettinelli),
            "zeilberger" => Some(Conv::Zeilberger),
            _ => None,
        }
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Side {
    Gog,
    Magog,
}

impl Side {
    pub fn name(self) -> &'static str {
        match self {
            Side::Gog => "gog",
            Side::Magog => "magog",
        }
    }
}

/// Row lengths of the array for the given convention and side.
pub fn shape(conv: Conv, side: Side, n: usize, k: usize) -> Vec<usize> {
    assert!(k >= 1 && k <= n);
    match (conv, side) {
        (Conv::Zeilberger, Side::Gog) => (1..=n).map(|i| k.min(n + 1 - i)).collect(),
        (Conv::Zeilberger, Side::Magog) => (1..=k).map(|i| n + 1 - i).collect(),
        (Conv::Bettinelli, Side::Gog) => (1..=k).map(|i| n + 1 - i).collect(),
        (Conv::Bettinelli, Side::Magog) => (1..=k).map(|i| n - k + i).collect(),
    }
}

pub fn check_shape(conv: Conv, side: Side, n: usize, k: usize, a: &Arr) -> Result<(), String> {
    let sh = shape(conv, side, n, k);
    if a.len() != sh.len() {
        return Err(format!(
            "{} has {} rows; the ({},{}) {} shape in the {} convention has {} rows (row lengths {:?})",
            side.name(),
            a.len(),
            n,
            k,
            side.name(),
            conv.name(),
            sh.len(),
            sh
        ));
    }
    for (r, (row, &len)) in a.iter().zip(sh.iter()).enumerate() {
        if row.len() != len {
            return Err(format!(
                "{} row {} has length {}; the ({},{}) {} shape in the {} convention needs row lengths {:?}",
                side.name(),
                r + 1,
                row.len(),
                n,
                k,
                side.name(),
                conv.name(),
                sh
            ));
        }
    }
    Ok(())
}

/// Full check (shape + defining inequalities) in the given convention.
pub fn validate(conv: Conv, side: Side, n: usize, k: usize, a: &Arr) -> Result<(), String> {
    check_shape(conv, side, n, k, a)?;
    match (conv, side) {
        (Conv::Zeilberger, Side::Gog) => gog_z(n, k, a),
        (Conv::Zeilberger, Side::Magog) => magog_z(n, k, a),
        (Conv::Bettinelli, Side::Gog) => gog_b(n, k, a),
        (Conv::Bettinelli, Side::Magog) => magog_b(n, k, a),
    }
}

/// Z96, Act II: an n x k Gog trapezoid is (d_{i,j}), 1<=i<=n, 1<=j<=min(k,n+1-i), with
/// (i) d_{i,j} < d_{i,j+1}; (ii) d_{i,j} <= d_{i+1,j}; (iii) d_{i,j} >= d_{i+1,j-1};
/// (iv) d_{1,j} = j; (v) d_{i,k} <= i+k-1.
/// Shape is assumed checked. Indices in messages are 1-based as in Z96.
fn gog_z(n: usize, k: usize, d: &Arr) -> Result<(), String> {
    let l = |i: usize| k.min(n + 1 - i); // row length, i 1-based
    let at = |i: usize, j: usize| d[i - 1][j - 1];
    for i in 1..=n {
        for j in 1..=l(i) {
            let v = at(i, j);
            if i == 1 && v != j as i64 {
                return Err(format!("gog (Z96 d): condition (iv) d_{{1,{}}} = {} fails: d_{{1,{}}} = {}", j, j, j, v));
            }
            if j + 1 <= l(i) && !(v < at(i, j + 1)) {
                return Err(format!(
                    "gog (Z96 d): condition (i) d_{{{i},{j}}} < d_{{{i},{}}} fails: {} vs {}",
                    j + 1,
                    v,
                    at(i, j + 1)
                ));
            }
            if i + 1 <= n && j <= l(i + 1) && !(v <= at(i + 1, j)) {
                return Err(format!(
                    "gog (Z96 d): condition (ii) d_{{{i},{j}}} <= d_{{{},{j}}} fails: {} vs {}",
                    i + 1,
                    v,
                    at(i + 1, j)
                ));
            }
            if i + 1 <= n && j >= 2 && j - 1 <= l(i + 1) && !(v >= at(i + 1, j - 1)) {
                return Err(format!(
                    "gog (Z96 d): condition (iii) d_{{{i},{j}}} >= d_{{{},{}}} fails: {} vs {}",
                    i + 1,
                    j - 1,
                    v,
                    at(i + 1, j - 1)
                ));
            }
            if j == k && !(v <= (i + k - 1) as i64) {
                return Err(format!(
                    "gog (Z96 d): condition (v) d_{{{i},{k}}} <= {} fails: d_{{{i},{k}}} = {}",
                    i + k - 1,
                    v
                ));
            }
        }
    }
    Ok(())
}

/// Z96, Act I: an n x k Magog trapezoid is (c_{i,j}), 1<=i<=k, 1<=j<=n-i+1, with
/// (i) 1 <= c_{i,j} <= j; (ii) c_{i,j} >= c_{i+1,j}; (iii) c_{i,j} <= c_{i,j+1}.
fn magog_z(n: usize, k: usize, c: &Arr) -> Result<(), String> {
    let l = |i: usize| n + 1 - i;
    let at = |i: usize, j: usize| c[i - 1][j - 1];
    for i in 1..=k {
        for j in 1..=l(i) {
            let v = at(i, j);
            if !(1 <= v && v <= j as i64) {
                return Err(format!("magog (Z96 c): condition (i) 1 <= c_{{{i},{j}}} <= {j} fails: c_{{{i},{j}}} = {v}"));
            }
            if i + 1 <= k && j <= l(i + 1) && !(v >= at(i + 1, j)) {
                return Err(format!(
                    "magog (Z96 c): condition (ii) c_{{{i},{j}}} >= c_{{{},{j}}} fails: {} vs {}",
                    i + 1,
                    v,
                    at(i + 1, j)
                ));
            }
            if j + 1 <= l(i) && !(v <= at(i, j + 1)) {
                return Err(format!(
                    "magog (Z96 c): condition (iii) c_{{{i},{j}}} <= c_{{{i},{}}} fails: {} vs {}",
                    j + 1,
                    v,
                    at(i, j + 1)
                ));
            }
        }
    }
    Ok(())
}

/// Bet16 Definition 2, generalised to k rows: g_{i,j}, 1<=i<=k, 1<=j<=n+1-i, positive integers with
/// (G1) g_{i,j} <= g_{i,j+1}; (G2) g_{i,j} < g_{i+1,j}; (G3) g_{k,j} < j+k;
/// (G4) g_{i,j+1} <= g_{i+1,j}.  (For k = 2, (G2)+(G3) is Bet16 (ii) and (G4) is Bet16 (iii).)
fn gog_b(n: usize, k: usize, g: &Arr) -> Result<(), String> {
    let l = |i: usize| n + 1 - i;
    let at = |i: usize, j: usize| g[i - 1][j - 1];
    for i in 1..=k {
        for j in 1..=l(i) {
            let v = at(i, j);
            if v < 1 {
                return Err(format!("gog (Bet16 g): entries must be positive: g_{{{i},{j}}} = {v}"));
            }
            if j + 1 <= l(i) && !(v <= at(i, j + 1)) {
                return Err(format!(
                    "gog (Bet16 g): (G1) g_{{{i},{j}}} <= g_{{{i},{}}} fails: {} vs {}",
                    j + 1,
                    v,
                    at(i, j + 1)
                ));
            }
            if i + 1 <= k && j <= l(i + 1) {
                if !(v < at(i + 1, j)) {
                    return Err(format!(
                        "gog (Bet16 g): (G2) g_{{{i},{j}}} < g_{{{},{j}}} fails: {} vs {}",
                        i + 1,
                        v,
                        at(i + 1, j)
                    ));
                }
                if !(at(i, j + 1) <= at(i + 1, j)) {
                    return Err(format!(
                        "gog (Bet16 g): (G4) g_{{{i},{}}} <= g_{{{},{j}}} fails: {} vs {}",
                        j + 1,
                        i + 1,
                        at(i, j + 1),
                        at(i + 1, j)
                    ));
                }
            }
            if i == k && !(v < (j + k) as i64) {
                return Err(format!("gog (Bet16 g): (G3) g_{{{k},{j}}} < {} fails: g_{{{k},{j}}} = {v}", j + k));
            }
        }
    }
    Ok(())
}

/// Bet16 Definition 1, generalised to k rows: m_{i,j}, 1<=i<=k, 1<=j<=n-k+i, positive integers with
/// (M1) m_{i,j} <= m_{i,j+1}; (M2) m_{i,j} <= m_{i+1,j}; (M3) m_{k,j} <= j.
fn magog_b(n: usize, k: usize, m: &Arr) -> Result<(), String> {
    let l = |i: usize| n - k + i;
    let at = |i: usize, j: usize| m[i - 1][j - 1];
    for i in 1..=k {
        for j in 1..=l(i) {
            let v = at(i, j);
            if v < 1 {
                return Err(format!("magog (Bet16 m): entries must be positive: m_{{{i},{j}}} = {v}"));
            }
            if j + 1 <= l(i) && !(v <= at(i, j + 1)) {
                return Err(format!(
                    "magog (Bet16 m): (M1) m_{{{i},{j}}} <= m_{{{i},{}}} fails: {} vs {}",
                    j + 1,
                    v,
                    at(i, j + 1)
                ));
            }
            if i + 1 <= k && !(v <= at(i + 1, j)) {
                return Err(format!(
                    "magog (Bet16 m): (M2) m_{{{i},{j}}} <= m_{{{},{j}}} fails: {} vs {}",
                    i + 1,
                    v,
                    at(i + 1, j)
                ));
            }
            if i == k && !(v <= j as i64) {
                return Err(format!("magog (Bet16 m): (M3) m_{{{k},{j}}} <= {j} fails: m_{{{k},{j}}} = {v}"));
            }
        }
    }
    Ok(())
}

/// Convert an array (shape already checked) from `from` to `to` convention.
pub fn convert(from: Conv, to: Conv, side: Side, n: usize, k: usize, a: &Arr) -> Arr {
    if from == to {
        return a.clone();
    }
    match side {
        // g_{i,j} = d_{j,i}: a transpose, in both directions.
        Side::Gog => {
            let sh = shape(to, side, n, k);
            let mut out: Arr = sh.iter().map(|&len| vec![0; len]).collect();
            for (r, row) in out.iter_mut().enumerate() {
                for (c, x) in row.iter_mut().enumerate() {
                    *x = a[c][r];
                }
            }
            out
        }
        // m_{i,j} = c_{k+1-i,j}: reverse the order of the rows, in both directions.
        Side::Magog => a.iter().rev().cloned().collect(),
    }
}

/// Canonical (Zeilberger) row-major byte encoding; entries must lie in 0..=255.
pub fn encode(a: &Arr) -> Vec<u8> {
    let mut v = Vec::new();
    for row in a {
        for &x in row {
            assert!((0..=255).contains(&x));
            v.push(x as u8);
        }
    }
    v
}

pub fn decode(conv: Conv, side: Side, n: usize, k: usize, bytes: &[u8]) -> Arr {
    let sh = shape(conv, side, n, k);
    let mut out = Vec::with_capacity(sh.len());
    let mut p = 0;
    for len in sh {
        out.push(bytes[p..p + len].iter().map(|&b| b as i64).collect());
        p += len;
    }
    assert_eq!(p, bytes.len());
    out
}

pub fn fmt_arr(a: &Arr) -> String {
    let rows: Vec<String> = a
        .iter()
        .map(|r| format!("[{}]", r.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(",")))
        .collect();
    format!("[{}]", rows.join(","))
}

/// A certificate line (one pair), in the given convention.
pub fn cert_line(conv: Conv, n: usize, k: usize, gog: &Arr, magog: &Arr) -> String {
    format!(
        "{{\"n\":{},\"k\":{},\"convention\":\"{}\",\"gog\":{},\"magog\":{}}}",
        n,
        k,
        conv.name(),
        fmt_arr(gog),
        fmt_arr(magog)
    )
}
