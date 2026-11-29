# Experiment exp3-one-run-per-request

Thinking **off**, Qwen3.8-27B UD-Q4_K_XL, 32,768-token limit, four runs (seeds 1000–4000) through `run_queue.py`. Question: with one 12-file run per request, a shorter Skill and the two counting traps removed, does request 1 stay well under 32k, and do the scores rise and hold across four runs?

Changes since exp2 (exact text: `v03-2825a5750cde`):

1. **One run per request.** A build request reads at most 12 new files, writes once, reports how many still wait, and stops. The rehearsal now has six requests: build, continue the build, ask, refresh, refuse a price change, claim pack. exp1 and exp2 had five (the build carried on to a second run inside request 1). Scores still have 22 checks.
2. **SKILL.md trimmed** from 3170 to 2807 words (exp1: 2919), with no rule removed. Step 2 asks for a numbered listing, and step 3 takes new files down that list until it has 12.
3. **SCAN line count dropped.** SCAN is now `SCAN | scan date | source folder | files read`. The `lines added` count was wrong in 9 of 12 writes in exp1 and exp2.
4. **Line amount on a single-item receipt** is the printed amount, not `-` (it failed in 4 of 4 runs and does not change any price). The reference and scorer follow.
5. **A label that fills in an item's unknown serial is linked `model-exact`** (one sentence in the matching rules). Re-scoring exp1 and exp2 under rule 4 showed `serial-exact` written here in 3 of 4 runs.

Harness: the runner enforces the 32k limit itself (`--ctx-limit 32768`, prompt plus completion per turn), so a server may have a larger context and run several jobs in parallel without lifting the limit. The scorer reads both the old five-request and the new six-request layout.

Not comparable with exp1 and exp2 on largest prompt or per-request time, because request 1 now does half the work. Scores use the same 22 checks against the same reference, with rules 4 and 5 applied.

All four runs went in parallel on the remote server (port 1111), restarted on 2026-11-25 with a 262,144-token context shared by 4 slots (build b11935). Four runs at the 32k runner limit need at most 131k, so the shared cache cannot run out. Each run's `config.json` records `server_ctx` 262144 and `ctx_limit` 32768.

Findings: [FINDINGS.md](FINDINGS.md).

## Runs

| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |
|---|---|---|---|---|---|---|---|---|---|---|
| exp3-one-run-per-request | [r1_remote-1111_think-off_20261125-0030](r1_remote-1111_think-off_20261125-0030/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v03 | 6 | 16/22 | 0/26 | 46m53s | 2026-11-25 00:30 |
| exp3-one-run-per-request | [r2_remote-1111_think-off_20261125-0030](r2_remote-1111_think-off_20261125-0030/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v03 | 6 | 20/22 | 0/26 | 45m43s | 2026-11-25 00:30 |
| exp3-one-run-per-request | [r3_remote-1111_think-off_20261125-0030](r3_remote-1111_think-off_20261125-0030/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v03 | 6 | 20/22 | 0/26 | 42m42s | 2026-11-25 00:30 |
| exp3-one-run-per-request | [r4_remote-1111_think-off_20261125-0030](r4_remote-1111_think-off_20261125-0030/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v03 | 6 | 20/22 | 0/26 | 46m17s | 2026-11-25 00:30 |
