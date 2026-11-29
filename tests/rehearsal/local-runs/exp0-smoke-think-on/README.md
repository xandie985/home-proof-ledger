# Experiment exp0-smoke-think-on

Smoke test of the runner before any Skill fixes. Request 1 only (build, two 12-file runs), thinking **on**, Qwen3.8-27B UD-Q4_K_XL on a llama-server started for this test on the Mac (port 8089, 64k context), under heavy swap.

Purpose: check the runner works end to end and get a first look at accuracy and speed. The score counts all 22 checks, but only the stage-1 checks can pass because requests 2 to 5 were not run; the stage-1 ledger matches a batch-1 reference except two link bases (`user-confirmed` where `model-exact` was expected), which led to the rule fix applied before exp1. The Skill as it was before those fixes, which is the first complete version, is `v00-f743a6e854f6`.

Findings: request 1 ledger matched the reference except two link bases; 24/24 checksums exact; 4h36m under heavy swap.

## Runs

| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |
|---|---|---|---|---|---|---|---|---|---|---|
| exp0-smoke-think-on | [r0_mac-8089_think-on_20261123-0405](r0_mac-8089_think-on_20261123-0405/README.md) | Qwen3.8-27B-UD-Q4_K_XL.gguf | mac-8089 | on | v00 | 1 | 10/22 | 0/24 | 4h36m | 2026-11-23 04:05 |
