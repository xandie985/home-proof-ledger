**Invalid: not a Skill result.** First attempt at exp2 (same Skill and settings as exp2-think-off-fixes), with both runs sent to the remote server (port 1111) at the same time, one per slot.

Both runs stopped in request 1 and request 3 with `Context size has been exceeded` at about 16k prompt tokens each. The server reports 4 slots of 32,768 tokens, but its slots share one 32,768-token KV cache, so two runs at once each get about half. In exp1 a single run on the same server peaked at 30.7k without error. No ledger was written, so neither run could be scored.

Lesson: at a 32k context, each server holds one run at a time. `run_queue.py` now defaults to one slot per server. exp2 was re-run as `exp2-think-off-fixes`.
