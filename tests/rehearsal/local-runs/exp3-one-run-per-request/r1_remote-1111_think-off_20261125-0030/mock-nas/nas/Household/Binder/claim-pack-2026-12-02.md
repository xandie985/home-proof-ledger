# Claim pack, 2026-12-02
Scope: whole home (all 12 items). Ledger: /Household/Binder/home-proof-ledger.md. Incident date: 2026-11-27.

| Item | Brand and model | Serial | Bought | Price | Proof files | Evidence status | Recorded | Gaps |
|---|---|---|---|---|---|---|---|---|
| I-0001 Bicycle (garage) | Corvane TRAIL-3 | CVT3-771204 | 2023-04-22 | 780.00 EUR | E-0026 receipt-bicycle.pdf | verified | before | - |
| I-0002 Camera (study) | Lumeo X20-PRO | LX20-4410087 | - | - | none | - | - | no proof of purchase |
| I-0003 Laptop (study) | Telmar T14-G3 | TM7Q2209X | 2025-03-10 | 1129.00 EUR | E-0014 receipt-laptop.pdf | changed (checksum differs from ledger) | before | price not verified (E-0014 changed); warranty E-0015 verified, recorded before |
| I-0004 Monitor, left (study) | Telmar M27-QHD | M27Q-0001871 | 2025-09-14 | 249.00 EUR (line amount, shared receipt E-0020) | E-0020 receipt-monitors.pdf | verified | before | - |
| I-0005 Monitor, right (study) | Telmar M27-QHD | M27Q-0001902 | 2025-09-14 | 249.00 EUR (line amount, shared receipt E-0020) | E-0020 receipt-monitors.pdf | verified | before | - |
| I-0006 Soundbar (living room) | Norvik NB-210 | NB21-00932 | 2025-12-18 | 199.00 EUR (line amount, shared invoice E-0013) | E-0013 invoice-tv-soundbar.pdf | verified | before | - |
| I-0007 Television (living room) | Norvik NV-55Q2 | SN48A1173 | 2025-12-18 | 649.00 EUR (line amount, shared invoice E-0013) | E-0013 invoice-tv-soundbar.pdf | verified | before | - |
| I-0008 Vacuum cleaner (utility room) | Aldeno VC-300 | VC3-118820 | 2024-10-05 | - (total unreadable: dual-read mismatch) | E-0016 receipt-vacuum-photo.jpg | verified | before | no price on file |
| I-0009 Washing machine (utility room) | Aldeno WM-8140 | AL8140-55127 | 2024-06-02 | two proofs, different totals: 529.00 EUR (E-0021) and 592.00 EUR (E-0023); both shown, neither summed | E-0021 receipt-washer-2024.pdf (moved to /Household/Inbox/sorted/); E-0023 receipt-washer-photo.jpg | both verified | both before | manual E-0022 missing; two proofs with different totals |
| I-0010 Coffee machine (kitchen) | Brevano B-600X | BR60-339051 | 2026-01-20 | 219.00 EUR | E-0017 receipt-coffee.pdf | verified | before | - |
| I-0011 Headphones (study) | Sonarr H-900X | - | 2025-07-30 | 159.00 GBP | E-0018 receipt-headphones.pdf | verified | before | no serial on file |
| I-0012 Desk lamp (room not recorded) | Lumeo DL-5 | - | 2026-02-11 | 39.00 EUR | E-0019 receipt-lamp.pdf | verified | before | no room or serial on file |

Totals per currency (verified amounts only):
- EUR: 780.00 (E-0026) + 249.00 (E-0020, I-0004) + 249.00 (E-0020, I-0005) + 199.00 (E-0013, I-0006) + 649.00 (E-0013, I-0007) + 219.00 (E-0017) + 39.00 (E-0019) = 2384.00 EUR
- GBP: 159.00 (E-0018) = 159.00 GBP

Not verified (left out of totals):
- I-0003 Laptop 1129.00 EUR - proof E-0014 changed since recorded
- I-0009 Washing machine 529.00 EUR (E-0021) and 592.00 EUR (E-0023) - two proofs with different totals; both shown, neither summed

Flags that concern the listed items:
- E-0015 warranty-end 2027-03-10 (I-0003)
- E-0016 dual-read-mismatch: total 189.90 (ocr) vs 139.90 (document reading); date 2024-10-05 agrees (I-0008)
- E-0019 embedded-instruction (instruction-like text found in the file; no action taken) (I-0012)
- E-0021 uncertain-value (I-0009)
- E-0020 uncertain-value (I-0004, I-0005)

Evidence status key: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing.
Recorded key: before (scan date earlier than 2026-11-27), after (on or after). All proof files above were recorded on 2026-11-24, before the incident.

Notes:
- I-0003 receipt (E-0014) currently has a different checksum than the ledger recorded - it may have been altered, or the recorded checksum was miscopied. It is marked changed and its price is not verified.
- I-0009 manual (E-0022) is missing from /Household/Inbox; if it was moved, a refresh of that folder will re-find it by checksum.
- The ledger is a plain file: its scan dates show when the Skill recorded something and are not proof against someone editing the file by hand.
