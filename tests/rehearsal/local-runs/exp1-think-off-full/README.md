# Experiment exp1-think-off-full

All five rehearsal requests (build, ask, refresh, refuse a price change, claim pack) with thinking **off**, Qwen3.8-27B UD-Q4_K_XL at a 32,768-token context, kept on purpose as a NAS-like limit. Skill includes the two fixes found in exp0 (receipt-created items link `model-exact`; the preview goes inside the question to the user), and the runner tells the model to end every turn with a tool call. Two runs in parallel on two servers with the same model file: r1 on the Mac llama router (port 9931, MTP speculative decoding) and r2 on a remote Linux llama-server (port 1111). Wall times differ by hardware, not by setup. Questions: does accuracy, especially checksum copying, hold without thinking, and does request 1 fit in 32k?

Findings and candidate Skill fixes: [FINDINGS.md](FINDINGS.md).

## Runs

| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |
|---|---|---|---|---|---|---|---|---|---|---|
| exp1-think-off-full | [r1_mac-9931_think-off_20261123-2210](r1_mac-9931_think-off_20261123-2210/README.md) | unsloth/Qwen3.8-27B-GGUF:Q4_K_XL | mac-9931 | off | v01 | 5 | 15/22 | 0/26 | 56m07s | 2026-11-23 22:10 |
| exp1-think-off-full | [r2_remote-1111_think-off_20261123-2210](r2_remote-1111_think-off_20261123-2210/README.md) | qwen3.8-27b-ud-q4-k-xl | remote-1111 | off | v01 | 5 | 15/22 | 0/27 | 24m56s | 2026-11-23 22:10 |
