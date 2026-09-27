# P05 finite lemma specification

This document lets a reviewer implement a checker without trusting repository code.

## Object
A certificate is a JSON object with:
- integer n>0;
- classes: a finite list of pairs [a,m] of integers.

Normalize/require each pair to satisfy m>=2 and 1<=a<=m.

For x in {1,...,n}, [a,m] hits x iff (x-a) is divisible by m.

## Generic IRDCS predicate
A certificate is valid iff:
1. all moduli m are pairwise distinct;
2. every x=1,...,n is hit by exactly one class;
3. every class hits at least two x in 1,...,n.

Equivalently for normalized a, condition 3 is a+m<=n.

## Family predicates
P: generic predicate plus m>=3 for every class.
N3: generic predicate plus m mod 3 !=0 for every class.
M3: generic predicate plus m mod 3 =0 for every class.

## Finite Lemma H consumed by the proof
Exactly these files are logical dependencies:
- results/P05/base/N3/n0041.json through n0081.json: 41 N3 certificates.
- results/P05/base/M3/n0109.json through n0326.json: 218 M3 certificates.
- results/P05/base/P/n0017.json through n0108.json: 92 P certificates.
Total: 351.

Files outside those ranges are exploratory/auxiliary and are not dependencies of the Main Theorem.

Frozen identity of H (2026-09-26): the per-file SHA-256 values are listed in
`results/P05/verification/H351_manifest.sha256` (a `sha256sum`-format file whose own SHA-256 is
`9624d6642eb75141b62d075bc7dd7fdcc52de0fd5b04245a263ea579d824ea92`). Equivalently, the SHA-256 of the concatenated
lines `FAM/nNNNN.json:<file sha256>\n` in the order N3 41..81, M3 109..326, P 17..108 is
`f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`. Any valid certificates would prove the theorem;
these identifiers only pin *which* files were checked.

## Independent checker pseudocode
for each required file:
    parse n and classes
    assert filename n == JSON n
    assert all entries are integer pairs
    assert m>=2 and 1<=a<=m
    assert moduli are distinct
    coverage=[0]*(n+1)
    hits=[]
    for (a,m):
        h=0
        for x in range(1,n+1):
            if (x-a)%m==0:
                coverage[x]+=1
                h+=1
        assert h>=2
    assert coverage[1:]==[1]*n
    assert family predicate for the file's directory/range

assert exactly 41+218+92 required files were checked

## Why this proves an infinite theorem
The checker proves only H. The human proof then uses:
- H-N3 plus the mod-2 recursion to prove N3(a) for every a>=41;
- H-M3 plus N3 and the mod-3 recursion to prove M3(n) for every n>=109;
- H-P for 17<=n<=108;
- M3(n) subset P(n).
Therefore P(n) exists for every n>=17.

The finite checker does not need to trust the search algorithm that found the certificates. Search provenance is irrelevant to validity once the explicit covers are present.
