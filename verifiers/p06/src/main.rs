//! p06_verify: independent exact counter and bijection-certificate checker for P06
//! (Gog/Magog trapezoids).  No external crates.  Documentation: verifiers/P06_VERIFIERS.md.

mod bettinelli;
mod cert;
mod count;
mod defs;
mod enumerate;
mod gen;
mod json;
mod selftest;
mod sha256;

const USAGE: &str = "\
p06_verify -- independent P06 verifier (Rust)

usage:
  p06_verify count [--nmax N] [--enum-nmax E] [--ct-kmax K] [--ct-nmax N2]
      count table #Gog(n,k), #Magog(n,k) for 1 <= k <= n <= N (default N = 14, E = 7, K = 4, N2 = 14)
  p06_verify check CERT.jsonl|- [--convention bettinelli|zeilberger] [--partial]
                   [--reference bettinelli] [--compare OTHER.jsonl [--compare-convention C]]
                   [--max-errors M] [--no-digest]
      check a bijection certificate (default convention: bettinelli); src/p06/gogmagog.py files
      (header line \"format\": \"p06-gogmagog-bijection-v1\") are read directly with --convention zeilberger
  p06_verify selftest [--full]
  p06_verify gen bettinelli N | sorted N K | identity N  [--convention C]
      print a test certificate (bettinelli: Phi_N; sorted: arbitrary FIXTURE; identity: k = 1)
  p06_verify convert --from C1 --to C2 CERT.jsonl|-
  p06_verify normalize CERT.jsonl [--convention C] [--partial]
      print the canonical sorted certificate whose SHA-256 is the map digest

exit codes: 0 accept/pass, 1 reject/fail, 2 malformed input or usage, 3 internal inconsistency
";

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let code = match args.get(1).map(|s| s.as_str()) {
        Some("count") => count::cli(&args[2..]),
        Some("check") => cert::cli(&args[2..]),
        Some("selftest") => selftest::cli(&args[2..]),
        Some("gen") => gen::gen_cli(&args[2..]),
        Some("convert") => gen::convert_cli(&args[2..]),
        Some("normalize") => gen::normalize_cli(&args[2..]),
        Some("-h") | Some("--help") | Some("help") => {
            print!("{}", USAGE);
            0
        }
        _ => {
            eprint!("{}", USAGE);
            2
        }
    };
    std::process::exit(code);
}
