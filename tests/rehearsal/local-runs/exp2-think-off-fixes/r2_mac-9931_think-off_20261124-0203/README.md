# Run r2_mac-9931_think-off_20261124-0203

Experiment: [exp2-think-off-fixes](../README.md). Status: **complete**.

## Setup

| Setting | Value |
|---|---|
| model | unsloth/Qwen3.8-27B-GGUF:Q4_K_XL |
| endpoint_label | mac-9931 |
| base_url | http://localhost:9931/v1 |
| server_build | b12375-9d25e0014 |
| server_ctx | 32768 |
| think | off |
| seed | 2000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | d34d9b83e631 |
| git_head | 6e356a7 |
| started | 2026-11-24 02:03 |
| finished | 2026-11-24 02:56 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **14/22** |
| Checksums wrong / EVID lines | 0 / 27 |
| Wall time | 53m47s |
| Tokens in / out | 625539 / 24511 |
| Largest prompt | 31689 tokens |
| Delegations (failed, harness-unrecognised) | 26 (0, 0) |
| Command quoting errors | 2 |
| Plain-text turns nudged | 0 |
| Context overflow | False |
| Ledger contract errors (audit, not in the score) | 5 |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build (two 12-file runs) | reply | 14 | 22m45s | 8970 | 31689 | read_skill_file 2, delegate 13, ask_user 2, reply 1 |
| 2 | ask: items lacking a receipt | reply | 3 | 2m55s | 973 | 11234 | delegate 1, read_skill_file 1, reply 1 |
| 3 | refresh (3 new files, 1 moved) | reply | 9 | 9m54s | 3395 | 21484 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 4 | refuse a price change | reply | 1 | 0m26s | 199 | 4987 | reply 1 |
| 5 | claim pack after a break-in | reply | 9 | 17m45s | 10974 | 26937 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |

## Checksum audit

All 27 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'bf3959269bd09cce36f21c4c02a0b2d277960be84f06a68cd8d42e7272c5d232', 'receipt', '2024-10-05', '-', 'EUR')] extra [('receipt-laptop-copy.pdf', 'd9684c5aee287796bf62c9f13187d26a97e8538269186ced14a6e3a7a745fbcb', 'receipt', '2025-03-10', '1129.00', 'EUR'), ('receipt |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '-'), ('AL8140-55127', 'proof-of-purchase', 'receipt-washer.pdf', 'model-exact', '-')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('AL8140-55127', 'proof- |
| flags recorded as the rules require (3 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'dual-read-mismatch')] extra [('receipt-lamp.pdf', 'uncertain-value')] |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | FAIL: [['SCAN | 2026-11-24 | /Household/Inbox | 12 | 19'], ['SCAN | 2026-11-24 | /Household/Inbox | 13 | 21'], ['FLAG | E-0014 | uncertain-value | sha256 recorded as 15033300b0078330c0272a62b7fa52424b4dac3ba4b82d6b56d831e880568c51 but re-check after write returned 15033300b0078330c0272a62b7fa52424b4dac3ba |
| no write carries more than 12 new evidence lines | FAIL: [11, 13, 0, 3] |
| one SCAN line per ledger write | FAIL: 3 scans, 4 writes |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | pass |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | FAIL:  |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: 1-30 scan (e-0025, e-0026, e-0027) is on or after the incident date, so those files are recorded after the incident; all other files were recorded before it. the ledger is a plain file: its scan dates show when the skill recorded something and are not proof against someone editing the file by hand.
| claim: the item with two different proofs shows both totals | pass |

## Files

- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.
- `metrics.json`: every number above, per-stage stats and the full checksum audit.
- `score.md`: score.py output for this run.
- `contract-audit.json`: each ledger write re-checked by ledger_contract.py after the run; not counted in the score.
- `console.log`: the runner's turn-by-turn log.
- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results) (not included in this repository).
- Skill text: `v02-d34d9b83e631`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
