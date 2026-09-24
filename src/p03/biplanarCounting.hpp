#ifndef BIPLANAR_COUNTING_H
#define BIPLANAR_COUNTING_H
// Added for the Agentic_maths P03 project (not part of upstream SMS).
// Necessary conditions for thickness <= 2 on a fully defined graph with n <= 31 vertices:
//   (F1) every vertex set A with |A| >= 3 spans at most 6|A|-12 edges;
//   (F2) for disjoint A, B with |A|+|B| >= 3, the bipartite subgraph between A and B has at most 4(|A|+|B|)-8 edges.
// On violation, throws the violating edge set (all present) as a forbidden subgraph; the resulting clause
// "not all of these edges" is valid because every supergraph violates the same inequality.
#include "useful.h"
#include "graphChecker.hpp"
class BiplanarCountingChecker : public FullyDefinedGraphChecker
{
public:
    long long violations = 0;
    BiplanarCountingChecker() { name = "BiplanarCountingChecker"; }
    void checkProperty(const adjacency_matrix_t &matrix);
};
#endif
