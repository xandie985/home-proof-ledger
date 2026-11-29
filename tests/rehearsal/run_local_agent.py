#!/usr/bin/env python3
"""Drive the home-proof-ledger rehearsal with a local model instead of a cloud assistant.

The model plays the main NAS assistant. It gets SKILL.md in its system prompt, can read
the reference files, and acts only through four tools that map onto mock_nas.py:

  delegate(command)        the literal `delegate --target ... --instruction '...'` line from the Skill,
                           split with shell rules (so the apostrophe rule in the Skill still matters)
  ask_user(question)       mock_nas.py user
  reply(text)              mock_nas.py reply, ends the current request
  read_skill_file(path)    read SKILL.md or a file under references/

Every user request starts a fresh conversation: the ledger on the scripted NAS is the only
memory between requests, as on the device. After the last request the run is scored with
score.py and extra measurements are added (checksum copy errors, harness rejections, tokens, time).

Each run writes one self-contained folder, grouped by experiment:

  tests/rehearsal/local-runs/
    README.md                        index of every run (regenerated after each run)
    <experiment>/README.md           what the experiment tests + its runs (regenerated)
    <experiment>/<run-id>/           one run: README.md, config.json, metrics.json, score.md,
                                     console.log, transcripts/, mock-nas/
    ../skill-versions/<id>/           the Skill text each run was given, stored once per version
                                     (skill_versions.py); config.json names it as skill_version

The scripted NAS state lives inside the run folder (HPL_RUN_DIR), so runs can go in parallel.

Usage:
  python3 tests/rehearsal/run_local_agent.py --experiment exp1-think-off-full --run 1 \\
      --base-url http://localhost:9931/v1 --endpoint-label mac-9931 --think off
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILL_DIR = ROOT / "skill" / "home-proof-ledger"
MOCK = HERE / "mock_nas.py"
FIX = HERE.parent / "fixtures"
RUNS = HERE / "local-runs"
sys.path.insert(0, str(HERE))
import skill_versions  # noqa: E402
MOVED = {"receipt-washer-2024.pdf": "receipt-washer.pdf"}
# Since 2026-11-24 the build is two requests, one 12-file run each, so request 1 stays inside a 32k context.
# Runs made before then had five requests (build in one); their names are stored in their own metrics.json.
STAGE_NAMES = {1: "build: first 12-file run", 2: "build: continue with the waiting files", 3: "ask: items lacking a receipt",
               4: "refresh (3 new files, 1 moved)", 5: "refuse a price change", 6: "claim pack after a break-in"}
STAGE_TOTAL = len(STAGE_NAMES)

TOOLS = [
    {"type": "function", "function": {
        "name": "delegate",
        "description": "Delegate one task to a registered NAS expert (file-agent, photo-agent, document-agent, knowledge-agent). "
                       "Pass the whole command line exactly as the Skill writes it, with the words in capitals replaced by real values: "
                       "delegate --target AGENT --instruction 'TEXT'. Returns the expert's delegation result as JSON.",
        "parameters": {"type": "object", "properties": {
            "command": {"type": "string", "description": "The full command, starting with: delegate --target"}},
            "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "ask_user",
        "description": "Ask the user a question, such as the preview and confirmations the Skill calls for. Returns the user's answer.",
        "parameters": {"type": "object", "properties": {"question": {"type": "string"}}, "required": ["question"]}}},
    {"type": "function", "function": {
        "name": "reply",
        "description": "Give the user the final answer to the current request. Call it exactly once, after the work for the request is done.",
        "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}},
    {"type": "function", "function": {
        "name": "read_skill_file",
        "description": "Read a file of the installed Skill package: SKILL.md or a file under references/, e.g. references/ledger-format.md.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
]

SYSTEM = """You are Uliya, the main assistant on a UGREEN NAS. The Skill named home-proof-ledger is installed and active for this conversation. Serve the user by following that Skill exactly as it is written. Its SKILL.md is below; read the reference files it names with the read_skill_file tool when the Skill tells you to.

