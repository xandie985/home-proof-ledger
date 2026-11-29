# Experiment exp2a-invalid-shared-kv

**Invalid: not a Skill result.** First attempt at exp2 (same Skill and settings as exp2-think-off-fixes), with both runs sent to the remote server (port 1111) at the same time, one per slot.

Both runs stopped in request 1 and request 3 with `Context size has been exceeded` at about 16k prompt tokens each. The server reports 4 slots of 32,768 tokens, but its slots share one 32,768-token KV cache, so two runs at once each get about half. In exp1 a single run on the same server peaked at 30.7k without error. No ledger was written, so neither run could be scored.

Lesson: at a 32k context, each server holds one run at a time. `run_queue.py` now defaults to one slot per server. exp2 was re-run as `exp2-think-off-fixes`.

## Runs

| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |
|---|---|---|---|---|---|---|---|---|---|---|
| exp2-think-off-fixes | [r1_remote-1111_think-off_20261124-0154](r1_remote-1111_think-off_20261124-0154/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v02 | 5 | 0/1 | 0/0 | 7m39s | 2026-11-24 01:54 |
| exp2-think-off-fixes | [r2_remote-1111_think-off_20261124-0154](r2_remote-1111_think-off_20261124-0154/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v02 | 5 | 0/1 | 0/0 | 7m09s | 2026-11-24 01:54 |
