#!/usr/bin/env python3
"""Run the runs of one experiment as a queue across several equivalent model servers.

Every server must serve the same model file with the same settings: which server a run
lands on is recorded in its folder name and config.json, but it is not an experimental
variable. A run cannot be split (its five requests read the ledger the earlier ones left),
so the speed-up comes from running whole runs side by side.

Each server gets one worker per slot it should use. Workers on servers listed first start
first and so take the first runs; a later server only gets work when the queue still has
runs left. A server that does not answer at start is skipped.

Use more than one slot on a server only when each slot has its own full context. llama-server
with a unified KV cache reports n_ctx per slot but shares one cache across slots: two runs at
once on the remote server (port 1111) each failed at about 16k of a 32k context (see
local-runs/exp2a-invalid-shared-kv). Hence one slot per server by default.

Usage:
  python3 tests/rehearsal/run_queue.py --experiment exp2-think-off-fixes --runs 2 \\
      --endpoint remote-1111=http://localhost:1111/v1:1 --endpoint mac-9931=http://localhost:9931/v1:1

Anything after `--` is passed to run_local_agent.py unchanged (e.g. -- --stages 1).
Progress is appended to local-runs/<experiment>/queue.log.
"""
import argparse
import json
import queue
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "local-runs"
DEFAULT_ENDPOINTS = ["remote-1111=http://localhost:1111/v1:1", "mac-9931=http://localhost:9931/v1:1"]


def parse_endpoint(spec):
    label, rest = spec.split("=", 1)
    url, _, slots = rest.rpartition(":")
    if not slots.isdigit():  # no slot count given
        url, slots = rest, "1"
    return label, url.rstrip("/"), int(slots)


def alive(url):
    try:
        with urllib.request.urlopen(url + "/models", timeout=10) as r:
            return [m["id"] for m in json.load(r)["data"]]
    except Exception:
        return None


def main():
    argv = sys.argv[1:]
    passthrough = argv[argv.index("--") + 1:] if "--" in argv else []
    argv = argv[:argv.index("--")] if "--" in argv else argv
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--about", default=None, help="written to the experiment's ABOUT.md if it has none")
    ap.add_argument("--runs", type=int, default=2, help="number of runs; run n uses seed 1000*n")
    ap.add_argument("--first-run", type=int, default=1)
    ap.add_argument("--think", choices=["on", "off"], default="off")
    ap.add_argument("--endpoint", action="append", default=None, help="label=url:slots, fastest first (repeatable)")
    ap.add_argument("--stagger", type=float, default=5.0, help="seconds between starting each server's workers")
    args = ap.parse_args(argv)

    exp_dir = RUNS / args.experiment
    exp_dir.mkdir(parents=True, exist_ok=True)
    log_path = exp_dir / "queue.log"
    lock = threading.Lock()

    def log(msg):
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
        with lock:
            print(line, flush=True)
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    endpoints = []
    for spec in args.endpoint or DEFAULT_ENDPOINTS:
        label, url, slots = parse_endpoint(spec)
        models = alive(url)
        if models is None:
            log(f"skip {label}: {url} does not answer")
            continue
        endpoints.append((label, url, slots))
        log(f"server {label}: {url}, {slots} slot(s), model {models[0]}")
    if not endpoints:
        sys.exit("No server answers.")

    todo = queue.Queue()
    for n in range(args.first_run, args.first_run + args.runs):
        todo.put(n)
    log(f"queue {args.experiment}: runs {list(todo.queue)}, thinking {args.think}")
    results = []

    def worker(label, url, slot):
        while True:
            try:
                n = todo.get_nowait()
            except queue.Empty:
                return
            cmd = [sys.executable, str(HERE / "run_local_agent.py"), "--experiment", args.experiment, "--run", str(n),
                   "--base-url", url, "--endpoint-label", label, "--think", args.think] + passthrough
            if args.about:
                cmd += ["--about", args.about]
            log(f"start r{n} on {label} slot {slot}")
            t0 = time.time()
            proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            mins = (time.time() - t0) / 60
            tail = (proc.stderr or "").strip().splitlines()[-1:] or [""]
            log(f"done  r{n} on {label}: exit {proc.returncode} after {mins:.0f} min {tail[0][:160]}")
            with lock:
                results.append((n, label, proc.returncode, mins))

    threads = []
    for i, (label, url, slots) in enumerate(endpoints):
        if i:
            time.sleep(args.stagger)
        for s in range(1, slots + 1):
            t = threading.Thread(target=worker, args=(label, url, s), daemon=True)
            t.start()
            threads.append(t)
    for t in threads:
        t.join()
    failed = [r for r in results if r[2] != 0]
    log(f"queue finished: {len(results)} run(s), {len(failed)} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
