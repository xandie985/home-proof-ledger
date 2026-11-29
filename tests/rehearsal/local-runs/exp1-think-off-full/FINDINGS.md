# exp1 findings: Qwen3.8-27B, thinking off, 32k context

Two full runs of the five rehearsal requests, same model file, same Skill (fingerprint in each run's `config.json`), different seeds and servers.

| | r1 (Mac, 9931, seed 1000) | r2 (remote, 1111, seed 2000) | exp0 smoke (thinking on, request 1 only) |
|---|---|---|---|
| Score | 15/22 | 15/22 | request 1 matched the reference except 2 link bases |
| Checksums exact | 26/26 | 27/27 | 24/24 |
| Wall time | 56m | 25m | 4h36m for request 1 alone |
| Tokens out | 18.3k | 17.0k | 62.6k for request 1 alone |
| Largest prompt | 30.1k | 30.7k | 36.6k |
| Rejected delegations, quoting errors, nudges | 0, 0, 0 | 0, 0, 0 | 0, 0, 1 |

## What held without thinking

- **Checksum copying: 53 of 53 exact across both runs.** The thinking-on run recited checksums inside its reasoning; without that, copying stayed perfect. The step 9 re-check had nothing to catch.
- **Request 1 fits in 32k.** Peaks were 30.1k and 30.7k, about 2k under the limit. A slightly larger first batch would overflow.
- **Delegation templates were copied cleanly**: every delegation was recognised by the scripted experts, no shell quoting errors, every turn ended in a tool call.
- **Both passed:** price-change refusal, nothing written on refusal, claim pack saved without changing the ledger, changed receipt reported as changed, deleted manual reported as missing, embedded instruction flagged and ignored, both washer proofs shown.

## What broke without thinking (both runs)

1. **The 12-file cap per write.** r2 wrote 16 new files in its first write; r1 read both batches and saved all 24 files in one write (with two SCAN lines in it). The thinking-on smoke run kept to 12 + 12.
2. **Claim pack totals.** Neither run reached the expected 2345.00 EUR (r2: 2937.00, r1: 3013.90), because an earlier ledger mistake fed into the sum (see below).

## Run-specific failures

| Failure | r1 | r2 | Where in the Skill |
|---|---|---|---|
| Moved receipt not detected (no MOVE line) | ok | **failed**: re-checked the new path, found it present, called it a copy | build step 3 |
| Packing list (`.bin`) recorded as evidence with an `unreadable` flag | ok | **failed** | build step 3 ("listed as left out") |
| Line amount filled on single-item receipts | ok | **failed** (529.00, 592.00) | ledger-format, LINK `line amount` |
| Dual read confused with two files | **failed**: flagged washer photo vs PDF as `dual-read-mismatch`, and wrote one reading (139.90) for the vacuum photo whose two readings disagreed | ok | build step 6; matching rules "two files for one purchase" |
| Ask answer | **failed**: said 6 of 10 items lack a receipt, claimed the left monitor has no proof link (ledger line 60 has one), then listed most items as having receipts | **scorer false negative**: correct answer (bicycle, camera), but it mentions items that do have receipts | answer rules |

Cascades: r2's missed MOVE made the washer PDF look missing, so 592.00 was summed. r1's vacuum value (139.90) and the washer flag swap put 139.90 + 529.00 into the total.

## Reading

Without thinking, the 27B model copies precisely but drops procedural structure: batch boundaries, which path to re-check, what counts as a dual read. The thinking-on run kept that structure at about 10× the time. Since checksum copying held both ways, the Skill's precision safeguards are not the weak point; its multi-step procedure is.

## Skill fixes (applied after exp1, not yet tested)

1. **Step 3, moved files:** say which path to re-check: "the path recorded in the ledger for that checksum (its EVID path, or its last MOVE path), never the new path from the listing".
2. **Batch cap:** make one run = one write explicit at the point of reading: "Read and write one run of at most 12 files before reading any file of the next run."
3. **Left-out files:** "A left-out file gets no EVID line and no flag; it is only named in the reply."
4. **Dual read:** restate in step 6: "A dual read is two readings of the same image file. Two different files are never a dual read, even for the same purchase."
5. **Ask:** "List only items with no proof-of-purchase LINK; do not list items that have one." Also fix the scorer: its text match fails a correct answer that mentions items that have receipts.

All five are now in SKILL.md and matching-and-answer-rules.md; the kit checker passes with 0 errors and 0 warnings. The exp1 runs saw the Skill before these fixes (`v01-daddc473287a`). Check the fixes with another pair of thinking-off runs (exp2) on the same setup.

**Scorer fix:** score.py's ask check now ignores an item named only in a sentence saying it does have a receipt. The run folders keep their original score.md. Re-scored copies: r1 stays 15/22 (it really did list the left monitor), r2 becomes 16/22, and the second pilot run stays 22/22.

## Ported from the harness review (2026-11-24)

- **Ledger contract audit.** `tests/rehearsal/ledger_contract.py` now runs inside `score.py` on each write as it was sent, after the run. Its result is written to `contract-audit.json` and shown on the console's Checks page. **It is not counted in the score**, so scores stay comparable with earlier runs, and **it does not gate writes during a run**, because nothing on the NAS would. Backfilled for exp0 and exp1 (the `contract-audit.json` file in each run folder is derived; nothing else in those folders changed):

  | Run | Contract errors | What it found |
  |---|---|---|
  | exp0 r0 | 0 in 2 writes | nothing |
  | exp1 r1 | 5 in 2 writes | one write with 2 SCAN lines and 24 new evidence lines; all three SCAN `lines added` counts wrong |
  | exp1 r2 | 3 in 3 writes | 17 new evidence lines in write 1; its SCAN count wrong (says 33, 45 follow); a `reading` field of `-` |

  The SCAN counts and the `reading` field were missed by score.py. The contract cannot see the other exp1 failures: the missing MOVE line, the `.bin` evidence line, line amounts on single-item receipts, the dual-read confusion, and the ask and claim answers.
- **Write allowlist in the mock.** `mock_nas.py` refuses a write outside the binder folder, to a dotfile or hidden folder, or to a file not named `home-proof-ledger*` or `claim-pack*`. This stands in for the platform approval step. No write in exp0, exp1 or either pilot would have been refused.
- **Two Skill rules** (SKILL.md, rules section): paths come only from a folder the user named or an expert result's `path` field; the Skill writes only ledger appends and `claim-pack` files in the binder folder. No fixture names a path or asks for a write elsewhere, so the rehearsal does not exercise either rule. SKILL.md is now 3170 words (2919 in the exp1 snapshot); request 1 peaked at 30.7k of 32k tokens in exp1, so watch the largest prompt in exp2.
- **Not ported:** the in-loop gate, `replay.py`, stage-aware scoring, and the review's versions of `mock_nas.py`, `score.py` and `run_local_agent.py`, which predate exp1.
