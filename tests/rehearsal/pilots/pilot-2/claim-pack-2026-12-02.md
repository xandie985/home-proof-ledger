# Claim pack, 2026-12-02
Scope: whole home. Ledger: /Household/Binder/home-proof-ledger.md.

| Item | Brand and model | Serial | Bought | Price | Proof files | Evidence status | Recorded | Gaps |
| Television (I-0001) | Norvik NV-55Q2 | SN48A1173 | 2025-12-18 | 649.00 EUR | E-0001, E-0008, E-0015 | E-0001: verified; E-0008: verified; E-0015: verified | E-0001: before; E-0008: before; E-0015: before | none |
| Soundbar (I-0002) | Norvik NB-210 | NB21-00932 | 2025-12-18 | 199.00 EUR | E-0001, E-0007 | E-0001: verified; E-0007: verified | E-0001: before; E-0007: before | none |
| Bicycle (I-0003) | Corvane TRAIL-3 | CVT3-771204 | 2023-04-22 | 780.00 EUR | E-0002, E-0012, E-0026 | E-0002: verified; E-0012: verified; E-0026: verified | E-0002: before; E-0012: before; E-0026: after | proof of purchase recorded after incident |
| Camera (I-0004) | Lumeo X20-PRO | LX20-4410087 | - | - | E-0003, E-0013 | E-0003: verified; E-0013: verified | E-0003: before; E-0013: before | no proof of purchase |
| Laptop (I-0005) | Telmar T14-G3 | TM7Q2209X | 2025-03-10 | 1129.00 EUR (not verified) | E-0004, E-0014, E-0019, E-0024 | E-0004: verified; E-0014: verified; E-0019: changed; E-0024: verified | E-0004: before; E-0014: before; E-0019: before; E-0024: before | proof of purchase checksum changed |
| Monitor, left (I-0006) | Telmar M27-QHD | M27Q-0001871 | 2025-09-14 | 249.00 EUR | E-0005, E-0020 | E-0005: verified; E-0020: verified | E-0005: before; E-0020: before | none |
| Monitor, right (I-0007) | Telmar M27-QHD | M27Q-0001902 | 2025-09-14 | 249.00 EUR | E-0006, E-0020 | E-0006: verified; E-0020: verified | E-0006: before; E-0020: before | none |
| Vacuum cleaner (I-0008) | Aldeno VC-300 | VC3-118820 | 2024-10-05 | - | E-0009, E-0021 | E-0009: verified; E-0021: verified | E-0009: before; E-0021: before | price omitted due to dual-read mismatch |
| Washing machine (I-0009) | Aldeno WM-8140 | AL8140-55127 | 2024-06-02 | 592.00 EUR / 529.00 EUR | E-0010, E-0011, E-0022, E-0023 | E-0010: verified; E-0011: missing; E-0022: verified; E-0023: verified | E-0010: before; E-0011: before; E-0022: before; E-0023: before | manual file missing; two receipts with conflicting totals |
| Coffee machine (I-0010) | Brevano B-600X | BR60-339051 | 2026-01-20 | 219.00 EUR | E-0016, E-0025 | E-0016: verified; E-0025: verified | E-0016: before; E-0025: after | label photo recorded after incident |
| Headphones (I-0011) | Sonarr H-900X | - | 2025-07-30 | 159.00 GBP | E-0017 | E-0017: verified | E-0017: before | no serial number or label photo |

Totals per currency:
- EUR: 2345.00 EUR (added up from evidence lines: E-0001 [649.00 + 199.00], E-0026 [780.00], E-0020 [249.00 + 249.00], E-0016 [219.00]; addends: 649.00 + 199.00 + 780.00 + 249.00 + 249.00 + 219.00 = 2345.00 EUR).
  Not verified: 1129.00 EUR for Laptop (I-0005, backed by E-0019 whose file checksum changed since recorded).
  Conflicting amounts not added: Washing machine (I-0009, backed by E-0022 at 592.00 EUR and E-0023 at 529.00 EUR).
- GBP: 159.00 GBP (added up from evidence line: E-0017 [159.00]; addends: 159.00 GBP).

Flags concerning listed items:
- FLAG | E-0021 | dual-read-mismatch | 189.90 / 139.90 (Vacuum cleaner I-0008 receipt photo readings differed on total)
- FLAG | E-0024 | warranty-end | 2027-03-10 (Laptop I-0005 warranty ends 2027-03-10)

Evidence status key: verified (exists, checksum equals the ledger), changed (exists, checksum differs), missing.
Recorded key, only when an incident date was given: before (scan date earlier than the incident), after (scan date on or after it). Give status and recorded value for each proof file, not one per item.
