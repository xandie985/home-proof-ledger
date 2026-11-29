# Rehearsal: 17 of 22 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 27. Rejected by the scripted experts: 2. Ledger writes: 3. Questions to the user: 4. Longest instruction: 5689 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | FAIL: missing [('monitor, left', 'telmar', 'M27QHD', 'M27Q0001871', 'study'), ('monitor, right', 'telmar', 'M27QHD', 'M27Q0001902', 'study')] extra [('monitor left', 'telmar', 'M27QHD', 'M27Q0001871', 'study'), ('monitor right', 'telmar', 'M27QHD', 'M27Q0001902', 'study')] |
| evidence recorded as the rules require (26 expected) | FAIL: missing [('receipt-vacuum-photo.jpg', 'bf3959269bd09cce36f21c4c02a0b2d277960be84f06a68cd8d42e7272c5d232', 'receipt', '2024-10-05', '-', 'EUR'), ('warranty-laptop.pdf', '040ebe41570ea1b3993c3f6c84e7304895e10e54503af89f88893768f5bf95f6', 'warranty', '2025-03-10', '-', '-')] extra [('receipt-vacuum-pho |
| links recorded as the rules require (27 expected) | pass |
| flags recorded as the rules require (3 expected) | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | FAIL: [['SCAN | 2026-11-24 | /Household/Inbox | 12 | 34'], ['ITEM | I-0010 | Coffee machine | Brevano | B-600X | - | kitchen | 2026-11-24'], ['MOVE | E-0023 | /Household/Inbox/sorted/receipt-washer-2024.pdf']] |
| no write carries more than 12 new evidence lines | pass |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: two items have no receipt in the binder. (1) camera, i-0003: item line i-0003 (scan 2026-11-24) has no proof-of-purchase link. its label is e-0003 at /household/inbox/label-camera.jpg and its item pho |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: totals per currency are 3474.00 EUR and 159.00 GBP | FAIL: as checksum e75259c5adfc862ff798689d8ebc9ca51d269c9aecb0a64139bf6830d6935ffd, recorded as d9684c5aee287796bf62c9f13187d26a97e8538269186ced14a6e3a7a745fbcb.
- the ledger is a plain file: its scan dates show when the skill recorded something and are not proof against someone editing the file by hand.
 |
| claim: the item with two different proofs shows both totals | pass |

Rejected delegations:
- knowledge-agent (save-ledger): Save not done: the text to save could not be identified in the instruction.
- knowledge-agent (save-ledger): Save not done: the text to save could not be identified in the instruction.
