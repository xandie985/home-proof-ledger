Same setup as exp1 (all five rehearsal requests, thinking **off**, Qwen3.8-27B UD-Q4_K_XL, 32,768-token context, seeds 1000 and 2000), with the Skill changed after exp1. Question: do the five fixes remove the failures exp1 found, and does request 1 still fit in 32k with the longer Skill?

Skill changes since exp1 (SKILL.md 2919 → 3170 words; exact text: `v02-d34d9b83e631`, against exp1's `v01-daddc473287a`):

1. Moved files: re-check the path the ledger records for a checksum (last MOVE, else EVID), never the new path from the listing.
2. One run reads at most 12 new files and ends with its own write before any file of the next run is read.
3. Files that are neither images nor documents get no EVID line and no flag; they are only named in the preview and reply.
4. A dual read is two readings of one image file; a PDF and a photo of the same purchase are never a dual read.
5. "Which items lack a receipt": check each item id against every LINK line and name only the items with no proof-of-purchase link.
6. Two safety rules: delegation paths only from user-named folders or expert `path` fields; writes only as ledger appends and `claim-pack` files in the binder folder. No fixture exercises them.

Harness changes since exp1: score.py's ask check no longer fails an answer for naming items that do have receipts (exp1 r2 re-scores 15 → 16/22); the ledger contract audit runs after each run (not counted in the score); the mock refuses writes outside the binder folder.

Runs go through `run_queue.py`: both endpoints serve the same model file, so a run takes whichever server is free (remote 1111 first, then Mac 9931, one run each at a time). The server a run used is in its folder name and is not a variable. A first attempt that put both runs on the remote server at once ran out of context, because its slots share one 32k cache; it is kept, unscored, in `exp2a-invalid-shared-kv/`.

Findings: [FINDINGS.md](FINDINGS.md).
