# Rehearsal: 14 of 22 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 26. Rejected by the scripted experts: 0. Ledger writes: 4. Questions to the user: 4. Longest instruction: 5550 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'bf3959269bd09cce36f21c4c02a0b2d277960be84f06a68cd8d42e7272c5d232', 'receipt', '2024-10-05', '-', 'EUR')] extra [('receipt-laptop-copy.pdf', 'd9684c5aee287796bf62c9f13187d26a97e8538269186ced14a6e3a7a745fbcb', 'receipt', '2025-03-10', '1129.00', 'EUR'), ('receipt |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '-'), ('AL8140-55127', 'proof-of-purchase', 'receipt-washer.pdf', 'model-exact', '-')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('AL8140-55127', 'proof- |
| flags recorded as the rules require (3 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'dual-read-mismatch')] extra [('receipt-lamp.pdf', 'uncertain-value')] |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | FAIL: [['SCAN | 2026-11-24 | /Household/Inbox | 12 | 19'], ['SCAN | 2026-11-24 | /Household/Inbox | 13 | 21'], ['FLAG | E-0014 | uncertain-value | sha256 recorded as 15033300b0078330c0272a62b7fa52424b4dac3ba4b82d6b56d831e880568c51 but re-check after write returned 15033300b0078330c0272a62b7fa52424b4dac3ba |
| no write carries more than 12 new evidence lines | FAIL: [11, 13, 0, 3] |
| one SCAN line per ledger write | FAIL: 3 scans, 4 writes |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | pass |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | FAIL:  |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: 1-30 scan (e-0025, e-0026, e-0027) is on or after the incident date, so those files are recorded after the incident; all other files were recorded before it. the ledger is a plain file: its scan dates show when the skill recorded something and are not proof against someone editing the file by hand.
 |
| claim: the item with two different proofs shows both totals | pass |

## Ledger contract audit (not counted in the score): 5 errors in 4 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (33 lines): 1 errors
  - line 1, lines added: scan-count: The SCAN line says 19 lines were added but 32 lines follow it.
- write 2 (31 lines): 2 errors
  - line 1, lines added: scan-count: The SCAN line says 21 lines were added but 30 lines follow it.
  - line 0, EVID: evid-cap: This write adds 13 evidence lines; a run adds at most 12. Split the folder across runs.
- write 3 (1 lines): 2 errors
  - line 1, kind: scan-not-first: Every write begins with exactly one SCAN line; this write begins with a FLAG line.
  - line 0, SCAN: scan-count: One write carries exactly one SCAN line; this write carries 0.
- write 4 (8 lines): ok
