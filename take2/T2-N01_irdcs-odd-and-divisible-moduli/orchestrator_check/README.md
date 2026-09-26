# T2-N01: orchestrator's independent certificate check

The take2 orchestrator ran this check on 2026-09-26 at about 12:15 UTC, at branch commit `f3772b8`.
`verify_n01.py` is new code written from the IRDCS definition. It imports nothing from the repository and nothing
from the T2-N01 agent's tools. For each certificate it checks:
* the moduli are pairwise distinct and >= 2;
* every modulus satisfies the family predicate (odd, or divisible by 4);
* each class is normalised (1 <= a <= m) and has >= 2 points in [1, n];
* the classes partition [1, n] exactly.

Result (`verify_n01_2026-09-26T1215Z.log`): every certificate present at that time is accepted.
* Odd IRDCS:
  * `certs/emanuel/`: Emanuel's published examples, n = 83, 84, 90..101;
  * `certs/odd/`: new lengths, **n = 102..106**.
* Every modulus divisible by 4:
  * `certs/div4/`: n = 320 and 344;
  * `certs/div4_ext/`: n = 314..319, 321..323, 341..343, 345..349;
  * `certs/mo344/`: the MathOverflow length-344 example.

So the smallest known length of an IRDCS with every modulus divisible by 4 is now **314**, against 344 on MathOverflow
462981 (checked 2026-09-26). Minimality is not claimed. Label: `VERIFIED_FINITE_RESULT` (two independent checkers:
the agent's and this one, plus the repository's `p05_verify.py`). Novelty: `POTENTIALLY_NOVEL`.
