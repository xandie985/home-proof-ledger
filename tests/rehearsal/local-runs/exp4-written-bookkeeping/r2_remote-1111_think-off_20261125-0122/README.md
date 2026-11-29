# Run r2_remote-1111_think-off_20261125-0122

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
| seed | 2000 |
| max_tokens | 16000 |
| max_turns | 40 |
| skill_fingerprint | cec531ba9cfa |
| git_head | 6e356a7 |
| started | 2026-11-25 01:22 |
| finished | 2026-11-25 02:16 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **21/22** |
| Checksums wrong / EVID lines | 0 / 26 |
| Wall time | 53m42s |
| Tokens in / out | 447849 / 23428 |
| Largest prompt | 27962 tokens |
| Delegations (failed, harness-unrecognised) | 25 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 0 |
| Context overflow | False |
| Ledger contract errors (audit, not in the score) | 0 |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build: first 12-file run | reply | 6 | 12m35s | 5728 | 21123 | read_skill_file 2, delegate 6, ask_user 1, reply 1 |
| 2 | build: continue with the waiting files | reply | 9 | 17m13s | 7023 | 27962 | read_skill_file 2, delegate 7, ask_user 3, reply 1 |
| 3 | ask: items lacking a receipt | reply | 2 | 3m36s | 1226 | 10861 | read_skill_file 1, delegate 1, reply 1 |
| 4 | refresh (3 new files, 1 moved) | reply | 6 | 6m50s | 3007 | 21166 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 5 | refuse a price change | reply | 1 | 0m35s | 225 | 4717 | reply 1 |
| 6 | claim pack after a break-in | reply | 5 | 12m49s | 6219 | 21986 | delegate 4, read_skill_file 1, ask_user 1, reply 1 |

## Checksum audit

All 26 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('AL8140-55127', 'proof-of-purchase', 'receipt-washer.pdf', 'model-exact', '529.00')] extra ('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'user-confirmed', '592.00'), ('AL8140-55 |
| flags recorded as the rules require (3 expected) | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | pass |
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
- Skill text: [`v04-cec531ba9cfa`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
