#!/usr/bin/env python3
"""Versioned store of every Skill text a rehearsal run was given.

Each distinct text of skill/home-proof-ledger (SKILL.md plus references/) is kept
once, under tests/rehearsal/skill-versions/<id>/, where <id> is `vNN-<fingerprint>`:
NN counts versions in the order they were first used, and the fingerprint is the same
12-character hash a run records in its config.json (`skill_fingerprint`). A run links
to its version by that fingerprint, so results always point at the exact Markdown the
model read. The working copy in skill/ stays the place to edit; a new version is
registered automatically when a run starts with a text the store has not seen.

  skill-versions/index.json         one entry per version: id, fingerprint, created,
                                    skill_words, files, note
  skill-versions/<id>/SKILL.md      the text as the model saw it
  skill-versions/<id>/references/

v00 to v04 are listed in index.json without their texts ("published": false), so the
recorded runs stay traceable to a version; only v05, the published text, is stored here.

A run picks its Skill with `run_local_agent.py --skill SPEC` (see resolve()): the working
copy, a stored version, a folder, or any git ref (branch, tag, commit), exported with
`git archive` so variants can run side by side without a checkout. Whatever the source,
the text is registered here first and the run reads the stored copy.

Usage:
  python3 tests/rehearsal/skill_versions.py list
  python3 tests/rehearsal/skill_versions.py register [--from DIR] [--note TEXT]
  python3 tests/rehearsal/skill_versions.py resolve SPEC     # print the version a --skill SPEC would use
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILL_DIR = ROOT / "skill" / "home-proof-ledger"
STORE = HERE / "skill-versions"
INDEX = STORE / "index.json"
IGNORE = {".DS_Store"}


def skill_files(src):
    refs = src / "references"
    return [src / "SKILL.md"] + sorted(p for p in (refs.iterdir() if refs.is_dir() else []) if p.is_file() and p.name not in IGNORE)


def fingerprint(src=SKILL_DIR):
    """The 12-character hash run_local_agent.py has recorded since exp1."""
    h = hashlib.sha256()
    for p in skill_files(Path(src)):
        h.update(p.name.encode() + b"\0" + p.read_bytes())
    return h.hexdigest()[:12]


def load_index():
    try:
        return json.loads(INDEX.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def find(fp):
    return next((v for v in load_index() if v["fingerprint"] == fp), None)


def register(src=SKILL_DIR, note="", created=None):
    """Store the Skill text at src if it is new; return its version id either way."""
    src = Path(src)
    fp = fingerprint(src)
    found = find(fp)
    if found:
        return found["id"]
    versions = load_index()
    vid = f"v{len(versions):02d}-{fp}"
    dest = STORE / vid
    (dest / "references").mkdir(parents=True)
    for p in skill_files(src):
        shutil.copy2(p, dest / p.relative_to(src))
    if fingerprint(dest) != fp:
        raise RuntimeError(f"copy of {src} does not reproduce fingerprint {fp}")
    versions.append(dict(
        id=vid,
        fingerprint=fp,
        created=created or f"{datetime.now():%Y-%m-%d %H:%M}",
        skill_words=len((src / "SKILL.md").read_text(encoding="utf-8").split()),
        files=[str(p.relative_to(src)) for p in skill_files(src)],
        note=note,
    ))
    STORE.mkdir(exist_ok=True)
    INDEX.write_text(json.dumps(versions, indent=1) + "\n", encoding="utf-8")
    return vid


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check).stdout.strip()


def resolve(spec="working", note="", created=None):
    """Turn a --skill SPEC into (version id, record fields).

    SPEC is `working` (skill/home-proof-ledger as it is on disk), a stored id (`v04` or
    `v04-cec531ba9cfa`), a folder holding SKILL.md, or a git ref whose
    skill/home-proof-ledger is used. skill_ref is the commit the text came from, or
    None when no commit holds it (a stored id or a folder); skill_dirty says whether the
    working copy differed from that commit.
    """
    spec = spec or "working"
    info = dict(skill_source=spec, skill_ref=None, skill_dirty=None)
    if spec in ("working", "skill"):
        src = SKILL_DIR
        info.update(skill_ref=git("rev-parse", "HEAD"),
                    skill_dirty=bool(git("status", "--porcelain", "--", str(SKILL_DIR.relative_to(ROOT)))))
    elif re.fullmatch(r"v\d{2}(-[0-9a-f]{12})?", spec):
        found = next((v for v in load_index() if v["id"] == spec or v["id"].startswith(spec + "-")), None)
        if not found:
            raise SystemExit(f"--skill {spec}: no such stored version (see skill_versions.py list)")
        if found.get("published") is False:
            raise SystemExit(f"--skill {spec}: the text of {found['id']} is not in this repository; only its index entry is")
        return found["id"], info
    elif (Path(spec) / "SKILL.md").is_file():
        src = Path(spec).resolve()
    else:
        sha = git("rev-parse", "--verify", "--quiet", f"{spec}^{{commit}}", check=False)
        if not sha:
            raise SystemExit(f"--skill {spec}: not 'working', a stored version, a Skill folder or a git ref")
        tree = subprocess.run(["git", "archive", sha, str(SKILL_DIR.relative_to(ROOT))], cwd=ROOT, capture_output=True, check=True).stdout
        tmp = Path(tempfile.mkdtemp(prefix="hpl-skill-"))
        with tarfile.open(fileobj=io.BytesIO(tree)) as tar:
            tar.extractall(tmp, filter="data")
        src = tmp / SKILL_DIR.relative_to(ROOT)
        info.update(skill_ref=sha, skill_dirty=False)
        note = f"{note}; from {spec} ({sha[:7]})" if note else f"from {spec} ({sha[:7]})"
    return register(src, note, created), info


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    r = sub.add_parser("register")
    r.add_argument("--from", dest="src", default=str(SKILL_DIR))
    r.add_argument("--note", default="")
    s = sub.add_parser("resolve")
    s.add_argument("spec")
    a = ap.parse_args()
    if a.cmd == "resolve":
        vid, info = resolve(a.spec)
        print(vid, json.dumps(info))
    elif a.cmd == "register":
        print(register(a.src, a.note))
    else:
        current = fingerprint()
        for v in load_index():
            mark = "  <- skill/ now" if v["fingerprint"] == current else ""
            print(f"{v['id']}  {v['created']}  {v['skill_words']:>5} words  {v['note']}{mark}")


if __name__ == "__main__":
    main()
