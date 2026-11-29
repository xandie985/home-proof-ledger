# Ledger format

The ledger is one Markdown file named `home-proof-ledger.md` in the binder folder. It is an append-only log: one record per line, fields separated by ` | `, the first field naming the kind of record. Lines are added at the end and never edited, so a refresh never has to retype what is already recorded.

## Header

A new ledger starts with these lines, followed by the first records:

    # Home proof ledger
    Format 1. One record per line. Lines are appended, never edited.
    Kinds: SCAN, ITEM, EVID, LINK, FLAG, MOVE.

## Record kinds

### SCAN

    SCAN | scan date | source folder | files read

- Every write begins with one SCAN line. All lines after it, up to the next SCAN line, were recorded on that scan date.
- `scan date`: the date of the run, in the form YYYY-MM-DD.
- `files read`: the number of new files this run read, at most 12.
- The scan date is what a claim pack uses to say whether a proof file was recorded before or after an incident.

### ITEM

    ITEM | item id | name | brand | model | serial | room | added on

- `item id`: `I-` and a four-digit number, for example `I-0007`.
- `model` and `serial`: as printed on the label or receipt. Write `-` when unknown.
- `room`: as the user names it. Write `-` when unknown.
- An item line holds identity only. Purchase date, price and warranty are not copied onto it; they are reached through links to evidence.
- An ITEM line that repeats an existing item id is an update. The last ITEM line for an id gives the item's current fields; earlier lines stay as history. This is how an item first recorded with serial `-` gains its serial once a label photo is linked, and how a move to another room is recorded.

### EVID

    EVID | evidence id | type | path | sha256 | date | vendor | total | currency | model text | serial text | reading

- `evidence id`: `E-` and a four-digit number.
- `type`: one of `item-photo`, `label-photo`, `receipt`, `invoice`, `warranty`, `manual`, `other`.
- `path`: the exact path returned by the file listing.
- `sha256`: the checksum returned by the file listing, in full.
- `date`: purchase date for receipts and invoices, capture date for photos, and for a warranty the purchase or start date printed on it, in the form YYYY-MM-DD. Write `-` when unknown.
- `total` and `currency`: for receipts and invoices only, digits with a decimal point and a three-letter currency code. Write `-` otherwise. When two readings disagree on the total, write `-` for the total and keep the currency.
- `model text` and `serial text`: copied exactly from the reading, or `-`. When a document has several line items, list each distinct model separated by ` / `.
- `reading`: `extract` for a document reading, `ocr` for a photo reading, `dual-agree` when two readings of a receipt photo gave the same total and date, `single-read` when a second reading was not available. When two readings disagree, write `ocr` and add the flag.

### LINK

    LINK | item id | relation | evidence id | basis | line amount

- `relation`: one of `shown-in`, `label-of`, `proof-of-purchase`, `warranty-for`, `manual-for`.
- `basis`: one of `serial-exact`, `model-exact`, `user-confirmed`. No other basis is ever written.
- `line amount`: only for `proof-of-purchase`. The amount printed on this item's own line of the receipt or invoice, in the currency of the evidence line. On a receipt for one item this is the printed amount for that item. Write `-` when no line amount is printed, when the evidence total is `-` because two readings disagreed, and for every other relation.

### MOVE

    MOVE | evidence id | new path

- Written when a refresh finds a recorded checksum at a new path and the recorded path no longer holds the file.
- The current path of an evidence file is the path on the last MOVE line for its id, or the path on its EVID line when there is none.
- A MOVE line changes nothing else: the checksum, the recorded date, the extracted values and every link stay as they were. This is how the ledger survives a reorganised folder without copying files.

### FLAG

    FLAG | evidence id or item id | reason | detail

- `reason`: one of `dual-read-mismatch`, `embedded-instruction`, `unreadable`, `uncertain-value`, `warranty-end` (detail holds the date in the form YYYY-MM-DD).

## Rules

- An identifier is never given to a second item or a second file. The next new identifier is one more than the highest of that kind already in the ledger.
- `total` on an EVID line is the total of the whole receipt or invoice. One receipt may be the proof of purchase for several items; each gets its own LINK line to the same evidence.
- A field must not contain the separator. Replace any ` | ` inside a value with a slash.
- A file whose checksum is already on an EVID line gets no new EVID line, whatever its path. A copy adds nothing; a moved file adds a MOVE line.
- A warranty end date is recorded as a FLAG line with reason `warranty-end` attached to the warranty or receipt evidence, so that it can be listed without reading the source file again.
- Corrections by the user are appended as new LINK or FLAG lines. Where two LINK lines give the same relation between the same item and evidence, they count once.

## Example

All values below are invented for illustration.

    SCAN | 2026-11-24 | (path of the source folder) | 1
    ITEM | I-0001 | Television | Norvik | NV-55Q2 | - | living room | 2026-11-24
    ITEM | I-0002 | Soundbar | Norvik | NB-210 | - | living room | 2026-11-24
    EVID | E-0001 | invoice | (path of the invoice file) | (checksum) | 2025-12-18 | Hallam Electrics | 848.00 | EUR | NV-55Q2 / NB-210 | - | extract
    LINK | I-0001 | proof-of-purchase | E-0001 | model-exact | 649.00
    LINK | I-0002 | proof-of-purchase | E-0001 | model-exact | 199.00
    FLAG | E-0001 | warranty-end | 2027-12-18
    SCAN | 2026-11-30 | (path of the source folder) | 1
    EVID | E-0002 | label-photo | (path of the label photo) | (checksum) | 2026-03-02 | - | - | - | NV-55Q2 | SN48A1173 | ocr
    LINK | I-0001 | label-of | E-0002 | model-exact | -
    ITEM | I-0001 | Television | Norvik | NV-55Q2 | SN48A1173 | living room | 2026-11-30

The lines after the second SCAN line come from a later refresh: a label photo matched the television by model, and a newer ITEM line for `I-0001` records the serial that was unknown before. One invoice proves two purchases, each with its own line amount.
