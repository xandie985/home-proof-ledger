#!/usr/bin/env python3
"""Index and serve the Proof Ledger Console over every local-model run.

The console (local-runs/ledger-console.html) holds no run data. It reads the run folders
themselves, block by block, because every run has the same layout:

  local-runs/<experiment>/ABOUT.md, FINDINGS.md
  local-runs/<experiment>/<run>/config.json, metrics.json, stages.json, score.md,
      contract-audit.json, console.log, transcripts/stageN-transcript.json,
      scores/<harness-tag>.md + scores/<harness-tag>-contract-audit.json (re-scored later),
      mock-nas/log.jsonl, mock-nas/nas/Household/Binder/*.md
  skill-versions/index.json, skill-versions/<id>/SKILL.md   (the Skill text each run used)

A browser cannot list a directory, so this script writes one small file,
local-runs/index.json, naming the experiments, their runs and which of those files each
run has. Choosing an experiment or a run in the console then fetches only that folder's
files. With --serve the index is rebuilt on every request, so a run in progress shows
up without rebuilding anything.

Usage:
  python3 tests/rehearsal/build_console.py                # write local-runs/index.json
  python3 tests/rehearsal/build_console.py --serve [--port 8765]

Any static file server rooted at tests/rehearsal/ works too, once index.json exists:
  cd tests/rehearsal && python3 -m http.server 8765   ->  /local-runs/ledger-console.html
"""
import argparse
import functools
import json
import sys
from datetime import datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
RUNS = HERE / "local-runs"
INDEX = RUNS / "index.json"
PAGE = "/local-runs/ledger-console.html"
sys.path.insert(0, str(HERE))
from run_local_agent import STAGE_NAMES  # noqa: E402

EXP_DOCS = ("ABOUT.md", "FINDINGS.md", "README.md", "queue.log")
RUN_FILES = ("README.md", "config.json", "metrics.json", "stages.json", "score.md", "contract-audit.json",
             "console.log", "mock-nas/log.jsonl", "mock-nas/contract-audit.json")
RUN_GLOBS = ("transcripts/stage*-transcript.json", "mock-nas/nas/Household/Binder/*.md", "scores/*")


def iter_experiments():
    if not RUNS.is_dir():
        return []
    return sorted(p for p in RUNS.iterdir() if p.is_dir() and not p.name.startswith(("_", ".", "data")))


def iter_runs(exp_dir):
    return sorted(p for p in exp_dir.iterdir() if p.is_dir() and (p / "config.json").is_file())


def run_entry(run_dir):
    files = [f for f in RUN_FILES if (run_dir / f).is_file()]
    for pattern in RUN_GLOBS:
        files += sorted(p.relative_to(run_dir).as_posix() for p in run_dir.glob(pattern) if p.is_file())
    mtime = max([(run_dir / f).stat().st_mtime for f in files] or [0])
    return dict(name=run_dir.name, files=files, updated=datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M"))


def collect_index():
    experiments = [dict(name=exp.name, docs=[d for d in EXP_DOCS if (exp / d).is_file()], runs=[run_entry(r) for r in iter_runs(exp)])
                   for exp in iter_experiments()]
    # scores/<harness-tag>.md: a later harness re-scoring a stored run; score.md stays as the run's own score
    score_sets = sorted({f[len("scores/"):-3] for e in experiments for r in e["runs"] for f in r["files"]
                         if f.startswith("scores/") and f.endswith(".md")})
    return dict(generated=datetime.now().strftime("%Y-%m-%d %H:%M"), stageNames=STAGE_NAMES,
                skillVersions="../skill-versions/index.json", scoreSets=score_sets, experiments=experiments)


def build():
    """Write index.json, leaving it untouched (timestamp included) when no run or file changed."""
    index = json.loads(json.dumps(collect_index()))  # as it reads back: JSON keys are strings
    try:
        old = json.loads(INDEX.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        old = {}
    if {**old, "generated": None} != {**index, "generated": None}:
        INDEX.write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8")
    return INDEX, sum(len(e["runs"]) for e in index["experiments"])


class _Server(ThreadingHTTPServer):
    allow_reuse_address = True


class _Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/ledger-console.html", "/local-runs/", "/local-runs"):
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", PAGE)
            self.end_headers()
            return
        if path == "/local-runs/index.json":
            body = json.dumps(collect_index(), indent=1).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def guess_type(self, path):
        if str(path).endswith((".md", ".log", ".jsonl")):
            return "text/plain; charset=utf-8"
        return super().guess_type(path)


def serve(host="127.0.0.1", port=8765):
    build()
    httpd = _Server((host, port), functools.partial(_Handler, directory=str(HERE)))
    print(f"Serving Proof Ledger Console at http://{host}:{port}{PAGE} (Ctrl+C to stop)", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped server.", flush=True)
    finally:
        httpd.server_close()


def main():
    ap = argparse.ArgumentParser(description="Index or serve the Proof Ledger Console.")
    ap.add_argument("--serve", action="store_true", help="Serve tests/rehearsal/ with a live local-runs/index.json.")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    if a.serve:
        serve(a.host, a.port)
    else:
        out, n = build()
        print(f"wrote {out.relative_to(HERE.parents[1])} ({n} runs)")


if __name__ == "__main__":
    main()
