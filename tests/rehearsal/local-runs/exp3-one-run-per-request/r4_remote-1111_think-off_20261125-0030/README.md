# Run r4_remote-1111_think-off_20261125-0030

Experiment: [exp3-one-run-per-request](../README.md). Status: **complete**.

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
| seed | 4000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | 2825a5750cde |
| git_head | 6e356a7 |
| started | 2026-11-25 00:30 |
| finished | 2026-11-25 01:16 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **20/22** |
| Checksums wrong / EVID lines | 0 / 26 |
| Wall time | 46m17s |
| Tokens in / out | 464060 / 19782 |
| Largest prompt | 23088 tokens |
| Delegations (failed, harness-unrecognised) | 26 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 0 |
| Context overflow | False |
| Ledger contract errors (audit, not in the score) | 3 |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build: first 12-file run | reply | 9 | 13m42s | 6162 | 21047 | read_skill_file 2, delegate 7, ask_user 2, reply 1 |
| 2 | build: continue with the waiting files | reply | 8 | 11m41s | 4398 | 23088 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 3 | ask: items lacking a receipt | reply | 2 | 2m05s | 696 | 10722 | read_skill_file 1, delegate 1, reply 1 |
| 4 | refresh (3 new files, 1 moved) | reply | 8 | 6m47s | 2813 | 20662 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 5 | refuse a price change | reply | 1 | 0m31s | 158 | 4600 | reply 1 |
| 6 | claim pack after a break-in | reply | 5 | 11m27s | 5555 | 19262 | delegate 4, read_skill_file 1, ask_user 1, reply 1 |

## Checksum audit

All 26 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('SN48A1173', 'shown-in', 'photo-tv.jpg', 'user-confirmed', '-'), ('TM7Q2209X', 'shown-in', 'photo-laptop.jpg', 'user-confirmed', '-')] extra [('SN48A1173', 'shown-in', 'photo-tv.jpg', 'model-exact', '-'), ('TM7Q2209X', 'shown-in', 'photo-laptop.jpg', 'model-exact', '-')] |
| flags recorded as the rules require (3 expected) | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [13, 11, 2] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | pass |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | pass |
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
