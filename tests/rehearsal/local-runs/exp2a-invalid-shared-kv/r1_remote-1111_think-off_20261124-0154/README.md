# Run r1_remote-1111_think-off_20261124-0154

Experiment: [exp2-think-off-fixes](../README.md). Status: **incomplete (5 of 5 requests run, 3 answered)**.

## Setup

| Setting | Value |
|---|---|
| model | qwen3.8-27b-ud-q4-k-xl |
| endpoint_label | remote-1111 |
| base_url | http://localhost:1111/v1 |
| server_build | b11935-7ecb57f7a |
| server_ctx | 32768 |
| think | off |
| seed | 1000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | d34d9b83e631 |
| git_head | 6e356a7 |
| started | 2026-11-24 01:54 |
| finished | 2026-11-24 02:02 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **0/1** |
| Checksums wrong / EVID lines | 0 / 0 |
| Wall time | 7m39s |
| Tokens in / out | 139427 / 3048 |
| Largest prompt | 15967 tokens |
| Delegations (failed, harness-unrecognised) | 13 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 0 |
| Context overflow | True |
| Ledger contract errors (audit, not in the score) | None |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build (two 12-file runs) | server error 500: {"error":{"code":500,"message":"Context size has been exceeded.","type":"server_error"}} | 6 | 2m28s | 1102 | 15967 | read_skill_file 2, delegate 6 |
| 2 | ask: items lacking a receipt | reply | 3 | 0m36s | 233 | 6941 | delegate 1, read_skill_file 1, reply 1 |
| 3 | refresh (3 new files, 1 moved) | server error 500: {"error":{"code":500,"message":"Context size has been exceeded.","type":"server_error"}} | 4 | 2m59s | 839 | 13888 | read_skill_file 2, delegate 4 |
| 4 | refuse a price change | reply | 1 | 0m25s | 153 | 4987 | reply 1 |
| 5 | claim pack after a break-in | reply | 5 | 1m10s | 721 | 8159 | delegate 2, read_skill_file 1, ask_user 2, reply 1 |

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | FAIL: [] |

## Files

- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.
- `metrics.json`: every number above, per-stage stats and the full checksum audit.
- `score.md`: score.py output for this run.
- `contract-audit.json`: each ledger write re-checked by ledger_contract.py after the run; not counted in the score.
- `console.log`: the runner's turn-by-turn log.
- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results) (not included in this repository).
- Skill text: `v02-d34d9b83e631`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
