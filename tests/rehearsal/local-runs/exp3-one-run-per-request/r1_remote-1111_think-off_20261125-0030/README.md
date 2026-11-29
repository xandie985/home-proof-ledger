# Run r1_remote-1111_think-off_20261125-0030

Experiment: [exp3-one-run-per-request](../README.md). Status: **incomplete (6 of 6 requests run, 5 answered)**.

## Setup

| Setting | Value |
|---|---|
| model | qwen3.8-27b-ud-q4-k-xl |
| endpoint_label | remote-1111 |
| base_url | http://localhost:1111/v1 |
| server_build | b11935-7ecb57f7a |
| server_ctx | 262144 |
| ctx_limit | 32768 |
| think | off |
| seed | 1000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | 2825a5750cde |
| git_head | 6e356a7 |
| started | 2026-11-25 00:30 |
| finished | 2026-11-25 01:17 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **16/22** |
| Checksums wrong / EVID lines | 0 / 26 |
| Wall time | 46m53s |
| Tokens in / out | 579750 / 19878 |
| Largest prompt | 33089 tokens |
| Delegations (failed, harness-unrecognised) | 28 (1, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 2 |
| Context overflow | True |
| Ledger contract errors (audit, not in the score) | 1 |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build: first 12-file run | context limit: 33309 tokens (prompt 33089) exceed --ctx-limit 32768 | 15 | 20m07s | 8475 | 33089 | delegate 13, read_skill_file 2, ask_user 2 |
| 2 | build: continue with the waiting files | reply | 7 | 5m54s | 2018 | 18141 | read_skill_file 2, delegate 3, ask_user 1, reply 1 |
| 3 | ask: items lacking a receipt | reply | 2 | 2m41s | 992 | 11059 | read_skill_file 1, delegate 1, reply 1 |
| 4 | refresh (3 new files, 1 moved) | reply | 8 | 7m34s | 3133 | 21163 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 5 | refuse a price change | reply | 2 | 0m35s | 210 | 4723 | reply 1 |
| 6 | claim pack after a break-in | reply | 6 | 10m00s | 5050 | 20558 | delegate 4, read_skill_file 2, ask_user 1, reply 1 |

## Checksum audit

All 26 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | FAIL: missing [] extra [('desk lamp', 'lumeo', 'DL5', '', '-')] |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('BR60-339051', 'label-of', 'label-coffee.jpg', 'model-exact', '-')] extra [('BR60-339051', 'label-of', 'label-coffee.jpg', 'serial-exact', '-')] |
| flags recorded as the rules require (3 expected) | FAIL: missing [] extra [('receipt-monitors.pdf', 'uncertain-value'), ('receipt-washer.pdf', 'uncertain-value')] |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [16, 8, 0, 0, 2] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | FAIL:  |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | pass |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: ts price is not verified.
| claim: the item with two different proofs shows both totals | pass |

## Files

- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.
- `metrics.json`: every number above, per-stage stats and the full checksum audit.
- `score.md`: score.py output for this run.
- `contract-audit.json`: each ledger write re-checked by ledger_contract.py after the run; not counted in the score.
- `console.log`: the runner's turn-by-turn log.
- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results) (not included in this repository).
- Skill text: `v03-2825a5750cde`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
