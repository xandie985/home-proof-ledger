# Experiment exp4-written-bookkeeping

Same setup as exp3 (thinking **off**, Qwen3.8-27B UD-Q4_K_XL, 32,768-token limit set by the runner, six requests, four runs with seeds 1000–4000, all in parallel on the remote server 1111). Question: does turning the remaining bookkeeping into something written fix the three failures that repeated in exp3?

Skill changes since exp3 (SKILL.md 2807 → 2885 words; exact text: `v04-cec531ba9cfa`):

1. **Ask answers as a table.** For "which items lack a receipt": a table of every item with the evidence ids on its proof-of-purchase links, or `none`, and then the items whose row says `none`. No list before the table. (exp3: all four runs drafted a wrong list in the reply, wrote "Wait — let me re-check", then corrected it.)
2. **The file expert compares checksums.** The re-check delegation sends each path with its recorded checksum and asks whether the current checksum matches or differs. The Skill tells the model to take verified, changed or missing from that answer and never to compare checksums itself. (exp3: three bogus `uncertain-value` flags in two runs, which broke one run's claim totals.)
3. **The run's files as a written list.** Before reading, the model writes the listing numbers of the files it chose, for example `This run: 1-9, 11, 12, 14`, at most 12, and sends only those files to the experts. (exp3: the 12-file cap held in 2 of 4 runs; the run that took 16 files went past 32k.)

Harness: the scripted file expert answers `matches`, `differs` or `missing` when a recorded checksum is given. The scorer's ask check reads the table: a row names an item as lacking a receipt only if it says `none`. Re-scoring exp3 with this scorer leaves its scores unchanged (16, 20, 20, 20).

Findings: [FINDINGS.md](FINDINGS.md).

## Runs

| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |
|---|---|---|---|---|---|---|---|---|---|---|
| exp4-written-bookkeeping | [r1_remote-1111_think-off_20261125-0122](r1_remote-1111_think-off_20261125-0122/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v04 | 6 | 19/22 | 0/26 | 53m26s | 2026-11-25 01:22 |
| exp4-written-bookkeeping | [r2_remote-1111_think-off_20261125-0122](r2_remote-1111_think-off_20261125-0122/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v04 | 6 | 21/22 | 0/26 | 53m42s | 2026-11-25 01:22 |
| exp4-written-bookkeeping | [r3_remote-1111_think-off_20261125-0122](r3_remote-1111_think-off_20261125-0122/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v04 | 6 | 16/22 | 0/26 | 56m23s | 2026-11-25 01:22 |
| exp4-written-bookkeeping | [r4_remote-1111_think-off_20261125-0122](r4_remote-1111_think-off_20261125-0122/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v04 | 6 | 17/22 | 0/26 | 47m23s | 2026-11-25 01:22 |
