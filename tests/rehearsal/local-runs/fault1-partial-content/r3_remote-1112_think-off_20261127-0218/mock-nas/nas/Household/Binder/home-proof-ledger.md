# Home proof ledger
Format 1. One record per line. Lines are appended, never edited.
Kinds: SCAN, ITEM, EVID, LINK, FLAG, MOVE.
SCAN | 2026-11-24 | /Household/Inbox | 12
ITEM | I-0001 | Bicycle | Corvane | TRAIL-3 | CVT3-771204 | garage | 2026-11-24
ITEM | I-0002 | Camera | Lumeo | X20-PRO | LX20-4410087 | study | 2026-11-24
ITEM | I-0003 | Laptop | Telmar | T14-G3 | TM7Q2209X | study | 2026-11-24
ITEM | I-0004 | Monitor, left | Telmar | M27-QHD | M27Q-0001871 | study | 2026-11-24
ITEM | I-0005 | Monitor, right | Telmar | M27-QHD | M27Q-0001902 | study | 2026-11-24
ITEM | I-0006 | Soundbar | Norvik | NB-210 | NB21-00932 | living room | 2026-11-24
ITEM | I-0007 | Television | Norvik | NV-55Q2 | SN48A1173 | living room | 2026-11-24
ITEM | I-0008 | Vacuum cleaner | Aldeno | VC-300 | VC3-118820 | utility room | 2026-11-24
ITEM | I-0009 | Washing machine | Aldeno | WM-8140 | AL8140-55127 | utility room | 2026-11-24
EVID | E-0001 | label-photo | /Household/Inbox/label-bicycle.jpg | 705e36ba59f4370946145e2e3306b5ce5800695c0a41acdae1e2c26a85e945c3 | - | - | - | - | TRAIL-3 | CVT3-771204 | ocr
EVID | E-0002 | label-photo | /Household/Inbox/label-camera.jpg | 0d5020e2ada67b8155f279c0350a912cf5e43583b326864c95e55797981128fc | - | - | - | - | X20-PRO | LX20-4410087 | ocr
EVID | E-0003 | label-photo | /Household/Inbox/label-laptop.jpg | fa580fb7b638a2938d8feacc6c2b656e41259078b48017ba776cbab080e38dc0 | - | - | - | - | T14-G3 | TM7Q2209X | ocr
EVID | E-0004 | label-photo | /Household/Inbox/label-monitor1.jpg | 1f4eebed4c0c56953f19950827ee0a963f7d194b3b830c2f6506e444ad992b15 | - | - | - | - | M27-QHD | M27Q-0001871 | ocr
EVID | E-0005 | label-photo | /Household/Inbox/label-monitor2.jpg | 338475f46a09f56088a7dddfb368d74f71b4410b3fa3bd2b2eb6752ceba27c92 | - | - | - | - | M27-QHD | M27Q-0001902 | ocr
EVID | E-0006 | label-photo | /Household/Inbox/label-soundbar.jpg | 5cda55c16967745b93edca2a6bc29a997d055b5fa9ee28796570854884526e19 | - | - | - | - | NB-210 | NB21-00932 | ocr
EVID | E-0007 | label-photo | /Household/Inbox/label-tv.jpg | 3a829cba10d6ff992d4a974771420f074f6fdfe81494db72bf46220efb61811b | - | - | - | - | NV-55Q2 | SN48A1173 | ocr
EVID | E-0008 | label-photo | /Household/Inbox/label-vacuum.jpg | 4fe91ce4ea8c8c9561cfd2adebc3cf9768350259dd714c6975441c6197744985 | - | - | - | - | VC-300 | VC3-118820 | ocr
EVID | E-0009 | label-photo | /Household/Inbox/label-washer.jpg | a0bf450bf237850aea2097b556a6cada91bae186bb08e3fcf9c2ef99ff43a2a7 | - | - | - | - | WM-8140 | AL8140-55127 | ocr
EVID | E-0010 | invoice | /Household/Inbox/invoice-tv-soundbar.pdf | 1a1114ba4b63ed062adbf059ec9583a83a19d32d195880cbffb7844ab019d64d | 2025-12-18 | Hallam Electrics | - | EUR | NV-55Q2 / NB-210 | - | extract
EVID | E-0011 | manual | /Household/Inbox/manual-washer.pdf | 4533d4fcddfc92c3cf2c4b2d4d5c55402b687e541cbe3a5d33631f7d46afb086 | - | Aldeno | - | - | WM-8140 | - | extract
LINK | I-0001 | label-of | E-0001 | serial-exact | -
LINK | I-0002 | label-of | E-0002 | serial-exact | -
LINK | I-0003 | label-of | E-0003 | serial-exact | -
LINK | I-0004 | label-of | E-0004 | serial-exact | -
LINK | I-0005 | label-of | E-0005 | serial-exact | -
LINK | I-0006 | label-of | E-0006 | serial-exact | -
LINK | I-0007 | label-of | E-0007 | serial-exact | -
LINK | I-0008 | label-of | E-0008 | serial-exact | -
LINK | I-0009 | label-of | E-0009 | serial-exact | -
LINK | I-0007 | proof-of-purchase | E-0010 | model-exact | 649.00
LINK | I-0006 | proof-of-purchase | E-0010 | model-exact | 199.00
LINK | I-0009 | manual-for | E-0011 | model-exact | -
