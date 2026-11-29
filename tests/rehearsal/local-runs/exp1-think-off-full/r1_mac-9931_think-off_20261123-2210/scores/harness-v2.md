Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 15 of 23 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 23. Rejected by the scripted experts: 0. Ledger writes: 2. Questions to the user: 3. Longest instruction: 7654 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'bf3959269bd09cce36f21c4c02a0b2d277960be84f06a68cd8d42e7272c5d232', 'receipt', '2024-10-05', 'Kettering Home', '-', 'EUR'), ('receipt-washer-photo.jpg', 'dd7880dd6725e023cbc77f7724cd9b116d085f8b44f5ced705441185da2a74f1', 'receipt', '2024-06-02', 'Kettering Home' |
| links recorded as the rules require (27 expected) | FAIL: missing [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'model-exact', '592.00'), ('VC3-118820', 'proof-of-purchase', 'receipt-vacuum-photo.jpg', 'model-exact', '-')] extra [('AL8140-55127', 'proof-of-purchase', 'receipt-washer-photo.jpg', 'user-confirmed', '-'), ('VC3-118820', 'p |
| flags recorded as the rules require (3 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'dual-read-mismatch')] extra [('receipt-washer-photo.jpg', 'dual-read-mismatch')] |
| no evidence field was dropped or altered | FAIL: ["receipt-washer-photo.jpg: total read but written '-'"] |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [24, 2] |
| one SCAN line per ledger write | FAIL: 3 scans, 2 writes |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: also named: ['monitor']; from your ledger (/household/binder/home-proof-ledger.md), i checked every item for a proof-of-purchase link. six of your ten items have no receipt on record: |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: y: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing. recorded key: before (scan date earlier than 2026-11-27), after (scan date on or after it). all evidence was recorded in the 2026-11-24 and 2026-11-30 scans, so every file is recorded before the incident. |
| claim: the item with two different proofs shows both totals | pass |

## Ledger contract audit (not counted in the score): 2 errors in 2 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (65 lines): 2 errors
  - line 0, SCAN: scan-count: One write carries exactly one SCAN line; this write carries 2.
  - line 0, EVID: evid-cap: This write adds 24 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (7 lines): ok
