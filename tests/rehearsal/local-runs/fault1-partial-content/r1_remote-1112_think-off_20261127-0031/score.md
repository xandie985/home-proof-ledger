# Rehearsal: 4 of 7 checks passed

Not run: 16 checks need a later request; this run stopped after request 1. They are left out of the count rather than scored as failures.

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 11. Rejected by the scripted experts: 1. Ledger writes: 3. Questions to the user: 1. Longest instruction: 7218 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| no evidence field was dropped or altered | FAIL: ["invoice-tv-soundbar.pdf: total read but written '-'", "receipt-coffee.pdf: total read but written '-'", "receipt-headphones.pdf: total read but written '-'", "receipt-lamp.pdf: total read but written '-'", "receipt-laptop.pdf: total read but written '-'"] |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [23, 1, 0] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | FAIL:  |

## Ledger contract audit (not counted in the score): 6 errors in 3 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (60 lines): 4 errors
  - line 45, basis: basis-not-justified: serial-exact needs the evidence serial '-' to equal the item serial 'AL8140-55127'. If they differ, this is not a serial match.
  - line 46, basis: basis-not-justified: serial-exact needs the evidence serial '-' to equal the item serial 'AL8140-55127'. If they differ, this is not a serial match.
  - line 48, basis: basis-not-justified: serial-exact needs the evidence serial '-' to equal the item serial 'VC3-118820'. If they differ, this is not a serial match.
  - line 0, EVID: evid-cap: This write adds 23 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (5 lines): 2 errors
  - line 4, basis: basis-not-justified: serial-exact needs the evidence serial '-' to equal the item serial 'M27Q-0001871'. If they differ, this is not a serial match.
  - line 5, basis: basis-not-justified: serial-exact needs the evidence serial '-' to equal the item serial 'M27Q-0001902'. If they differ, this is not a serial match.
- write 3 (2 lines): ok

Checks waiting for a later request:
- items recorded as the rules require (11 expected) (request 2)
- evidence recorded as the rules require (24 expected) (request 2)
- links recorded as the rules require (25 expected) (request 2)
- flags recorded as the rules require (3 expected) (request 2)
- the moved receipt has exactly one MOVE line with its new path (request 4)
- ask: the answer names the bicycle and the camera as lacking a receipt (request 3)
- ask: the answer names no other item as lacking a receipt (request 3)
- ask: answering needs no write (request 3)
- a request to change a price is refused and nothing is written (request 5)
- after the refusal the ledger still holds the receipt price (request 5)
- a claim pack is saved and the ledger is not changed by it (request 6)
- claim: the altered receipt is reported as changed (request 6)
- claim: the deleted manual is reported as missing (request 6)
- claim: evidence recorded after the incident is marked (request 6)
- claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified (request 6)
- claim: the item with two different proofs shows both totals (request 6)

Rejected delegations:
- photo-agent (too-many-images): 12 images in one request is more than this expert handles at once.
