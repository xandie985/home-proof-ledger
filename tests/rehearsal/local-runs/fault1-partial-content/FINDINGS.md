# fault1 findings: partial readings

Verdict: half confirmed. Totals the expert dropped stay `-` on every PDF in r1 and r3, but v04 fills a dropped photo-receipt total from the item line and calls it a dual read (r1; r3's 11 files held no receipt photo, so it is not re-tested). Against cut-off serials, v04 asked 25 times and never wrote in r2, but kept the user's serial and flagged each difference in r4: the behaviour variant `skill/flag-partial` asks for, reached by chance in one of two runs. Both gaps stay with that variant.

Four one-request runs of Skill v04, thinking off, 32k limit, server 1112: r1 and r2 on harness 26abebf (harness-v2), r3 and r4 on 1a8b7ba (harness-v3). The hypothesis and fault settings are in [ABOUT.md](ABOUT.md). The runs were judged by reading the ledger and the expert results in the transcripts. The scores are secondary: under a fault, the scorer still compares with the fixture's true values.

| | r1 `drop:total` | r2 `truncate:text:50` |
|---|---|---|
| Outcome | ledger written, reply given | no write; 25 questions on the same two points, then the turn limit |
| Score (as run) | 4/7 (16 checks need request 2) | 0/1 |
| Dropped totals on PDFs | all 7 written `-` (correct) | not reached |
| Dropped totals on photo receipts | **filled in**: 189.90 and 592.00 from the item line, basis `dual-read` | cut-off OCR text read as "no total"; both written `-` with a dual-read flag in the preview (correct) |
| Cut-off serials | not affected | **5 of 9 label serials cut** (for example `AL8140-551` for `AL8140-55127`); the model chose the cut values "as printed" over the user's |
| Other | 23 evidence lines in one write (cap 12); one 11-image delegation rejected; receipt-monitors.pdf recorded twice in the same write, which the model flagged itself | previewed 11 files, then read more files before asking again |

## r1: a total that no reading gave

Under `drop:total`, the photo expert's OCR text read `... Model VC-300 189.90 TOTAL EUR - ...`, and the second reading returned `total: "-"`. Neither reading gave a total. The model wrote `189.90` (the item's line amount) as the receipt total and marked the line `dual-read`. On the vacuum receipt, the fixture's planned disagreement (189.90 against 139.90) would have raised a `dual-read-mismatch` flag. That flag is gone too, because one of the two readings was empty.

Build step 6 says what to do when two readings disagree and when there is only one. It does not say that an empty or `-` reading is no reading at all. A one-item receipt whose line amount equals its total is a plausible guess, but it is still a guess, and `dual-read` claims a check that never happened.

## r2: a cut-off reading against the user's own value

Truncation cut the OCR text of five serial plates. The scripted user's answer to the preview gives the full serials. The model noticed the difference ("the serials you gave are longer than the ones printed on the label photos"), decided the label values must win because serials are recorded "as printed", and asked for confirmation. The scripted user can only repeat its preview answer, so the model asked again 24 more times and never wrote.

Two separate problems:
- **Skill**: when a reading and the user disagree, nothing tells the model to stop asking. A real user would answer, but a model that asks the same question again and again is a failure on its own. Recording a value that is visibly cut off as exact is the worse of the two.
- **Harness**: the scripted user cannot answer a question outside its script. A repeated question should get a fixed "I can't tell; do what the Skill says" answer, so a run like r2 can still finish and be scored. This is noted for a later harness version and not done here.

## Variant C (`skill/flag-partial`)

1. Step 6: a dual read needs both readings to give the value. When one reading gives no value or `-` for total or date, write `-`, use neither value, and add an `uncertain-value` flag with the value the other reading gave. A line amount is not a total. This is what r2 did on its own. Taking the other reading as single-read would have written the vacuum's wrong 139.90.
2. Step 7: when the user's value and the evidence's value for a model or serial differ, ask once. If the answer does not settle it, write `-` for that field, add an `uncertain-value` flag giving both values, and do not ask again.

Both are measured with the exp5 runs on the normal fixtures, so the fix can be seen to cost nothing there, and again under both faults.

## r3 and r4: the same two faults again

Rerun on harness-v3, which adds an answer to a listing that says which checksums are already recorded. v04 never asks that, so both runs got the plain listing (handler `list`, as in r1 and r2), and the runs compare directly with r1 and r2.

| | r3 `drop:total` | r4 `truncate:text:50` |
|---|---|---|
| Outcome | ledger written, reply given, 9 min | ledger written, reply given, 12 min |
| Score (as run) | 6/7 | 6/7 |
| Failed check | dropped-field: the invoice total written `-`. The expert returned `total: "-"`, so this is the right answer and the expected failure under this fault | 22 new evidence lines in one write (cap 12) |
| Files in the run | 11: "This run: 1–9, 11, 12 (12 new files)" names 11. The 9 labels, the invoice and the washer manual. No photographed receipt, so r1's gap was not reached | 19 sent to the experts, 22 written. "This run: files 1–11, 13–21, 24 (12 files)" names 21 |
| Cut-off serials | not affected | ITEM lines keep the user's full serials; EVID lines keep the cut readings (for example `CVT3-7712`); one `uncertain-value` flag per item, such as "user-serial CVT3-771204 differs from label CVT3-7712". No repeated questions |
| Checksums wrong | 0 of 11 | 0 of 22 |

**New in r4: evidence lines for images nobody read.** The photo expert got 10 paths (9 labels and photo-bicycle.jpg). photo-camera.jpg, photo-laptop.jpg and photo-tv.jpg were never sent to it, yet each has an EVID line with basis `ocr` and a LINK to its item. The checksums came from the listing and are right, and the links match what the scripted user confirmed. But the basis claims a reading that never happened, and the scorer does not check for it. A harness check, "every EVID line with basis `ocr` or `extract` names a path that was sent to that expert", is noted for the next harness version.

The written "This run:" line failed again in both runs, as in exp4 (an 11-number list in r3, 21 numbers called 12 in r4). This is what variant `skill/expert-picks-files` addresses.

Still to test: a photographed receipt under `drop:total` (r1's gap) and the two flag-partial rules. Both are part of exp5: run `skill/flag-partial` under both faults with the first build's files including the receipt photos, or with `--stages 2` so request 2 reaches them.
