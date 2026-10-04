# PS-L113 — 8-way binary polynomial multiplication with fewer than 26 recursive multiplications

NIST's Circuit Complexity project publicly lists this as open: for an 8-block Karatsuba-type split, is there a recursion using fewer than 26 binary polynomial multiplications?

## Exact formulation
Multiplication of two length-8 coefficient vectors is the bilinear convolution tensor with 15 outputs. Seek a bilinear algorithm of rank <=25 over the intended coefficient algebra/ring setting sufficient for the recursive formula. Any candidate decomposition must be checked symbolically coefficient-by-coefficient.

## Research program
F01 reproduce a published/known 26-product decomposition and exact checker.
F02 quotient trivial GL/swap/reversal symmetries and measure orbit redundancy.
F03 rank-25 search using alternating finite-field search, SAT/SMT on sparse linear forms, and CP-SAT support synthesis.
F04 exact symbolic verifier over formal variables; reject field-specific decompositions that do not lift to the required ring setting.
F05 if construction search fails, certify lower bounds for preregistered restricted classes (bounded support/symmetric forms).

A rank-25 construction would directly answer the NIST open question. A restricted impossibility result is only a partial publication.
