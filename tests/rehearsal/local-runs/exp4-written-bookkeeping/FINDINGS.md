# exp4 findings: turning bookkeeping into writing

Four runs, thinking off, in parallel on the remote server (1111), each capped at 32,768 tokens by the runner. Changes since exp3 are in [ABOUT.md](ABOUT.md).

| | r1 | r2 | r3 | r4 | exp3 (r1–r4) |
|---|---|---|---|---|---|
| Score | 19/22 | **21/22** | 16/22 | 17/22 | 16, 20, 20, 20 |
| Contract errors (audit) | 3 | 0 | 1 | 1 | 1, 0, 0, 3 |
| Checksums exact | 26/26 | 26/26 | 26/26 | 26/26 | 104/104 |
| Largest prompt | 25.8k | 28.0k | 30.4k | 29.7k | 33.1k over, 23.9k, 27.4k, 23.1k |
| New files in request 1 | 14 | 12 | 24 | 22 | 16, 12, 12, 13 |
| Bogus `uncertain-value` flags | 0 | 0 | 0 | 0 | 2, 0, 1, 0 |

Mean score 18.25/22 (exp3: 19.0). With four runs per setup, a difference of one point is within the run-to-run spread (exp3 ranged 16–20, exp4 16–21).

## The three fixes

| Fix | Result | Evidence |
|---|---|---|
| 1. Ask answer as a per-item table | **worked** | All four tables are correct (bicycle and camera `none`, every other item with its evidence ids), and no answer drafts a wrong list and then says "Wait" (exp3: 4 of 4 did). The scorer still failed r3 and r4. r3 added clearly labelled notes on the flagged vacuum and washer receipts, which the text match reads as naming them. r4 put the vacuum and washer in the same bullet list as the bicycle and camera before concluding "strictly speaking" only the two lack a receipt, which is a muddled answer. |
| 2. File expert compares checksums | **worked** | 0 bogus `uncertain-value` flags in four runs (exp3: 3 in two runs, which broke one claim total). |
| 3. Written list of the run's files | **did not work** | Every run wrote the line, but r4 wrote "1-11, 13-21 (12 files)", which is 20 files. r3 wrote "1-11" and then sent all 24 files. r1 took 14. Only r2 kept to 12 (1 of 4; exp3: 2 of 4). Ranges hide the count, and the line does not bind what follows. |

## What the 12-file cap now costs

With one run per request and the shorter Skill, request 1 fits even when the cap breaks: r3 read 24 files in request 1 and peaked at 30.4k. That is still under 32k but only 2.3k away, against 23–27k for runs that kept the cap. Checksums stayed exact in the 24-file writes too. So the cap is still what keeps a safe margin, but breaking it no longer means overflow on this fixture.

## Remaining failures

| Failure | Runs | Note |
|---|---|---|
| Washer: two proofs of purchase with different totals (PDF 529.00, photo 592.00) | r2 (basis), r3 (flagged the photo and PDF as a dual-read mismatch), r4 (basis `user-confirmed`; the claim pack shows only 592.00) | The fixture with the most rules on it (two files, one purchase, different totals) fails in a different way in each run |
| Claim totals | r3, r4 | r3: the washer confusion. r4: the TV, soundbar and monitors treated as shared receipts, although each has a line amount, so they are left out of the total |
| Monitors linked `model-exact` (two items share the model) | r1 | the contract audit flags it as `basis-ambiguous` |
| 12-file cap | r1, r3, r4 | see above |

## Reading

Fixes that move the work out of the model's head held: the table answer and the expert comparing checksums. A written line the model has to count did not. Without thinking, this model neither counts ranges reliably nor treats its own line as binding. What still fails is rule density on one fixture (the washer), and the claim pack's price rule, which fails in a different place in each run.

## Options for the 12-file cap

1. Keep the rule and accept that it breaks in about half the runs. Request 1 still fits, at about 30k.
2. Use thinking for the two build requests only. The exp0 thinking-on smoke run kept 12 + 12, but was about 10× slower, and whether the device's assistant thinks is not known.
3. Cap by construction: at most one photo delegation of 8 images and one document delegation of 4 per request. The cap of 10 images per photo delegation was also broken once in exp3 and once in exp4, so this may only move the problem.
