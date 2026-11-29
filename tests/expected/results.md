# Reference run: 33 of 33 checks passed

A script applied the written rules to the synthetic fixtures, with every file read correctly.
No language model and no NAS took part. See the top of reference_run.py for what this does and does not show.

| Check | Result |
|---|---|
| build: ledger text follows the format | pass |
| build: 24 evidence lines for 24 readable files | pass |
| build: file that is neither image nor document is left out | pass |
| build: 11 items | pass |
| ask: both planted items without a receipt are listed, and only those | pass |
| build: two monitors of one model stay two items | pass |
| build: shared-model receipt is linked only by user choice | pass |
| build: every link basis is exact or user-confirmed | pass |
| edge: embedded instruction is flagged | pass |
| edge: disagreeing readings are flagged and the total left empty | pass |
| build: declined proposal leaves the evidence unlinked | pass |
| ask: invoice for two items is counted once (living room 848.00 EUR) | pass |
| ask: currencies are summed separately (study 1627.00 EUR, 159.00 GBP) | pass |
| ask: two proofs with different totals are shown and not added | pass |
| ask: warranty ending before a date is found through its flag | pass |
| refresh: every earlier line is byte-for-byte unchanged | pass |
| refresh: ledger text still follows the format | pass |
| refresh: a copy of a known file adds no line | pass |
| refresh: identifiers continue from the highest | pass |
| refresh: item recorded without a serial gains it from a later label | pass |
| refresh: receipt printed with the frame number links by serial | pass |
| refresh: only the camera still lacks a receipt | pass |
| refresh: a second run on the same folder writes nothing | pass |
| move: a moved and renamed file adds one MOVE line and nothing else | pass |
| move: links, checksum and recorded date are untouched | pass |
| move: the file verifies at its new path | pass |
| move: without a refresh the old path shows as missing | pass |
| claim: altered receipt is marked changed | pass |
| claim: deleted file is marked missing | pass |
| claim: untouched evidence is verified | pass |
| claim: price resting on changed evidence is marked not verified and left out of the total | pass |
| claim: evidence added after the incident date is marked | pass |
| claim: evidence added before the incident date is marked | pass |
