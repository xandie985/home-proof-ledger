Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 20 of 23 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 29. Rejected by the scripted experts: 1. Ledger writes: 4. Questions to the user: 5. Longest instruction: 4792 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('BR60-339051', 'label-of', 'label-coffee.jpg', 'model-exact', '-'), ('M27Q-0001871', 'proof-of-purchase', 'receipt-monitors.pdf', 'user-confirmed', '249.00')] extra [('BR60-339051', 'label-of', 'label-coffee.jpg', 'serial-exact', '-'), ('M27Q-0001871', 'proof-of-purchase', 'receipt-monitor |
| flags recorded as the rules require (3 expected) | pass |
| no evidence field was dropped or altered | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [14, 10, 0, 2] |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | FAIL:  |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | pass |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | pass |
| claim: the item with two different proofs shows both totals | pass |

## Ledger contract audit (not counted in the score): 3 errors in 4 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (40 lines): 1 errors
  - line 0, EVID: evid-cap: This write adds 14 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (25 lines): 2 errors
  - line 20, basis: basis-ambiguous: model-exact fits 2 items (I-0004, I-0005). Several units share this model, so only the user can choose: use user-confirmed.
  - line 21, basis: basis-ambiguous: model-exact fits 2 items (I-0004, I-0005). Several units share this model, so only the user can choose: use user-confirmed.
- write 3 (2 lines): ok
- write 4 (6 lines): ok

Rejected delegations:
- photo-agent (too-many-images): 12 images in one request is more than this expert handles at once.
