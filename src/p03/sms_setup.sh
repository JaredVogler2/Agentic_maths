#!/bin/bash
# Build SAT Modulo Symmetries (SMS) v1.0.0 (Kirchweger & Szeider), the release with the Earth-Moon encoding and the
# thickness-2 propagator.  Pinned commit 2d5a22a3d3b2fcc6f5eeebdfbdbe2031b53ac55b (2024-12-16).
# Requirements: git, cmake >= 3.12, g++, Boost (program_options, graph): apt-get install libboost-program-options-dev libboost-graph-dev
# Usage: SMS_DIR=/path/to/sms100 bash src/p03/sms_setup.sh ; then export PATH=$SMS_DIR/build/src:$PATH PYTHONPATH=$SMS_DIR
set -euo pipefail
SMS_DIR=${SMS_DIR:-$PWD/sms100}
if [ ! -d "$SMS_DIR" ]; then
  git clone --branch v1.0.0 --depth 1 https://github.com/markirch/sat-modulo-symmetries.git "$SMS_DIR"
fi
cd "$SMS_DIR"
test "$(git rev-parse HEAD)" = 2d5a22a3d3b2fcc6f5eeebdfbdbe2031b53ac55b || echo "WARNING: unexpected SMS commit $(git rev-parse HEAD)"
# upstream bug in v1.0.0: planarity.py calls solveArgs(args) without the forwarding_args parameter
sed -i 's/^b.solveArgs(args)$/b.solveArgs(args, [])/' encodings/planarity.py
(cd cadical && ./configure -fPIC && make -j2)
cmake -B build -S .
cmake --build build -j2
ls -la build/src/smsg build/src/smsd
