#!/bin/bash
# mutant: perturbs every third input's weights (w+1) before calling the real DP
read N p UB; mapfile -t L
{ echo "$N $p $UB"; for x in "${L[@]}"; do set -- $x; echo "$1 $2 $(($3+1))"; done; } | /tmp/claude-0/-home-user/a6f0bc35-c729-5b7e-ad0d-1c64cb6366bf/scratchpad/their_dp3
