//! Naive exhaustive enumeration of (n,k) Gog and Magog trapezoids in Zeilberger's convention.
//!
//! Cells are filled in row-major order.  Every candidate value in 0..=n+1 (a superset of the
//! possible range) is tried, and a candidate is kept only if every defining condition of Z96
//! that involves this cell and already-filled cells holds.  No derived interval is used.

use crate::defs::{shape, Arr, Conv, Side};

fn gog_ok(n: usize, k: usize, d: &Arr, i: usize, j: usize, v: i64) -> bool {
    // 1-based cell (i,j); earlier cells: rows < i, and row i columns < j.
    let l = |r: usize| k.min(n + 1 - r);
    if i == 1 && v != j as i64 {
        return false; // (iv)
    }
    if j >= 2 && !(d[i - 1][j - 2] < v) {
        return false; // (i) with d_{i,j-1}
    }
    if i >= 2 {
        if !(d[i - 2][j - 1] <= v) {
            return false; // (ii) d_{i-1,j} <= d_{i,j}
        }
        if j + 1 <= l(i - 1) && !(d[i - 2][j] >= v) {
            return false; // (iii) d_{i-1,j+1} >= d_{i,j}
        }
    }
    if j == k && !(v <= (i + k - 1) as i64) {
        return false; // (v)
    }
    true
}

fn magog_ok(_n: usize, _k: usize, c: &Arr, i: usize, j: usize, v: i64) -> bool {
    if !(1 <= v && v <= j as i64) {
        return false; // (i)
    }
    if j >= 2 && !(c[i - 1][j - 2] <= v) {
        return false; // (iii) c_{i,j-1} <= c_{i,j}
    }
    if i >= 2 && !(c[i - 2][j - 1] >= v) {
        return false; // (ii) c_{i-1,j} >= c_{i,j}
    }
    true
}

struct En<'a> {
    side: Side,
    n: usize,
    k: usize,
    cells: Vec<(usize, usize)>,
    a: Arr,
    visit: &'a mut dyn FnMut(&Arr),
}

impl<'a> En<'a> {
    fn rec(&mut self, t: usize) {
        if t == self.cells.len() {
            (self.visit)(&self.a);
            return;
        }
        let (i, j) = self.cells[t];
        for v in 0..=(self.n as i64 + 1) {
            let ok = match self.side {
                Side::Gog => gog_ok(self.n, self.k, &self.a, i, j, v),
                Side::Magog => magog_ok(self.n, self.k, &self.a, i, j, v),
            };
            if ok {
                self.a[i - 1][j - 1] = v;
                self.rec(t + 1);
            }
        }
        self.a[i - 1][j - 1] = 0;
    }
}

/// Visit every (n,k) object of the given side, in Zeilberger's convention, in lexicographic
/// row-major order.
pub fn for_each(side: Side, n: usize, k: usize, visit: &mut dyn FnMut(&Arr)) {
    let sh = shape(Conv::Zeilberger, side, n, k);
    let mut cells = Vec::new();
    for (r, &len) in sh.iter().enumerate() {
        for c in 0..len {
            cells.push((r + 1, c + 1));
        }
    }
    let a: Arr = sh.iter().map(|&len| vec![0; len]).collect();
    let mut en = En { side, n, k, cells, a, visit };
    en.rec(0);
}

pub fn count(side: Side, n: usize, k: usize) -> u64 {
    let mut c = 0u64;
    for_each(side, n, k, &mut |_| c += 1);
    c
}

pub fn all(side: Side, n: usize, k: usize) -> Vec<Arr> {
    let mut v = Vec::new();
    for_each(side, n, k, &mut |a| v.push(a.clone()));
    v
}
