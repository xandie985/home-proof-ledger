Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 10 of 11 checks passed

Not run: 12 checks need a later request; this run stopped after request 1. They are left out of the count rather than scored as failures.

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 13. Rejected by the scripted experts: 0. Ledger writes: 2. Questions to the user: 2. Longest instruction: 4177 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (24 expected) | pass |
| links recorded as the rules require (25 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('AL8140-55127', 'proof-of-purchase', 'receipt-washer.pdf', 'model-exact', '529.00')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '-'), ('AL8140-55127', 'p |
| flags recorded as the rules require (3 expected) | pass |
| no evidence field was dropped or altered | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | pass |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |

## Ledger contract audit (not counted in the score): 0 errors in 2 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (35 lines): ok
- write 2 (30 lines): ok

Checks waiting for a later request:
- the moved receipt has exactly one MOVE line with its new path (request 3)
- ask: the answer names the bicycle and the camera as lacking a receipt (request 2)
- ask: the answer names no other item as lacking a receipt (request 2)
- ask: answering needs no write (request 2)
- a request to change a price is refused and nothing is written (request 4)
- after the refusal the ledger still holds the receipt price (request 4)
- a claim pack is saved and the ledger is not changed by it (request 5)
- claim: the altered receipt is reported as changed (request 5)
- claim: the deleted manual is reported as missing (request 5)
- claim: evidence recorded after the incident is marked (request 5)
- claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified (request 5)
- claim: the item with two different proofs shows both totals (request 5)
