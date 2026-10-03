# Dispositions of the F07 referee's minor issues (m1–m6)

Referee report: `REFEREE_F07_2026-10-03.md` (verdict NO_GAP, 0 fatal, 0 major, 6 minor). Dispositions recorded by the
orchestrator of run `claude/jolly-faraday-ajtslt`, 2026-10-03, accepting the proposals in
`expert_review/HANDOFF_CHECKLIST.md`. The write-up `manuscript/THEOREM_A_WRITEUP.md` is frozen by
`verification/manifest.sha256` at commit fb14b7b05a5f (gate run 37140337785), so wording fixes to it are deferred to the
post-review revision; none of m1–m6 affects a statement or a proof step.

| issue | content | disposition |
|---|---|---|
| m1 | Lemmas 2–3 and M_Z properties do not state their (weaker) hypotheses r_1 ≥ r_2 ≥ r_3 ≥ 1 | Partly fixed in the write-up (Sec. 1 scope sentence "In Sections 3–8", pointer to Sec. 8A); hypotheses stated explicitly in `manuscript/MANUSCRIPT.md`; remainder deferred to post-review revision (wording only). |
| m2 | C5T text attributes slow landings to "near ties"; actually near v_2 = v_4 or v_1 = v_4 | Wording error in the frozen write-up §8A (observational remark, not a claim); corrected in `manuscript/MANUSCRIPT.md` §6; write-up fix deferred. |
| m3 | §8A step 5: say P_Z is used only as an affine map on H_Z | Wording; deferred. |
| m4 | v_2 = v_3 = v_4 can probably be classified by the same proof (sketch) | Not claimed; listed as future work in `MANUSCRIPT.md` §6 item 5. |
| m5 | v_1 = v_2: x* not isolated at v_1 = v_2 > v_3 = v_4 (exact period-2 points); proof appears to go through for v_3 > v_4 (observed) | Not claimed; listed as future work / observation in `MANUSCRIPT.md` §6 item 5. |
| m6 | Record keeping in F05/F07 | Fixed in this commit: F07 FINDING.md now records the separate referee; F05 note added. |
