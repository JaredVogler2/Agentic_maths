//! Bettinelli's (n,2) bijection (arXiv:1512.03305, Sections 3 and 4), transcribed in his own
//! coordinates, n >= 3.  Used as a known-good bijection for tests and as the `--reference
//! bettinelli` rule of the certificate checker.
//!
//! Magog M = (m_{1,1..n-1}; m_{2,1..n}),  Gog G = (g_{1,1..n}; g_{2,1..n-1}).
//! Erratum applied: the third case of Psi_n is printed "k = n-1 and m_{1,n} = m_{2,n-1}"; it must
//! read "k = n-1 and g_{1,n} = g_{2,n-1}" (the complement of the second case; g_{1,n} <= g_{2,n-1}
//! always holds by Definition 2 (iii)).

use crate::defs::Arr;

/// Phi_n : Magog -> Gog.  Returns (gog, case).
pub fn phi(n: usize, m: &Arr) -> (Arr, u8) {
    assert!(n >= 3 && m.len() == 2 && m[0].len() == n - 1 && m[1].len() == n);
    let m1 = |j: usize| m[0][j - 1];
    let m2 = |j: usize| m[1][j - 1];
    let mut g1 = vec![0i64; n + 1]; // 1-based, index 0 unused
    let mut g2 = vec![0i64; n];
    // a bug is j in {1..n-2} with m_{1,j+1} > m_{2,j} + 1
    let bug = (1..=n - 2).find(|&j| m1(j + 1) > m2(j) + 1);
    let case;
    if let Some(k) = bug {
        case = 1;
        for j in 1..=k - 1 {
            g2[j] = m2(j) + 1;
        }
        for j in k..=n - 1 {
            g2[j] = m2(j + 1);
        }
        for j in 1..=k {
            g1[j] = m1(j);
        }
        g1[k + 1] = m2(k);
        for j in k + 2..=n {
            g1[j] = m1(j - 1) - 2;
        }
    } else if m2(n - 1) < m2(n) {
        case = 2;
        for j in 1..=n - 2 {
            g2[j] = m2(j) + 1;
        }
        g2[n - 1] = m2(n);
        for j in 1..=n - 1 {
            g1[j] = m1(j);
        }
        g1[n] = m2(n - 1);
    } else {
        case = 3;
        for j in 1..=n - 1 {
            g2[j] = m2(j) + 1;
        }
        for j in 1..=n - 1 {
            g1[j] = m1(j);
        }
        g1[n] = m2(n) + 1;
    }
    (vec![g1[1..].to_vec(), g2[1..].to_vec()], case)
}

/// Psi_n : Gog -> Magog.  Returns (magog, case).
pub fn psi(n: usize, g: &Arr) -> (Arr, u8) {
    assert!(n >= 3 && g.len() == 2 && g[0].len() == n && g[1].len() == n - 1);
    let g1 = |j: usize| g[0][j - 1];
    let g2 = |j: usize| g[1][j - 1];
    let mut m1 = vec![0i64; n]; // 1..n-1
    let mut m2 = vec![0i64; n + 1]; // 1..n
    // k := max{ j in {2..n-1} : g_{2,j-1} <= g_{1,j+1} + 1 }  (well defined: j = 2 qualifies)
    let k = (2..=n - 1).rev().find(|&j| g2(j - 1) <= g1(j + 1) + 1).expect("Psi_n: k undefined");
    let case;
    if k <= n - 2 {
        case = 1;
        for j in 1..=k - 1 {
            m2[j] = g2(j) - 1;
        }
        m2[k] = g1(k + 1);
        for j in k + 1..=n {
            m2[j] = g2(j - 1);
        }
        for j in 1..=k {
            m1[j] = g1(j);
        }
        for j in k + 1..=n - 1 {
            m1[j] = g1(j + 1) + 2;
        }
    } else if g1(n) < g2(n - 1) {
        case = 2;
        for j in 1..=n - 2 {
            m2[j] = g2(j) - 1;
        }
        m2[n - 1] = g1(n);
        m2[n] = g2(n - 1);
        for j in 1..=n - 1 {
            m1[j] = g1(j);
        }
    } else {
        case = 3;
        for j in 1..=n - 1 {
            m2[j] = g2(j) - 1;
        }
        m2[n] = g1(n) - 1;
        for j in 1..=n - 1 {
            m1[j] = g1(j);
        }
    }
    (vec![m1[1..].to_vec(), m2[1..].to_vec()], case)
}
