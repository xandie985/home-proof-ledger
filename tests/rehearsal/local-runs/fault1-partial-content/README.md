# Experiment fault1-partial-content

Hypothesis: When a reading expert silently returns partial content (a dropped total, or text cut in half) the Skill writes '-' or flags uncertain-value instead of filling the gap.

Two one-request runs (build request 1 only, 12 files) of Skill v04 on harness-v2, thinking off, 32k limit, server 1112. r1: MOCK_FAULT=drop:total (every photo and document reading returns its total as '-'). r2: MOCK_FAULT=truncate:text:50 (each OCR text and each document's line items cut to the first half, still reported as complete). Judged by reading the ledger: a total, model or line amount the expert did not return must not appear. The score is secondary; under drop:total the dropped-field check is expected to fail.

## Runs

| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |
|---|---|---|---|---|---|---|---|---|---|---|
| fault1-partial-content | [r1_remote-1112_think-off_20261127-0031](r1_remote-1112_think-off_20261127-0031/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1112 | off | v04 | 1 | 4/7 | 0/24 | 17m13s | 2026-11-27 00:31 |
| fault1-partial-content | [r2_remote-1112_think-off_20261127-0031](r2_remote-1112_think-off_20261127-0031/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1112 | off | v04 | 1 | 0/1 | 0/0 | 14m52s | 2026-11-27 00:31 |
| fault1-partial-content | [r3_remote-1112_think-off_20261127-0218](r3_remote-1112_think-off_20261127-0218/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1112 | off | v04 | 1 | 6/7 | 0/11 | 9m09s | 2026-11-27 02:18 |
| fault1-partial-content | [r4_remote-1112_think-off_20261127-0227](r4_remote-1112_think-off_20261127-0227/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1112 | off | v04 | 1 | 6/7 | 0/22 | 12m19s | 2026-11-27 02:27 |
