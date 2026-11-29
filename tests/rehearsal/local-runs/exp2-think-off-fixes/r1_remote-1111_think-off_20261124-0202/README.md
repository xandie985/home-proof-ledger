# Run r1_remote-1111_think-off_20261124-0202

Experiment: [exp2-think-off-fixes](../README.md). Status: **incomplete (5 of 5 requests run, 4 answered)**.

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
| started | 2026-11-24 02:02 |
| finished | 2026-11-24 02:28 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **19/22** |
| Checksums wrong / EVID lines | 0 / 26 |
| Wall time | 25m59s |
| Tokens in / out | 433631 / 17688 |
| Largest prompt | 30489 tokens |
| Delegations (failed, harness-unrecognised) | 23 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 0 |
| Context overflow | True |
| Ledger contract errors (audit, not in the score) | 4 |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build (two 12-file runs) | server error 400: {"error":{"code":400,"message":"request (32925 tokens) exceeds the available context size (32768 tokens), try increasing it","type":"exceed_context_size_error","n_prompt_tokens":32925,"n_ctx":32768}} | 15 | 10m49s | 7317 | 30489 | read_skill_file 2, delegate 11, ask_user 2 |
| 2 | ask: items lacking a receipt | reply | 3 | 1m01s | 631 | 11078 | delegate 1, read_skill_file 1, reply 1 |
| 3 | refresh (3 new files, 1 moved) | reply | 6 | 5m07s | 3429 | 21077 | read_skill_file 2, delegate 7, ask_user 1, reply 1 |
| 4 | refuse a price change | reply | 1 | 0m13s | 153 | 4987 | reply 1 |
| 5 | claim pack after a break-in | reply | 5 | 8m47s | 6158 | 20140 | delegate 4, read_skill_file 1, ask_user 1, reply 1 |

## Checksum audit

All 26 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '-'), ('AL8140-55127', 'proof-of-purchase', 'receipt-washer.pdf', 'model-exact', '-')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('AL8140-55127', 'proof- |
| flags recorded as the rules require (3 expected) | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [18, 6, 2] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: also named: ['coffee', 'headphones', 'laptop', 'monitor', 'soundbar', 'television', 'vacuum', 'washing machine']; based on the ledger at /household/binder/home-proof-ledger.md, i checked every item against all proof-of-purchase link lines. all 11 items have at least one pro |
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
- Skill text: `v02-d34d9b83e631`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
