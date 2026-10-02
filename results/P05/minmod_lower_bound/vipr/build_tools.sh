#!/usr/bin/env bash
# Build the pinned exact-MIP toolchain used by vipr_split.py / run_single.sh into WORKDIR (default ./tools):
#   SoPlex (GMP, MPFR, Boost), SCIP in exact mode (SCIP 11.0.0 development head), and the VIPR tools
#   viprcomp (certificate completion, needs SoPlex + TBB) and viprchk (the checker; needs only GMP).
# Ubuntu packages: libgmp-dev libmpfr-dev libboost-dev libtbb-dev zlib1g-dev cmake g++.
set -euo pipefail
W="${1:-$(pwd)/tools}"; mkdir -p "$W"; cd "$W"
SOPLEX=996f0329ea7b7b8850520cf76a3a9f24767f134c
SCIP=df4f9473681216574e3ad259b829ec5eff601000
VIPR=30f2951d1e90e47afa821bdd1b12b82246656c42
[ -d soplex ] || git clone -q https://github.com/scipopt/soplex.git
[ -d scip ] || git clone -q https://github.com/scipopt/scip.git
[ -d vipr ] || git clone -q https://github.com/scipopt/vipr.git
(cd soplex && git checkout -q $SOPLEX && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release -DGMP=on -DMPFR=on -DBOOST=on .. >/dev/null && make -j4 >/dev/null)
(cd scip && git checkout -q $SCIP && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release -DEXACTSOLVE=on \
   -DSOPLEX_DIR="$W/soplex/build" -DPAPILO=off -DZIMPL=off -DIPOPT=off -DGCG=off -DTPI=none -DREADLINE=off .. >/dev/null \
   && make -j4 scip >/dev/null)
cd vipr && git checkout -q $VIPR && cd code
sed -e 's/#cmakedefine VIPR_HAVE_SOPLEX/#define VIPR_HAVE_SOPLEX/' -e 's/@PROJECT_VERSION_MAJOR@/1/' \
    -e 's/@PROJECT_VERSION_MINOR@/1/' CMakeConfig.hpp.in > CMakeConfig.hpp
g++ -O2 -o viprchk viprchk.cpp -lgmpxx -lgmp
g++ -O2 -std=c++17 -include thread -include tbb/tbb.h -I"$W/soplex/src" -I"$W/soplex/build" -o viprcomp viprcomp.cpp \
    "$W/soplex/build/lib/libsoplex.a" -ltbb -lgmpxx -lgmp -lmpfr -lz -lpthread
echo "export SCIP=$W/scip/build/bin/scip VIPRCOMP=$W/vipr/code/viprcomp VIPRCHK=$W/vipr/code/viprchk"
