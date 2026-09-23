"""P05: exact congruence covers of [1, n] with minimum modulus >= 3.

Problem (research/P04_SOURCE_DOSSIER.md, "Q2"; prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md):
a *cover of length n* is a finite set of congruences x == a_i (mod m_i) with pairwise
distinct moduli m_i >= 2 such that every x in {1..n} satisfies exactly one congruence and
every congruence is satisfied by at least two elements of {1..n}.  P05 asks whether, for
every n >= 17, some cover of length n has minimum modulus >= 3.

Modules:
    families    -- the three families P / N3 / M3 (allowed-modulus predicates) and a
                   definition-level cover checker.
    base_search -- CP-SAT exact-cover search for base certificates (CLI; writes the
                   ledger results/P05/ledger.jsonl and certificates results/P05/base/).
    construct   -- lane lemma, the N3 / M3 recursions, domain closure, build_P(n) (CLI).

See src/p05/README.md.
"""
