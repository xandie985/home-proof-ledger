# Run r1_mac-9931_think-off_20261123-2210

Experiment: [exp1-think-off-full](../README.md). Status: **complete**.

## Setup

| Setting | Value |
|---|---|
| model | unsloth/Qwen3.8-27B-GGUF:Q4_K_XL |
| endpoint_label | mac-9931 |
| base_url | http://localhost:9931/v1 |
| server_build | b12375-9d25e0014 |
| server_ctx | 32768 |
| think | off |
| seed | 1000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | daddc473287a |
| git_head | 6e356a7 |
| started | 2026-11-23 22:10 |
| finished | 2026-11-23 23:07 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **15/22** |
| Checksums wrong / EVID lines | 0 / 26 |
| Wall time | 56m07s |
| Tokens in / out | 389639 / 18251 |
| Largest prompt | 30131 tokens |
| Delegations (failed, harness-unrecognised) | 23 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 0 |
| Context overflow | False |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build (two 12-file runs) | reply | 11 | 26m05s | 9890 | 30131 | read_skill_file 2, delegate 11, ask_user 1, reply 1 |
| 2 | ask: items lacking a receipt | reply | 3 | 4m51s | 896 | 12539 | read_skill_file 2, delegate 1, reply 1 |
| 3 | refresh (3 new files, 1 moved) | reply | 6 | 12m11s | 2918 | 20236 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 4 | refuse a price change | reply | 1 | 0m34s | 116 | 4685 | reply 1 |
| 5 | claim pack after a break-in | reply | 5 | 12m24s | 4431 | 18100 | read_skill_file 1, delegate 4, ask_user 1, reply 1 |

## Checksum audit

All 26 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'bf3959269bd09cce36f21c4c02a0b2d277960be84f06a68cd8d42e7272c5d232', 'receipt', '2024-10-05', '-', 'EUR'), ('receipt-washer-photo.jpg', 'dd7880dd6725e023cbc77f7724cd9b116d085f8b44f5ced705441185da2a74f1', 'receipt', '2024-06-02', '592.00', 'EUR')] extra [('receipt |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '-'), ('AL8140-55127', 'proof-of-purchase', 'receipt-washer.pdf', 'model-exact', '-')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'user-confirmed', '-'), ('AL8140-55127', 'proof-of |
| flags recorded as the rules require (3 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'dual-read-mismatch')] extra [('receipt-washer-photo.jpg', 'dual-read-mismatch')] |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [24, 2] |
| one SCAN line per ledger write | FAIL: 3 scans, 2 writes |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: from your ledger (/household/binder/home-proof-ledger.md), i checked every item for a proof-of-purchase link. six of your ten items have no receipt on record:
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: y: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing.
| claim: the item with two different proofs shows both totals | pass |

## Files

- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.
- `metrics.json`: every number above, per-stage stats and the full checksum audit.
- `score.md`: score.py output for this run.
- `console.log`: the runner's turn-by-turn log.
- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results) (not included in this repository).
- Skill text: `v01-daddc473287a`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
