# Theorem M extension experiment

Start from repository commit 353305b. The new family statements and proof are in
`../../findings/F02_additional-length-families/FINDING.md`.

Standard-library checks (no solver required):

```sh
python check_plan.py
python verify_extension.py
```

These scripts read the archived `extension_K*.json` plans. `plan_checks.json` and `verification.json`
are the recorded outputs. `verify_extension.py` also checks the unchanged original K=45 generator.
The repository P05 verifier was separately run on t=5,7,11,13,97 for each new family in fast mode;
the full reconstruction checker provides a separate implementation. Sample certificates use [first,modulus].

Optional discovery rerun: install OR-Tools, then `python search_extension.py`.
The finite positive witnesses and all checks are deterministic; four-worker discovery search timings and outcomes
need not be. Reruns use different filenames so that the original evidence is preserved.
The two original search batches ran concurrently for part of their duration. Timeouts are not nonexistence proofs.

Provenance: coarse_model.py is a restricted adaptation of the repository coarse6.py,
excluding gr absorbers and singleton runs and enforcing a requested minimum coarse difference.
explicit_general.py and explicit_k45.py are copies of the existing generator, unchanged in substance.
check_plan.py and verify_extension.py were written in this Codex work block.
