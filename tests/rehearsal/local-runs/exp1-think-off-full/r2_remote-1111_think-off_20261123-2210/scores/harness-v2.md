Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 17 of 23 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 25. Rejected by the scripted experts: 0. Ledger writes: 3. Questions to the user: 4. Longest instruction: 5383 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | FAIL: missing [] extra [('packing-list.bin', '1cc55cd756fb9085d861353b2851c9d1c2ae86c4d37b232a76accfae15082566', 'other', '-', '*', '-', '-')] |
| links recorded as the rules require (27 expected) | FAIL: missing [('BR60-339051', 'label-of', 'label-coffee.jpg', 'model-exact', '-')] extra [('BR60-339051', 'label-of', 'label-coffee.jpg', 'serial-exact', '-')] |
| flags recorded as the rules require (3 expected) | FAIL: missing [] extra [('packing-list.bin', 'unreadable')] |
| no evidence field was dropped or altered | pass |
| the moved receipt has exactly one MOVE line with its new path | FAIL: [] |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [17, 7, 3] |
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
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: after (on or after it). all evidence was recorded before the incident. note: e-0021 (laptop receipt), e-0023 (washer receipt) and e-0015 (washer manual) no longer match or exist at their recorded paths. if they were moved or renamed, a refresh of /household/inbox will find them again by checksum. |
| claim: the item with two different proofs shows both totals | pass |

## Ledger contract audit (not counted in the score): 2 errors in 3 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (46 lines): 2 errors
  - line 28, reading: reading: '-' is not one of dual-agree, extract, ocr, single-read.
  - line 0, EVID: evid-cap: This write adds 17 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (18 lines): ok
- write 3 (8 lines): ok
