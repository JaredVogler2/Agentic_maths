#!/bin/sh
# Fetch the authors' public data (no licence file in the repo, so it is not copied into this repository).
set -e
mkdir -p /tmp/l075 && cd /tmp/l075
[ -d ternary_triangulated_disc_packings ] || git clone -q https://github.com/tooticki/ternary_triangulated_disc_packings
( cd ternary_triangulated_disc_packings && echo "repo HEAD: $(git rev-parse HEAD) (expected 9c0e724979cb38e3eeabf5cff97553acca9ae285)" )
[ -f lower_bound.sage ] || curl -sSL -o lower_bound.sage https://arxiv.org/src/2107.14079v3/anc/lower_bound.sage
sha256sum ternary_triangulated_disc_packings/c/input/cases.csv lower_bound.sage
# expected: 90c7514de319a3f6c37d750e43b7d0eee32c1ef5ede6aa8b7d916c7b3e71820b cases.csv; d6c88c3ee151fa9aadd402f2b103e67b9d9e422b8bb10c1f3889088b86bd56f7 lower_bound.sage
