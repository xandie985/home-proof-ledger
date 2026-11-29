#!/usr/bin/env python3
"""Re-score stored runs with the current harness, without touching what each run recorded.

A run's own score.md and contract-audit.json stay as they were. The new score goes to
<run>/scores/<tag>.md and the new contract audit to <run>/scores/<tag>-contract-audit.json,
so the console can show the runs as they were scored or as a later harness scores them
(its "Scores" selector). The scorer runs on a temporary copy of the run's scripted NAS,
because score.py writes its outputs next to the log it reads.

The tag names the harness that scored: it must be a git tag on the current commit, and
the harness must have no uncommitted changes, so a re-score can always be reproduced.
--check skips both rules and prints a summary only, for trying a scorer change.

Usage:
  python3 tests/rehearsal/rescore.py --tag harness-v2                 # every stored run
  python3 tests/rehearsal/rescore.py --tag harness-v2 exp4-written-bookkeeping
  python3 tests/rehearsal/rescore.py --check                          # dry run, nothing written
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "local-runs"
sys.path.insert(0, str(HERE))
import skill_versions  # noqa: E402
from run_local_agent import harness_state  # noqa: E402


def score_run(run_dir):
    """(score text, contract audit) for one run, scored on a temporary copy of its mock-nas folder."""
    with tempfile.TemporaryDirectory(prefix="hpl-rescore-") as tmp:
        work = Path(tmp) / "mock-nas"
        shutil.copytree(run_dir / "mock-nas", work)
        for stale in ("results.md", "contract-audit.json"):
            (work / stale).unlink(missing_ok=True)
        out = subprocess.run([sys.executable, str(HERE / "score.py")], capture_output=True, text=True,
                             env=dict(os.environ, HPL_RUN_DIR=str(work)))
        if out.returncode:
            raise RuntimeError(out.stderr.strip()[-400:])
        audit = work / "contract-audit.json"
        return out.stdout, json.loads(audit.read_text(encoding="utf-8")) if audit.is_file() else None


def head(text):
    m = re.search(r"(\d+) of (\d+) checks passed", text or "")
    return f"{m.group(1)}/{m.group(2)}" if m else "-"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("experiments", nargs="*", help="experiment folders (default: all)")
    ap.add_argument("--tag", help="harness tag on the current commit, e.g. harness-v2")
    ap.add_argument("--check", action="store_true", help="print old and new scores only; write nothing")
    a = ap.parse_args()
    if not a.check:
        if not a.tag:
            raise SystemExit("--tag is required unless --check")
        sha, dirty = harness_state()
        tagged = skill_versions.git("tag", "--points-at", "HEAD", check=False).split()
        if dirty or a.tag not in tagged:
            raise SystemExit(f"{a.tag} must be a tag on the current commit ({sha[:7]}) and the harness must be committed; "
                             f"tags here: {tagged or 'none'}; uncommitted: {dirty[:5]}")
    exps = [RUNS / e for e in a.experiments] or sorted(p for p in RUNS.iterdir() if p.is_dir() and not p.name.startswith((".", "_", "data")))
    print(f"| Run | As run | {a.tag or 'now'} | Contract errors (as run → now) |\n|---|---|---|---|")
    for exp in exps:
        for run_dir in sorted(p for p in exp.iterdir() if (p / "config.json").is_file() and (p / "mock-nas" / "log.jsonl").is_file()):
            text, audit = score_run(run_dir)
            old_audit = next((json.loads(f.read_text()) for f in (run_dir / "contract-audit.json", run_dir / "mock-nas" / "contract-audit.json") if f.is_file()), None)
            count = lambda au: "-" if au is None else sum(len(w.get("errors") or []) for w in au)
            print(f"| {exp.name}/{run_dir.name} | {head((run_dir / 'score.md').read_text() if (run_dir / 'score.md').is_file() else '')} | "
                  f"{head(text)} | {count(old_audit)} → {count(audit)} |")
            if a.check:
                continue
            sha = skill_versions.git("rev-parse", "HEAD")
            scores = run_dir / "scores"
            scores.mkdir(exist_ok=True)
            note = f"Re-scored by {a.tag} ({sha[:7]}) with rescore.py. The run's own score, from the harness it ran with, is ../score.md.\n\n"
            (scores / f"{a.tag}.md").write_text(note + text, encoding="utf-8")
            if audit is not None:
                (scores / f"{a.tag}-contract-audit.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
