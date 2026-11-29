# Rehearsal: 19 of 22 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 23. Rejected by the scripted experts: 0. Ledger writes: 3. Questions to the user: 4. Longest instruction: 5757 characters.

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

## Ledger contract audit (not counted in the score): 4 errors in 3 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (45 lines): 2 errors
  - line 1, lines added: scan-count: The SCAN line says 25 lines were added but 44 lines follow it.
  - line 0, EVID: evid-cap: This write adds 18 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (20 lines): 1 errors
  - line 1, lines added: scan-count: The SCAN line says 17 lines were added but 19 lines follow it.
- write 3 (7 lines): 1 errors
  - line 1, lines added: scan-count: The SCAN line says 8 lines were added but 6 lines follow it.
