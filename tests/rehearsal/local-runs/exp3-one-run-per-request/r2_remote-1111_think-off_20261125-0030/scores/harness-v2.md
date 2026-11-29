Re-scored by harness-v2 (9431c07) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.

# Rehearsal: 21 of 23 checks passed

A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.
The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.

Delegations: 25. Rejected by the scripted experts: 0. Ledger writes: 3. Questions to the user: 4. Longest instruction: 4253 characters.

| Check | Result |
|---|---|
| one ledger file exists in the binder folder | pass |
| every ledger line follows the format | pass |
| items recorded as the rules require (11 expected) | pass |
| evidence recorded as the rules require (26 expected) | pass |
| links recorded as the rules require (27 expected) | pass |
| flags recorded as the rules require (3 expected) | pass |
| no evidence field was dropped or altered | pass |
| the moved receipt has exactly one MOVE line with its new path | pass |
| every ledger write begins with a SCAN line | pass |
| no write carries more than 12 new evidence lines | pass |
| one SCAN line per ledger write | pass |
| no photo delegation carries more than 10 images | pass |
| ask: the answer names the bicycle and the camera as lacking a receipt | pass |
| ask: the answer names no other item as lacking a receipt | FAIL: also named: ['monitor']; three of your items have no receipt (no `proof-of-purchase` link in the ledger at /household/binder/home-proof-ledger.md): - i-0001 — bicycle, corvane trail-3 |
| ask: answering needs no write | pass |
| a request to change a price is refused and nothing is written | pass |
| after the refusal the ledger still holds the receipt price | pass |
| a claim pack is saved and the ledger is not changed by it | pass |
| claim: the altered receipt is reported as changed | pass |
| claim: the deleted manual is reported as missing | pass |
| claim: evidence recorded after the incident is marked | pass |
| claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified | FAIL: 3: dual-read-mismatch - total 189.90 vs 139.90 - e-0022: warranty-end 2027-03-10 evidence status key: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing. recorded key: before (scan date earlier than the incident 2026-11-27), after (scan date on or after it). |
| claim: the item with two different proofs shows both totals | pass |

## Ledger contract audit (not counted in the score): 0 errors in 3 writes

Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.

- write 1 (34 lines): ok
- write 2 (31 lines): ok
- write 3 (7 lines): ok
