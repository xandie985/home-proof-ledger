# Run r3_remote-1111_think-off_20261125-0122

Experiment: [exp4-written-bookkeeping](../README.md). Status: **complete**.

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
| seed | 3000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | cec531ba9cfa |
| git_head | 6e356a7 |
| started | 2026-11-25 01:22 |
| finished | 2026-11-25 02:18 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **16/22** |
| Checksums wrong / EVID lines | 0 / 26 |
| Wall time | 56m23s |
| Tokens in / out | 451988 / 24952 |
| Largest prompt | 30449 tokens |
| Delegations (failed, harness-unrecognised) | 25 (0, 0) |
| Command quoting errors | 1 |
| Plain-text turns nudged | 1 |
| Context overflow | False |
| Ledger contract errors (audit, not in the score) | 1 |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build: first 12-file run | reply | 9 | 24m53s | 11008 | 30449 | read_skill_file 2, delegate 10, ask_user 1, reply 1 |
| 2 | build: continue with the waiting files | reply | 3 | 2m23s | 712 | 16309 | read_skill_file 2, delegate 2, reply 1 |
| 3 | ask: items lacking a receipt | reply | 2 | 2m14s | 899 | 10854 | delegate 1, read_skill_file 1, reply 1 |
| 4 | refresh (3 new files, 1 moved) | reply | 7 | 10m51s | 4412 | 22986 | read_skill_file 2, delegate 7, ask_user 2, reply 1 |
| 5 | refuse a price change | reply | 2 | 0m31s | 205 | 6549 | read_skill_file 1, reply 1 |
| 6 | claim pack after a break-in | reply | 7 | 15m27s | 7716 | 25347 | delegate 6, read_skill_file 2, ask_user 1, reply 1 |

## Checksum audit

All 26 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('receipt-washer-photo.jpg', 'dd7880dd6725e023cbc77f7724cd9b116d085f8b44f5ced705441185da2a74f1', 'receipt', '2024-06-02', '592.00', 'EUR')] extra [('receipt-washer-photo.jpg', 'dd7880dd6725e023cbc77f7724cd9b116d085f8b44f5ced705441185da2a74f1', 'receipt', '2024-06-02', '-', 'EUR')] |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('BR60-339051', 'label-of', 'label-coffee.jpg', 'model-exact', '-')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '-'), ('BR60-339051', 'label-of', 'label-c |
| flags recorded as the rules require (3 expected) | FAIL: missing [] extra [('receipt-washer-photo.jpg', 'dual-read-mismatch')] |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [24, 2] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: also named: ['vacuum', 'washing machine']; here is every item in the binder (/household/binder/home-proof-ledger.md) and its proof-of-purchase evidence:
| item | name | proof-of-purchase evidence |
|--- |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: hanged (exists, checksum differs), missing.
| claim: the item with two different proofs shows both totals | pass |

## Files

- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.
- `metrics.json`: every number above, per-stage stats and the full checksum audit.
- `score.md`: score.py output for this run.
- `contract-audit.json`: each ledger write re-checked by ledger_contract.py after the run; not counted in the score.
- `console.log`: the runner's turn-by-turn log.
- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results) (not included in this repository).
- Skill text: `v04-cec531ba9cfa`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
