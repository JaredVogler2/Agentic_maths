#!/bin/bash
# Build the P03 native tools. Requires a built CaDiCaL (e.g. from sms_setup.sh: $SMS_DIR/cadical).
set -euo pipefail
cd "$(dirname "$0")"
SMS_DIR=${SMS_DIR:-$PWD/sms100}
gcc -O3 -march=native -o bip_obstruct bip_obstruct.c
g++ -O3 -march=native -std=c++17 -I"$SMS_DIR/cadical/src" -o attach_fast attach_fast.cpp "$SMS_DIR/cadical/build/libcadical.a"
echo built bip_obstruct attach_fast
