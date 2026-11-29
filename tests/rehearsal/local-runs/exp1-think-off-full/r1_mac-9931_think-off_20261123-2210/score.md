# Rehearsal: 15 of 22 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 23. Rejected by the scripted experts: 0. Ledger writes: 2. Questions to the user: 3. Longest instruction: 7654 characters.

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

- i-0001 bicycle (corvane trail-3, garag |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: y: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing.
recorded key: before (scan date earlier than 2026-11-27), after (scan date on or after it). all evidence was recorded in the 2026-11-24 and 2026-11-30 scans, so every file is recorded before the incident.
 |
| claim: the item with two different proofs shows both totals | pass |
