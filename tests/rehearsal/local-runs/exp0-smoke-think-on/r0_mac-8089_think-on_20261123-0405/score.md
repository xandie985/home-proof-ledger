# Rehearsal: 10 of 22 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 13. Rejected by the scripted experts: 0. Ledger writes: 2. Questions to the user: 2. Longest instruction: 4177 characters.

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
