# Run r0_mac-8089_think-on_20261123-0405

Experiment: [exp0-smoke-think-on](../README.md). Status: **smoke test: request 1 of 5 only**.

## Setup

| Setting | Value |
|---|---|
| model | Qwen3.8-27B-UD-Q4_K_XL.gguf |
| endpoint_label | mac-8089 |
| base_url | http://127.0.0.1:8089/v1 |
| server_build | 10250 (ee0445c99), homebrew llama-server |
| server_ctx | 65536 |
| think | on |
| seed | 0 |
| max_tokens | 24000 |
| max_turns | 40 |
| skill_fingerprint | f743a6e854f6 |
| git_head | 6e356a7 |
| started | 2026-11-23 04:05 |
| finished | 2026-11-23 08:42 |

## Result

| Measure | Value |
|---|---|
| Score (score.py) | **10/22** |
| Checksums wrong / EVID lines | 0 / 24 |
| Wall time | 4h36m |
| Tokens in / out | 320176 / 62608 |
| Largest prompt | 36589 tokens |
| Delegations (failed, harness-unrecognised) | 13 (0, 0) |
| Command quoting errors | 0 |
| Plain-text turns nudged | 1 |
| Context overflow | False |

## Stages

| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |
|---|---|---|---|---|---|---|---|
| 1 | build (two 12-file runs) | reply | 15 | 4h36m | 62608 | 36589 | delegate 13, read_skill_file 2, ask_user 2, reply 1 |

## Checksum audit

All 24 EVID checksums match the real files.

## Score detail

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | FAIL: missing [('coffee machine', 'brevano', 'B600X', 'BR60339051', 'kitchen')] extra [('coffee machine', 'brevano', 'B600X', '', 'kitchen')] |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('label-coffee.jpg', '82e805077bace1ef7b3d1ac1b049f7bd30d8f5d6d9cb1726eb665a201ad0e8bd', 'label-photo', '-', '-', '-'), ('receipt-bicycle.pdf', '3ee374dd4afa11bff032a113710a41cdc4d963b608b3b5b138684952409cd249', 'receipt', '2023-04-22', '780.00', 'EUR')] extra [] |
| links recorded as the rules require (27 expected) | FAIL: missing [('BR60-339051', 'label-of', 'label-coffee.jpg', 'model-exact', '-'), ('BR60-339051', 'proof-of-purchase', 'receipt-coffee.pdf', 'model-exact', '-')] extra [('B-600X', 'proof-of-purchase', 'receipt-coffee.pdf', 'user-confirmed', '-'), ('H-900X', 'proof-of-purchase', 'receipt-headphones.pdf', |
| flags recorded as the rules require (3 expected) | pass |
| the moved receipt has exactly one MOVE line with its new path | FAIL: [] |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | pass |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | FAIL:  |
| ask: the answer names no other item as lacking a receipt | pass |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | FAIL:  |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | FAIL:  |
| claim: the altered receipt is reported as changed | FAIL:  |
| claim: the deleted manual is reported as missing | FAIL:  |
| claim: evidence recorded after the incident is marked | FAIL:  |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL:  |
| claim: the item with two different proofs shows both totals | FAIL:  |

## Files

- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.
- `metrics.json`: every number above, per-stage stats and the full checksum audit.
- `score.md`: score.py output for this run.
- `console.log`: the runner's turn-by-turn log.
- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results) (not included in this repository).
- Skill text: `v00-f743a6e854f6`, the exact SKILL.md and references the model was given.
- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), `nas/Household/Binder/` (the ledger and claim pack the model wrote).
- `server.log`: llama-server log for this run (timings per turn).
