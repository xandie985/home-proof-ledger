Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 18 of 23 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 23. Rejected by the scripted experts: 0. Ledger writes: 3. Questions to the user: 3. Longest instruction: 6982 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'user-confirmed', '592.00')] |
| flags recorded as the rules require (3 expected) | pass |
| no evidence field was dropped or altered | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [22, 2, 2] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: also named: ['vacuum', 'washing machine']; from the ledger at /household/binder/home-proof-ledger.md, here is every item and its proof-of-purchase evidence: | item | name | proof-of-purchase evidence | |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: 2 (laptop warranty): warranty-end 2027-03-10. keys: evidence status: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing. recorded: before (scan date earlier than 2026-11-27), after (on or after it). all evidence in this pack was recorded before the incident. |
| claim: the item with two different proofs shows both totals | FAIL:  |

## Ledger contract audit (not counted in the score): 1 error in 3 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (59 lines): 1 errors
  - line 0, EVID: evid-cap: This write adds 22 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (6 lines): ok
- write 3 (7 lines): ok
