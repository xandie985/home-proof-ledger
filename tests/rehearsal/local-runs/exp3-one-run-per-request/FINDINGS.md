# exp3 findings: one run per request, shorter Skill, no counting traps

Four runs, thinking off, all in parallel on the remote server (1111), each capped at 32,768 tokens by the runner. Changes since exp2 are in [ABOUT.md](ABOUT.md).

| | r1 | r2 | r3 | r4 | exp2 (r1, r2) |
|---|---|---|---|---|---|
| Score | 16/22 | **20/22** | **20/22** | **20/22** | 19, 14 |
| Contract errors (audit) | 1 | **0** | **0** | 3 | 4, 5 |
| Checksums exact | 26/26 | 26/26 | 26/26 | 26/26 | 26/26, 27/27 |
| Largest prompt | **33.1k: over** (request 1) | 23.9k | 27.4k | 23.1k | 32.9k over, 31.7k |
| New files in request 1 | 16 | 12 | 12 | 13 | 18, 11 + 13 |
| Wall time (4 in parallel) | 47m | 46m | 43m | 46m | 26m, 54m (alone) |

Mean score 19.0/22 (exp2: 16.5; exp1: 15.5).

## What the changes did

- **Context:** with one run per request, three of four runs peaked at 23–27k, 5–9k under the limit. The one overflow (r1) came from reading 16 files in request 1. **The 12-file cap is now what keeps request 1 inside 32k.**
- **12-file cap:** held in 2 of 4 runs (exp1 and exp2: 0 of 4). The numbered listing helped but did not settle it: r4 took 13, r1 took 16.
- **SCAN count dropped:** contract errors fell from 3–5 per run to 0, 0, 1, 3. What remains: the cap (r1, r4) and two `shown-in` links written `model-exact` (r4).
- **Line amounts:** no failures (4 of 4 failed before the rule change).
- **Coffee label basis:** 3 of 4 `model-exact` after the one-sentence rule (1 of 4 before).
- **Held from exp2:** MOVE line 4/4, `.bin` left out 4/4, vacuum dual read 4/4, checksums 104/104, price refusal 4/4, claim pack without a ledger change 4/4.

## Remaining failures

| Failure | Runs | Cause |
|---|---|---|
| Ask answer thinks aloud | 4 of 4 (scorer failed r2, r3) | Every run drafts a list in the reply, writes "Wait — let me re-check", then gives the right list. The final list is right in 4 of 4, but the user reads a wrong first draft. Without a thinking channel, the reply is where the model reasons. |
| Bogus `uncertain-value` flags | r1 (2), r3 (1); exp2 r2 (1) | Step 9 asks the model to compare 64-character checksums by eye; it reports a mismatch where there is none (`checksum_wrong` is 0 in every run). In r1 the bogus flags then marked the monitors and washer as not verified, so the claim totals were wrong. |
| Claim totals | r1, r2 | r1: the bogus flags above. r2: the washer PDF was re-checked at its old path and reported missing, although the ledger has its MOVE line. |
| 12-file cap | r1 (16), r4 (13) | see above |
| One-offs | r1 | created the desk lamp item the user declined; sent one photo delegation of more than 10 images |

## Reading

Removing the counting traps worked; asking the model to count, compare long strings or reason silently does not. The three failures that still repeat have the same shape: the model is asked to do bookkeeping in its head (pick 12 files; compare checksums; check every item before answering). The fix that worked in exp2 and exp3 is to turn that bookkeeping into something written: a numbered list, a fixed format, or a job for an expert.

## Candidate fixes for exp4

1. **Ask answers as a table.** For "which items lack a receipt", answer with one row per item and its proof-of-purchase link (or none), then the items without one. The check becomes the answer instead of a draft followed by "Wait".
2. **Let the expert compare checksums.** The re-check delegation sends each path with its recorded checksum and asks the file expert whether the current checksum equals it. The model then copies `matches` or `differs` and never compares hex strings. This should remove the bogus flags and the claim totals they break.
3. **Make the 12 files a written list.** Before the photo delegation, the preview or the first delegation names the 12 numbers chosen from the listing. Alternatively, cap the reading delegations so that 12 is reached by construction (for example, at most 8 images and 4 documents per request). That needs more "continue" requests in the mock.
4. **Claim re-check at the current path:** say in claim step 3 that the current path is the last MOVE path (r2 only; may be noise).