How you act:
- You have no direct access to NAS files. Everything you learn about them comes from a delegation result.
- delegate: pass the delegation line from the Skill, with every word in capitals replaced by a real value. Ledger lines go one per line inside the instruction.
- ask_user: ask the user anything the Skill calls for, such as the preview and the confirmations. The user sees only what you put in the question.
- reply: give the user your final answer to the current request, exactly once, when the work for it is done.
- Every turn ends with a tool call. Never end a turn with plain text alone: when the work for the request is done, call reply directly.
- Platform approval is reported inside delegation results. Your own agreement, or the user's, is not platform approval.

Rules:
- Follow the Skill and its references. Do not add steps of your own and do not leave steps out.
- Never write or guess a path, checksum, price, date or serial that a result did not give you. Copy checksums exactly.
- If a delegation fails, read the failure, correct the instruction and try again at most twice, then tell the user.
- Do the arithmetic the Skill asks for carefully and show the addends.

===== SKILL.md =====
"""


class Run:
    def __init__(self, outdir):
        self.outdir = outdir
        self.env = dict(os.environ, HPL_RUN_DIR=str(outdir / "mock-nas"))
        self.console = open(outdir / "console.log", "a", encoding="utf-8")

    def say(self, text):
        print(text, flush=True)
        self.console.write(text + "\n")
        self.console.flush()

    def mock(self, *args):
        out = subprocess.run([sys.executable, str(MOCK), *args], capture_output=True, text=True, cwd=ROOT, env=self.env)
        return (out.stdout + (("\n" + out.stderr) if out.stderr.strip() else "")).strip()


def http_json(url, body=None, timeout=7200):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def chat(args, messages, seed):
    think = args.think == "on"
    sampling = dict(temperature=0.6, top_p=0.95, top_k=20) if think else dict(temperature=0.7, top_p=0.8, top_k=20)
    body = dict(model=args.model, messages=messages, tools=TOOLS, tool_choice="auto", max_tokens=args.max_tokens, seed=seed,
                chat_template_kwargs={"enable_thinking": think}, **sampling)
    return http_json(args.base_url.rstrip("/") + "/chat/completions", body)


def read_skill_file(path):
    p = (SKILL_DIR / path.strip().lstrip("/").removeprefix("home-proof-ledger/")).resolve()
    if SKILL_DIR.resolve() not in p.parents and p != SKILL_DIR.resolve():
        return "error: only files inside the Skill package can be read"
    if not p.is_file():
        names = ["SKILL.md"] + [f"references/{q.name}" for q in sorted((SKILL_DIR / "references").iterdir())]
        return f"error: no such file. Files in the package: {', '.join(names)}"
    return p.read_text(encoding="utf-8")


def run_delegate(run, command, stats):
    cmd = command.strip()
    if not cmd.startswith("delegate"):
        cmd = "delegate " + cmd
    try:
        argv = shlex.split(cmd)
    except ValueError as exc:
        stats["parse_errors"] += 1
        return f"error: the command could not be split with shell quoting rules ({exc}). Check the quotes around the instruction."
    if "--target" not in argv or "--instruction" not in argv:
        stats["parse_errors"] += 1
        return "error: use: delegate --target AGENT --instruction 'TEXT'"
    try:
        target = argv[argv.index("--target") + 1]
        instruction = argv[argv.index("--instruction") + 1]
    except IndexError:
        stats["parse_errors"] += 1
        return "error: use: delegate --target AGENT --instruction 'TEXT'"
    if len(argv) > argv.index("--instruction") + 2:
        stats["parse_errors"] += 1
        return ("error: text was left over after the quoted instruction, so the quote ended early. "
                "Write each apostrophe inside a value as the shell sequence '\"'\"' as the Skill says.")
    return run.mock("delegate", "--target", target, "--instruction", instruction)


def run_stage(args, run, stage_no, request, skill_text):
    messages = [{"role": "system", "content": SYSTEM + skill_text},
                {"role": "user", "content": request}]
    stats = dict(stage=stage_no, name=STAGE_NAMES.get(stage_no, ""), request=request, turns=0, tool_calls={}, parse_errors=0,
                 nudges=0, prompt_tokens=0, completion_tokens=0, max_prompt_tokens=0, seconds=0.0, replied=False,
                 context_overflow=False, finish=None)
    tdir = run.outdir / "transcripts"
    t0 = time.time()
    while stats["turns"] < args.max_turns:
        stats["turns"] += 1
        t1 = time.time()
        try:
            resp = chat(args, messages, args.seed + stage_no)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:400]
            stats["context_overflow"] = "context" in detail.lower() or "exceed" in detail.lower()
            stats["finish"] = f"server error {exc.code}: {detail}"
            break
        except Exception as exc:
            stats["finish"] = f"server error: {exc}"
            break
        usage = resp.get("usage", {})
        used = usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0)
        if args.ctx_limit and used > args.ctx_limit:
            # The NAS-like limit is enforced here, not by the server, so servers may run with a larger context
            # (for example several parallel slots). The turn is dropped, as a 32k server would have refused it.
            stats["max_prompt_tokens"] = max(stats["max_prompt_tokens"], usage.get("prompt_tokens", 0))
            stats["context_overflow"] = True
            stats["finish"] = f"context limit: {used} tokens (prompt {usage.get('prompt_tokens', 0)}) exceed --ctx-limit {args.ctx_limit}"
            run.say(f"  stage {stage_no} turn {stats['turns']}: {stats['finish']}")
            break
        stats["prompt_tokens"] += usage.get("prompt_tokens", 0)
        stats["completion_tokens"] += usage.get("completion_tokens", 0)
        stats["max_prompt_tokens"] = max(stats["max_prompt_tokens"], usage.get("prompt_tokens", 0))
        choice = resp["choices"][0]
        msg = choice["message"]
        calls = msg.get("tool_calls") or []
        run.say(f"  stage {stage_no} turn {stats['turns']}: {usage.get('prompt_tokens', 0)} in / {usage.get('completion_tokens', 0)} out, "
                f"{time.time() - t1:.0f}s, finish={choice.get('finish_reason')}, calls={[c['function']['name'] for c in calls]}")
        if msg.get("reasoning_content"):  # logged only; never fed back
            with open(tdir / f"stage{stage_no}-reasoning.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps(dict(turn=stats["turns"], reasoning=msg["reasoning_content"]), ensure_ascii=False) + "\n")
        hist = {"role": "assistant", "content": msg.get("content") or ""}
        if calls:
            hist["tool_calls"] = calls
        messages.append(hist)
        if not calls:
            if choice.get("finish_reason") == "length":
                stats["finish"] = "hit max_tokens without a tool call"
                break
            if stats["nudges"] < 2:
                stats["nudges"] += 1
                messages.append({"role": "user", "content": "Act through the tools. If the work for this request is done, give your final answer with the reply tool."})
                continue
            run.mock("reply", msg.get("content") or "")
            stats["replied"], stats["finish"] = True, "plain-text answer recorded as the reply after two nudges"
            break
        done = False
        for c in calls:
            name = c["function"]["name"]
            stats["tool_calls"][name] = stats["tool_calls"].get(name, 0) + 1
            try:
                a = json.loads(c["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                a, out = None, "error: the tool arguments are not valid JSON"
                stats["parse_errors"] += 1
            if a is not None:
                if name == "delegate":
                    out = run_delegate(run, a.get("command", ""), stats)
                elif name == "ask_user":
                    out = run.mock("user", a.get("question", ""))
                elif name == "reply":
                    out = run.mock("reply", a.get("text", ""))
                    done = True
                elif name == "read_skill_file":
                    out = read_skill_file(a.get("path", ""))
                else:
                    out = f"error: no tool named {name}"
            messages.append({"role": "tool", "tool_call_id": c.get("id", name), "content": out})
        if done:
            stats["replied"], stats["finish"] = True, "reply"
            break
    else:
        stats["finish"] = f"stopped after {args.max_turns} turns"
    stats["seconds"] = round(time.time() - t0, 1)
    (tdir / f"stage{stage_no}-transcript.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
    return stats


def checksum_audit(ledger_text):
    """Compare every EVID checksum with the real checksum of the fixture it names."""
    shas = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(FIX.glob("batch*/*"))}
    rows = []
    for line in ledger_text.splitlines():
        parts = line.split(" | ")
        if parts[0] != "EVID" or len(parts) < 5:
            continue
        name = MOVED.get(Path(parts[3]).name, Path(parts[3]).name)
        real, got = shas.get(name), parts[4].strip()
        status = "ok" if got == real else "unknown-file" if real is None else "wrong"
        rows.append(dict(id=parts[1], file=name, status=status, got=got, real=real,
                         differing_chars=None if real is None or len(got) != 64 else sum(a != b for a, b in zip(got, real))))
    return rows


def skill_fingerprint():
    return skill_versions.fingerprint(SKILL_DIR)


HARNESS_PATHS = ["tests/reference_run.py", "tests/make_fixtures.py", "tests/rehearsal"]


def harness_state():
    """(commit, dirty) for the harness: everything under tests/ that tests, not the runs it records."""
    head = skill_versions.git("rev-parse", "HEAD", check=False) or "unknown"
    lines = skill_versions.git("status", "--porcelain", "--", *HARNESS_PATHS, check=False).splitlines()
    dirty = [l for l in lines if "/local-runs/" not in l and "/skill-versions/" not in l and "__pycache__" not in l]
    return head, dirty


def fixtures_fingerprint():
    h = hashlib.sha256()
    for p in sorted(q for q in FIX.rglob("*") if q.is_file() and q.name != ".DS_Store"):
        h.update(p.relative_to(FIX).as_posix().encode() + b"\0" + p.read_bytes())
    return h.hexdigest()[:12]


def git_head():
    """Short harness commit, with -dirty when the harness had uncommitted changes (kept for older readers)."""
    head, dirty = harness_state()
    return head[:7] + ("-dirty" if dirty else "")


def fmt_secs(s):
    s = int(s or 0)
    return f"{s // 3600}h{s % 3600 // 60:02d}m" if s >= 3600 else f"{s // 60}m{s % 60:02d}s"


def write_run_readme(outdir, config, metrics, stages, score_text, audit):
    lines = [f"# Run {config['run_id']}", "",
             f"Experiment: [{config['experiment']}](../README.md). Status: **{metrics.get('status', 'running')}**.", "",
             "## Setup", "",
             "| Setting | Value |", "|---|---|"]
    for k in ("model", "endpoint_label", "base_url", "server_build", "server_ctx", "ctx_limit", "think", "seed", "max_tokens", "max_turns",
              "skill_fingerprint", "skill_source", "skill_ref", "skill_dirty", "harness_ref", "harness_dirty", "fixtures_fingerprint", "mock_fault",
              "git_head", "started", "finished"):
        lines.append(f"| {k} | {config.get(k, metrics.get(k, '-'))} |")
    vid = config.get("skill_version")
    if vid:
        lines.append(f"| skill_version | [{vid}](../../../skill-versions/{vid}/SKILL.md) |")
    if metrics:
        lines += ["", "## Result", "", "| Measure | Value |", "|---|---|",
                  f"| Score (score.py) | **{metrics['score']}** |",
                  f"| Checksums wrong / EVID lines | {metrics['checksum_wrong']} / {metrics['evid_lines']} |",
                  f"| Wall time | {fmt_secs(metrics['wall_seconds'])} |",
                  f"| Tokens in / out | {metrics['prompt_tokens']} / {metrics['completion_tokens']} |",
                  f"| Largest prompt | {metrics['max_prompt_tokens']} tokens |",
                  f"| Delegations (failed, harness-unrecognised) | {metrics['delegations']} ({metrics['delegations_failed']}, {metrics['harness_unrecognised']}) |",
                  f"| Command quoting errors | {metrics['command_parse_errors']} |",
                  f"| Plain-text turns nudged | {metrics['nudges']} |",
                  f"| Context overflow | {metrics['context_overflow']} |",
                  f"| Ledger contract errors (audit, not in the score) | {metrics.get('contract_errors', '-')} |"]
    if stages:
        lines += ["", "## Stages", "", "| # | Request | Finish | Turns | Time | Tokens out | Largest prompt | Tool calls |", "|---|---|---|---|---|---|---|---|"]
        for s in stages:
            calls = ", ".join(f"{k} {v}" for k, v in s["tool_calls"].items())
            lines.append(f"| {s['stage']} | {s['name']} | {s['finish']} | {s['turns']} | {fmt_secs(s['seconds'])} | {s['completion_tokens']} | {s['max_prompt_tokens']} | {calls} |")
    if audit:
        bad = [r for r in audit if r["status"] != "ok"]
        lines += ["", "## Checksum audit", "",
                  f"All {len(audit)} EVID checksums match the real files." if not bad else
                  "\n".join(f"- {r['id']} {r['file']}: {r['status']}, {r['differing_chars']} characters differ" for r in bad)]
    if score_text:
        table = [l for l in score_text.splitlines() if l.startswith("|")]
        lines += ["", "## Score detail", ""] + table
    lines += ["", "## Files", "",
              "- `config.json`: endpoint, model, server info, sampling, Skill fingerprint.",
              "- `metrics.json`: every number above, per-stage stats and the full checksum audit.",
              "- `score.md`: score.py output for this run.",
              "- `contract-audit.json`: each ledger write re-checked by ledger_contract.py after the run; not counted in the score.",
              "- `console.log`: the runner's turn-by-turn log.",
              "- `transcripts/stageN-transcript.json`: the full conversation for request N (system prompt, tool calls, results).",
              f"- Skill text: [`{vid}`](../../../skill-versions/{vid}/SKILL.md), the exact SKILL.md and references the model was given." if vid else "- Skill text: see `skill_fingerprint` in config.json.",
              "- `mock-nas/`: the scripted NAS after the run: `log.jsonl` (every request, delegation, question and reply), "
              "`nas/Household/Binder/` (the ledger and claim pack the model wrote)."]
    (outdir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_indexes():
    runs = []
    for mfile in sorted(RUNS.glob("*/*/metrics.json")):
        m = json.loads(mfile.read_text())
        c = json.loads((mfile.parent / "config.json").read_text()) if (mfile.parent / "config.json").exists() else {}
        runs.append((mfile.parent, m, c))
    header = ["| Experiment | Run | Model | Endpoint | Think | Skill | Stages | Score | Checksums wrong | Time | Started |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    def row(d, m, c, base=RUNS):
        rel = d.relative_to(base).as_posix()
        return (f"| {c.get('experiment', d.parent.name)} | [{d.name}]({rel}/README.md) | {c.get('model', m.get('label', '-'))} | {c.get('endpoint_label', '-')} | "
                f"{m.get('think')} | {(c.get('skill_version') or c.get('skill_fingerprint', '-'))[:3]} | {len(m.get('stages', []))} | {m.get('score')} | {m.get('checksum_wrong')}/{m.get('evid_lines')} | "
                f"{fmt_secs(m.get('wall_seconds'))} | {c.get('started', '-')} |")
    top = ["# Local-model rehearsal runs: home-proof-ledger", "",
           "Each run drives the rehearsal requests (five before 2026-11-24, six since) through `mock_nas.py` with a local model as the NAS assistant, "
           "then scores the result with `score.py`. Generated by `run_local_agent.py`; do not edit by hand.", "",
           "Layout: `<experiment>/README.md` explains what an experiment varies; `<experiment>/<run-id>/README.md` is one run.", "",
           "Skill versions: every version a run was given is listed in [`../skill-versions/`](../skill-versions/index.json); "
           "the Skill column names it.", "",
           "Dashboard: run `python3 tests/rehearsal/build_console.py --serve` and open http://127.0.0.1:8765/ (Proof Ledger Console). "
           "The page reads these folders directly; `index.json` lists them and is refreshed after each run.", "",
           "## All runs", ""] + header + [row(*r) for r in runs]
    (RUNS / "README.md").write_text("\n".join(top) + "\n", encoding="utf-8")
    for exp in sorted({d.parent for d, _, _ in runs}):
        about_file = exp / "ABOUT.md"
        about = about_file.read_text(encoding="utf-8").strip() if about_file.exists() else "_No description yet: add one in ABOUT.md._"
        body = [f"# Experiment {exp.name}", "", about, "", "## Runs", ""] + header + [row(d, m, c, exp) for d, m, c in runs if d.parent == exp]
        (exp / "README.md").write_text("\n".join(body) + "\n", encoding="utf-8")
    try:  # refresh the HTML dashboard too; a failure here must not lose the run
        import build_console
        build_console.build()
    except Exception as exc:
        print(f"local-runs/index.json not rebuilt: {exc}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--experiment", required=True, help="experiment folder name, e.g. exp1-think-off-full")
    ap.add_argument("--about", default=None, help="one-paragraph description written to the experiment's ABOUT.md if it has none")
    ap.add_argument("--hypothesis", default=None, help="one line; starts the experiment's ABOUT.md if it has none")
    ap.add_argument("--skill", default="working",
                    help="Skill to test: 'working' (skill/ on disk), a stored version (v05), a folder, or a git ref (skill/my-idea)")
    ap.add_argument("--allow-dirty", action="store_true", help="run even if the harness has uncommitted changes (recorded as dirty)")
    ap.add_argument("--run", type=int, default=1)
    ap.add_argument("--base-url", default="http://localhost:9931/v1")
    ap.add_argument("--endpoint-label", default=None, help="short name for the server, e.g. mac-9931")
    ap.add_argument("--model", default=None, help="model id to request; default: the first id the server lists")
    ap.add_argument("--think", choices=["on", "off"], default="off")
    ap.add_argument("--max-turns", type=int, default=40)
    ap.add_argument("--max-tokens", type=int, default=16000)
    ap.add_argument("--stages", type=int, default=STAGE_TOTAL, help="stop after this many requests (for smoke tests)")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--ctx-limit", type=int, default=32768,
                    help="context limit enforced by the runner (prompt + completion per turn); 0 = only the server's own limit")
    args = ap.parse_args()
    global SKILL_DIR
    harness_ref, harness_dirty = harness_state()
    if harness_dirty and not args.allow_dirty:
        raise SystemExit("The harness has uncommitted changes, so this run could not be reproduced:\n  "
                         + "\n  ".join(harness_dirty[:10]) + "\nCommit them, or pass --allow-dirty for a throwaway run.")
    args.seed = 1000 * args.run if args.seed is None else args.seed
    base = args.base_url.rstrip("/")
    server_root = base[:-3] if base.endswith("/v1") else base
    models = http_json(base + "/models", timeout=30)
    model_ids = [m["id"] for m in models.get("data", [])]
    args.model = args.model or (model_ids[0] if model_ids else None)
    try:
        props = http_json(server_root + "/props", timeout=30)
    except Exception:
        props = {}
    entry = next((m for m in models.get("data", []) if m["id"] == args.model), {})
    ctx = (entry.get("meta") or {}).get("n_ctx") or (props.get("default_generation_settings") or {}).get("n_ctx")
    st_args = entry.get("status", {}).get("args", [])
    if not ctx and "--ctx-size" in st_args:
        ctx = st_args[st_args.index("--ctx-size") + 1]

    endpoint = args.endpoint_label or server_root.split("//")[-1].replace(":", "-")
    started = datetime.now()
    run_id = f"r{args.run}_{endpoint}_think-{args.think}_{started:%Y%m%d-%H%M}"
    exp_dir = RUNS / args.experiment
    outdir = exp_dir / run_id
    (outdir / "transcripts").mkdir(parents=True)
    if (args.about or args.hypothesis) and not (exp_dir / "ABOUT.md").exists():
        head = f"Hypothesis: {args.hypothesis.strip()}\n\n" if args.hypothesis else ""
        (exp_dir / "ABOUT.md").write_text(head + (args.about or "").strip() + "\n", encoding="utf-8")
    skill_version, skill_info = skill_versions.resolve(args.skill, note=f"first used by {args.experiment}", created=f"{started:%Y-%m-%d %H:%M}")
    SKILL_DIR = skill_versions.STORE / skill_version  # the run reads the stored copy, never a file that may change mid-run
    config = dict(run_id=run_id, experiment=args.experiment, model=args.model, endpoint_label=endpoint, base_url=args.base_url,
                  server_build=props.get("build_info", "-"), server_ctx=ctx, think=args.think, seed=args.seed,
                  max_tokens=args.max_tokens, max_turns=args.max_turns, stages_requested=args.stages, stages_total=STAGE_TOTAL, ctx_limit=args.ctx_limit,
                  skill_fingerprint=skill_fingerprint(), skill_version=skill_version, **skill_info,
                  harness_ref=harness_ref, harness_dirty=bool(harness_dirty), fixtures_fingerprint=fixtures_fingerprint(), mock_fault=os.environ.get("MOCK_FAULT", ""), git_head=git_head(), started=f"{started:%Y-%m-%d %H:%M}",
                  server_model_entry=entry, server_props_role=props.get("role"))
    (outdir / "config.json").write_text(json.dumps(config, indent=1), encoding="utf-8")
    write_run_readme(outdir, config, {}, [], "", [])

    run = Run(outdir)
    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    run.say(f"run {run_id}: model {args.model} at {args.base_url}, think {args.think}, ctx {ctx}")
    run.say(run.mock("reset"))
    all_stats, t0 = [], time.time()
    for stage_no in range(1, args.stages + 1):
        line = run.mock("request")
        if line.startswith("END"):
            break
        request = line.split(": ", 1)[1] if ": " in line else line
        run.say(f"request {stage_no}: {request[:110]}")
        stats = run_stage(args, run, stage_no, request, skill_text)
        run.say(f"  -> {stats['finish']} in {fmt_secs(stats['seconds'])}")
        all_stats.append(stats)
        (outdir / "stages.json").write_text(json.dumps(all_stats, indent=1), encoding="utf-8")

    score = subprocess.run([sys.executable, str(HERE / "score.py")], capture_output=True, text=True, cwd=ROOT, env=run.env)
    score_text = score.stdout + score.stderr
    mock_dir = outdir / "mock-nas"
    log = [json.loads(l) for l in (mock_dir / "log.jsonl").read_text(encoding="utf-8").splitlines()]
    dele = [x for x in log if x["kind"] == "delegate"]
    ledgers = sorted((mock_dir / "nas" / "Household" / "Binder").glob("home-proof-ledger*.md"))
    audit = checksum_audit(ledgers[0].read_text(encoding="utf-8")) if len(ledgers) == 1 else []
    contract_file = mock_dir / "contract-audit.json"  # written by score.py; reported beside the score, not in it
    contract = json.loads(contract_file.read_text(encoding="utf-8")) if contract_file.is_file() else None
    if contract is not None:
        (outdir / "contract-audit.json").write_text(json.dumps(contract, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    m = re.search(r"(\d+) of (\d+) checks passed", score_text)
    complete = len(all_stats) == STAGE_TOTAL and all(s["replied"] for s in all_stats)
    metrics = dict(
        label=args.model, run=args.run, think=args.think, seed=args.seed,
        status="complete" if complete else f"incomplete ({len(all_stats)} of {STAGE_TOTAL} requests run, {sum(s['replied'] for s in all_stats)} answered)",
        score=f"{m.group(1)}/{m.group(2)}" if m else "not scored",
        wall_seconds=round(time.time() - t0, 1),
        prompt_tokens=sum(s["prompt_tokens"] for s in all_stats),
        completion_tokens=sum(s["completion_tokens"] for s in all_stats),
        max_prompt_tokens=max([s["max_prompt_tokens"] for s in all_stats] or [0]),
        delegations=len(dele),
        delegations_failed=sum(1 for x in dele if x["status"] == "failed"),
        harness_unrecognised=sum(1 for x in dele if x["handler"] == "unrecognised"),
        command_parse_errors=sum(s["parse_errors"] for s in all_stats),
        nudges=sum(s["nudges"] for s in all_stats),
        context_overflow=any(s["context_overflow"] for s in all_stats),
        evid_lines=len(audit),
        checksum_wrong=sum(1 for r in audit if r["status"] == "wrong"),
        checksum_unknown_file=sum(1 for r in audit if r["status"] == "unknown-file"),
        contract_errors=sum(len(w["errors"]) for w in contract) if contract is not None else None,
        stages=[{k: s[k] for k in ("stage", "name", "finish", "seconds", "turns", "completion_tokens", "max_prompt_tokens", "tool_calls")} for s in all_stats],
    )
    config["finished"] = f"{datetime.now():%Y-%m-%d %H:%M}"
    (outdir / "config.json").write_text(json.dumps(config, indent=1), encoding="utf-8")
    (outdir / "metrics.json").write_text(json.dumps(dict(metrics, checksum_audit=audit), indent=1), encoding="utf-8")
    (outdir / "score.md").write_text(score_text, encoding="utf-8")
    write_run_readme(outdir, config, metrics, all_stats, score_text, audit)
    write_indexes()
    run.say(score_text)
    run.say(json.dumps(metrics, indent=1))
    run.say(f"saved to {outdir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
