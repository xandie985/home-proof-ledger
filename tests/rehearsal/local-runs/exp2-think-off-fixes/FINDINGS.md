# exp2 findings: the five fixes, thinking off, 32k context

Same setup as exp1, with the Skill fixes listed in [ABOUT.md](ABOUT.md). Runs went through `run_queue.py`, one per server: r1 on the remote server (1111), r2 on the Mac (9931). A first attempt with both runs on the remote server ran out of context because its slots share one cache. It is kept unscored in `../exp2a-invalid-shared-kv/`.

| | exp1 r1 (Mac) | exp1 r2 (remote) | **exp2 r1 (remote)** | **exp2 r2 (Mac)** |
|---|---|---|---|---|
| Score | 15/22 | 16/22 (re-scored) | **19/22** | **14/22** |
| Contract errors (audit) | 5 in 2 writes | 3 in 3 writes | 4 in 3 writes | 5 in 4 writes |
| Checksums exact | 26/26 | 27/27 | 26/26 | 27/27 |
| Largest prompt | 30.1k | 30.7k | **32.9k: overflow** | 31.7k |
| Wall time | 56m | 25m | 26m | 54m |
| Quoting errors, nudges | 0, 0 | 0, 0 | 0, 0 | 2, 0 |

## The fixes, failure by failure

| Failure in exp1 | Fix | exp1 r1 | exp1 r2 | exp2 r1 | exp2 r2 | Reading |
|---|---|---|---|---|---|---|
| Moved receipt not found (no MOVE line) | 1 | ok | fail | ok | ok | held |
| Packing list `.bin` recorded as evidence | 3 | ok | fail | ok | ok | held |
| More than 12 new files in one write | 2 | fail (24) | fail (17) | **fail (18)** | **fail (13: split 11 + 13)** | **did not work** |
| Dual read (vacuum photo needs `-` and a flag; washer PDF vs photo is not one) | 4 | fail | ok | ok | fail (wrote 189.90, no flag) | noise |
| Ask: name only items without a receipt | 5 | fail | ok | **fail**: said all 11 items have one | ok | noise |
| Claim totals 2345.00 EUR | (cascade) | fail | fail | **ok** | fail | follows the ledger |

With two runs per setup, a fix that holds in one run and fails in the other tells us nothing either way. Fixes 1 and 3 held in all four places they could fail after the fix (2 of 2 runs). Fix 2 is the only clear result, and it is negative.

## Systematic failures (every run, before and after the fixes)

1. **Line amounts on single-item receipts: 4 of 4 runs.** Every run writes the printed amount (529.00, 592.00, 1129.00, 219.00, 159.00, 780.00) where `ledger-format.md` asks for `-` because "the receipt covers one item". The same sentence defines the line amount as the amount printed on the item's own line, and a single-item receipt has one. The model's reading is harmless: the price rule gives the same value either way. **Candidate:** drop the single-item clause and update the reference and scorer, rather than fight it.
2. **SCAN `lines added` count: wrong in 9 of 12 writes across exp1 and exp2.** Counting lines is arithmetic the model does not do reliably without thinking. The scorer did not check this; the contract audit does. **Candidate:** drop the count from the SCAN line, or accept it as informational.
3. **The 12-file cap.** Prose did not change it (see above). r2 tried to split but counted 11 and 13. **Candidate:** move the cap into a delegation (for example, the listing step returns the files oldest first and the run takes the first 12 paths as given), or reconsider the cap.

## Context: now over the limit

- **exp2 r1 overflowed at 32,925 of 32,768 tokens**, at the end of request 1, after both of its writes. It lost only the final reply, so it still scored 19/22, but on a NAS with a hard 32k limit request 1 would fail.
- exp2 r2 peaked at 31.7k, about 1k under.
- SKILL.md grew from 2919 to 3170 words between exp1 and exp2. In exp1 both runs stayed under 31k.
- **This is now the first thing to fix.** Ways to cut it: trim SKILL.md back under its exp1 size; move rarely used parts into `references/`; or end request 1 after one 12-file run and let the user ask again, instead of carrying on in the same conversation. The request text in `mock_nas.py` asks for the latter ("carry on with further runs until none are new").

## New failures in exp2 r2 (one run each, possibly noise)

- A byte-identical copy (`receipt-laptop-copy.pdf`, same checksum as E-0015) was recorded as new evidence and linked. Step 3 says a copy adds nothing.
- After a write, the model appended a FLAG-only write (no SCAN) claiming a checksum mismatch on the lamp receipt. The two checksums in the flag text are the same.
- The claim pack was saved twice.

This run also came closest to the context limit (31.7k), which may have played a part.

## Reading

The fixes that name a concrete action (which path to re-check, what to leave out) held. The fix that asks the model to keep a count while it works (12 files per run) did not, and neither does the SCAN line count. Without thinking, this model copies and follows named steps well, but does not keep counts across a long turn. The longer Skill pushed request 1 past 32k. More rules in prose now cost context the Skill does not have.

## Suggested order

1. Get request 1 under about 30k: trim SKILL.md, and consider one 12-file run per request.
2. Drop the single-item clause for line amounts (reference and scorer change, no extra Skill words).
3. Drop or relax the SCAN line count, and move the 12-file cap into a delegation if it is kept.
4. Re-run (exp3) with at least 3–4 runs per setup, so single-run noise can be told apart from real effects.
