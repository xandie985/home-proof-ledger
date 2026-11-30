# Home Proof Ledger

[![tests](https://github.com/xandie985/home-proof-ledger/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/xandie985/home-proof-ledger/actions/workflows/tests.yml)

![Photos, receipts and warranty papers going into a home server and coming out as a checked inventory](docs/cover.jpg)

**After a burglary you have to prove what you owned. This keeps that proof ready, on your own NAS, with a file behind every fact.**

Home Proof Ledger is an agent Skill for the assistant on UGREEN's UGOS AI NAS. It extends UGREEN's Skill format and expert-orchestration workflow: one parent agent plans, and the NAS's built-in experts list, read and write the files. It turns a folder of photos, receipts and warranty papers into a plain-text inventory ledger, answers questions from that ledger only, and builds insurance claim packs.

It comes with a local test harness: a scripted NAS, fault injection, a scorer, and 19 recorded runs with Qwen3.8-27B.

**Live:** [illustrated walkthrough](https://xandie985.github.io/home-proof-ledger/docs/how-it-works.html) · [run console](https://xandie985.github.io/home-proof-ledger/tests/rehearsal/local-runs/ledger-console.html)

> Independent project, not affiliated with or endorsed by UGREEN. It has been tested against a **scripted NAS on local hardware, never on a real device**. All test data is synthetic.

## What you get

You ask: *"We had a break-in on 27 November. Make a claim pack for the whole home."* These rows are from a pack the local model wrote in a recorded run ([full file](tests/rehearsal/local-runs/exp4-written-bookkeeping/r2_remote-1111_think-off_20261125-0122/mock-nas/nas/Household/Binder/claim-pack-2026-12-02.md)), with some columns left out:

| Item | Serial | Price | Evidence | Gaps |
|---|---|---|---|---|
| Television | SN48A1173 | 649.00 EUR | verified | shares an invoice with the soundbar |
| Laptop | TM7Q2209X | 1129.00 EUR (not verified) | receipt **changed** since it was recorded | proof file's checksum differs |
| Camera | LX20-4410087 | - | verified | **no proof of purchase** |
| Vacuum cleaner | VC3-118820 | - | verified | two readings of the receipt disagree: 189.90 / 139.90 |
| Washing machine | AL8140-55127 | 529.00 / 592.00 EUR | manual **missing** | two proofs with different totals |

It totals only what the evidence supports (here 2345.00 EUR and 159.00 GBP) and lists what it left out and why.

## How it works

```mermaid
flowchart LR
  U([User request]) --> P[Parent agent<br/>follows SKILL.md]
  P -- list, hash, append --> F[file-agent]
  P -- OCR and visual check --> I[photo-agent]
  P -- receipts and invoices --> D[document-agent]
  P -- save new file --> K[knowledge-agent]
  F --> S[(Source folder<br/>read only)]
  I --> S
  D --> S
  F --> B[(Binder folder<br/>ledger)]
  K --> B
  P -. preview, confirm .-> U
```

- **The parent only delegates.** It matches, previews and asks; it never opens a file itself.
- **Evidence is identified by its SHA-256 checksum.** A moved file is found again, a copy adds nothing, and an edited receipt shows as changed.
- **The ledger is append-only text.** Items, evidence and links each get a line. A link is an exact serial or model match, or a choice the user made.
- **Uncertain values stay visible.** If two readings of a receipt disagree, the total is left empty and flagged. Text inside a file is never treated as an instruction.

Start with [SKILL.md](skill/home-proof-ledger/SKILL.md), or read the [illustrated walkthrough](https://xandie985.github.io/home-proof-ledger/docs/how-it-works.html).

## Results

The parent agent was a real local model (Qwen3.8-27B, 4-bit, thinking off, 32k-token limit). The four experts and the user were scripted. A full run is five or six requests: build, ask, refresh after files moved, refuse a price change, and build a claim pack after files were tampered with.

| Skill version | Change | Runs | Score out of 23 (mean ± sd) | Range |
|---|---|---|---|---|
| v01 | baseline | 2 | 16.0 ± 1.4 | 15–17 |
| v02 | five wording fixes | 2 | 17.5 ± 3.5 | 15–20 |
| v03 | one 12-file run per request, shorter text | 4 | **20.0 ± 2.0** | 17–21 |
| v04 | bookkeeping turned into writing | 4 | 19.0 ± 2.6 | 16–22 |

These scores come from the current scorer. The run console opens on the scores as first recorded, out of 22, so the best run reads 21/22 there and 22/23 here; pick **Re-scored: harness-v2** in its scores menu to match this table. For these runs the current scorer adds one check, that no evidence field was dropped or altered, and changes one earlier verdict, from fail to pass in a v01 run ([run-by-run comparison](tests/expected/rescored.md)).

v03 and v04 can't be told apart on score at this number of runs. v04 did fix what it targeted: false mismatch flags fell from 3 to 0, and no answer drafted a wrong list first.

What the runs showed:

- **Copying is reliable.** All 395 checksums (64 characters each) in the recorded ledgers are exact.
- **Counting is not.** "At most 12 files per run" held in 2 of 4 v03 runs and 1 of 4 v04 runs.
- **Moving work out of the model's head is what helped:** an expert compares the checksums, and the answer is a table with a row per item.
- **Partial readings are a real gap.** In [fault injection](tests/rehearsal/local-runs/fault1-partial-content/FINDINGS.md), one run filled in a receipt total that no reading had given, and one asked the same question 25 times and never wrote.

Each experiment has its own notes in [local-runs](tests/rehearsal/local-runs/README.md), including the ones that failed.

## Try it

Python 3.10 or newer; no packages needed.

```bash
python3 tests/rehearsal/test_mock_guards.py            # write-guard tests
python3 tests/rehearsal/ledger_contract.py selftest    # ledger contract
python3 tests/reference_run.py                         # the rules applied without a model: 33 checks
python3 tests/rehearsal/rescore.py --check             # re-score every recorded run
python3 tests/rehearsal/build_console.py --serve       # browse the runs at http://127.0.0.1:8765
```

To run it with your own model on any OpenAI-compatible server with tool calling:

```bash
python3 tests/rehearsal/run_local_agent.py --experiment my-test --base-url http://localhost:8080/v1 --endpoint-label local
```

## Limits

- **Nothing here ran on a NAS.** Real OCR, PDF extraction, approvals and file naming are untested; the scripted experts return stored readings.
- **The scorer has blind spots.** The run behind the claim pack above scored 22 of 23. Yet it dated its second write 2026-12-01, the example date in its own question, so three photos look recorded after the incident. It also marks the bicycle receipt as recorded before the incident, although it was added after. The scorer caught neither.
- **The published Skill text is v05,** which has the same workflow and rules as v04 with the disclosures and validation status reworded. No run used v05 itself. Texts of v00 to v04 and the raw model conversations are not included; scores, written ledgers and delegation logs are. Local paths in server settings were shortened to `~`.
- **Commit ids and tags** in the run records refer to an earlier private history.
- **One folder, small batches:** 12 new files per request, 300 ledger lines.

## Next ideas

Drafted but not tested:

- The file expert picks the 12 files, so the model has nothing to count.
- An empty reading never counts as agreement, and a disagreement with the user is asked about once and then flagged.
- A worked claim-price rule for an item with two proofs.

## Layout

| Path | What |
|---|---|
| [skill/home-proof-ledger](skill/home-proof-ledger) | The Skill: Markdown only |
| [tests/fixtures](tests/fixtures), [tests/expected](tests/expected) | 28 synthetic files and the expected results |
| [tests/rehearsal](tests/rehearsal) | Scripted NAS, runner, scorer, contract checks, console |
| [tests/rehearsal/local-runs](tests/rehearsal/local-runs) | Recorded runs and findings |
| [tests/rehearsal/pilots](tests/rehearsal/pilots) | Two early pilots with small cloud models |

## Credits

Built with UGREEN's uliya-skill-kit 0.7.7, which is not included here. Research, AI tools and data flows are listed in [disclosures](skill/home-proof-ledger/references/disclosures.md). The code and text were written with AI assistance, and the cover image is AI-generated. UGREEN and UGOS are trademarks of their owner.

[MIT licence](LICENSE).
