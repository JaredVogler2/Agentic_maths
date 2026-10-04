# RED TEAM RT01: recompute ROR, Woolf CI, PRR, r_a, r_ROR, CI overlap and the strict class from raw counts (awk, double precision).
# Input 1: extracted_signals.csv ; input 2: a counts csv (sig_id,pipeline,...,N,drug_total,event_total,a by header name)
BEGIN { FS = "," }
{ sub(/\r$/, "") }
FNR == 1 { for (i = 1; i <= NF; i++) col[FILENAME, $i] = i; next }
FILENAME ~ /extracted/ { id = $1; ap[id] = $col[FILENAME,"a_paper"]; rp[id] = $col[FILENAME,"ror_paper"]; lp[id] = $col[FILENAME,"ror_lo_paper"]; hp[id] = $col[FILENAME,"ror_hi_paper"]; next }
{ id = $col[FILENAME,"sig_id"]; pl = $col[FILENAME,"pipeline"]; N = $col[FILENAME,"N"]; Dt = $col[FILENAME,"drug_total"]; Et = $col[FILENAME,"event_total"]; a = $col[FILENAME,"a"]
  b = Dt - a; c = Et - a; d = N - a - b - c
  if (a == 0 || b == 0 || c == 0 || d == 0) { printf "%s,%s,undefined\n", id, pl; n++; next }
  ror = (a / b) * (d / c); se = sqrt(1/a + 1/b + 1/c + 1/d); lo = exp(log(ror) - 1.96 * se); hi = exp(log(ror) + 1.96 * se)
  ra = a / ap[id]; rr = ror / rp[id]; ov = !(hi < lp[id] || lo > hp[id])
  strict = (ra >= 0.9 && ra <= 1.1 && rr >= 0.8 && rr <= 1.25)
  printf "%s,%s,%d,%.3f,%.2f,%.2f-%.2f,%.3f,%d,%d\n", id, pl, a, ra, ror, lo, hi, rr, ov, strict; n++ }
END { print "rows_checked," n > "/dev/stderr" }
