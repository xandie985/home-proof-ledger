Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 17 of 23 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 28. Rejected by the scripted experts: 1. Ledger writes: 5. Questions to the user: 5. Longest instruction: 5456 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | FAIL: missing [] extra [('desk lamp', 'lumeo', 'DL5', '', '-')] |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | FAIL: missing [('BR60-339051', 'label-of', 'label-coffee.jpg', 'model-exact', '-')] extra [('BR60-339051', 'label-of', 'label-coffee.jpg', 'serial-exact', '-')] |
| flags recorded as the rules require (3 expected) | FAIL: missing [] extra [('receipt-monitors.pdf', 'uncertain-value'), ('receipt-washer.pdf', 'uncertain-value')] |
| no evidence field was dropped or altered | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | FAIL: [16, 8, 0, 0, 2] |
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
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: ts price is not verified. - i-0009 manual (e-0022) is missing from /household/inbox; if it was moved, a refresh of that folder will re-find it by checksum. - the ledger is a plain file: its scan dates show when the skill recorded something and are not proof against someone editing the file by hand. |
| claim: the item with two different proofs shows both totals | pass |

## Ledger contract audit (not counted in the score): 1 error in 5 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (47 lines): 1 errors
  - line 0, EVID: evid-cap: This write adds 16 evidence lines; a run adds at most 12. Split the folder across runs.
- write 2 (19 lines): ok
- write 3 (2 lines): ok
- write 4 (3 lines): ok
- write 5 (6 lines): ok

Rejected delegations:
- photo-agent (too-many-images): 12 images in one request is more than this expert handles at once.
