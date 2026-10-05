# F04 — upstream NIST audit
NIST's current Circuit Complexity page explicitly states M(8n)<=26M(n)+147n-40 and that it does not know whether a leading coefficient 25 exists. The public Circuits SLP tree contains concrete polynomial-multiplication circuits but does not expose an obvious named 8-way recursive factor-matrix certificate via filename search.

Consequence: the open target is confirmed live, but rank-26 reproduction should be reconstructed from the 2018/2019 paper's recurrence representation or search code rather than inferred from a flat n=8/16 SLP, because a flat GF(2) circuit is not automatically a ring-valid 8-way recursive bilinear decomposition.

Status remains active. Next artifact acquisition: recurrence matrices/search implementation from the paper/supplement; then exact tensor identity and ring-validity checks.