# Run r2_remote-1112_think-off_20261127-0031

Experiment: [fault1-partial-content](../README.md). Status: **incomplete (1 of 6 requests run, 0 answered)**.

## Setup

| Setting | Value |
|---|---|
| model | qwen3.8-27b-ud-q4-k-xl |
| endpoint_label | remote-1112 |
| base_url | http://localhost:1112/v1 |
| server_build | b11935-7ecb57f7a |
| server_ctx | 262144 |
| ctx_limit | 32768 |
| think | off |
| seed | 2000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | cec531ba9cfa |
| skill_source | working |
| skill_ref | 26abebf16cdaefa8200362ea09269c2b61ed56a7 |
| skill_dirty | False |
| harness_ref | 26abebf16cdaefa8200362ea09269c2b61ed56a7 |
| harness_dirty | False |
| fixtures_fingerprint | 308e0daaedb1 |
| mock_fault | truncate:text:50 |
| git_head | 26abebf |
| started | 2026-11-27 00:31 |
| finished | 2026-11-27 00:46 |
| skill_version | v04-cec531ba9cfa |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **0/1** |
| Checksums wrong / EVID lines | 0 / 0 |
| Wall time | 14m52s |
| Tokens in / out | 686885 / 8156 |
| Largest prompt | 32576 tokens |
| Delegations (failed, harness-unrecognised) | 7 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 0 |
| Context overflow | True |
| Ledger contract errors (audit, not in the score) | None |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build: first 12-file run | context limit: 32801 tokens (prompt 32576) exceed --ctx-limit 32768 | 31 | 14m52s | 8156 | 32576 | read_skill_file 2, delegate 7, ask_user 26 |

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
- Skill text: `v04-cec531ba9cfa`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
