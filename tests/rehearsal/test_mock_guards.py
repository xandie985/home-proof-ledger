#!/usr/bin/env python3
"""Unit test for the write allowlist in mock_nas.py.

The scripted NAS may write only ledger appends and claim-pack files inside the binder
folder. Runs in a temporary NAS folder, so it never touches a rehearsal run.

Usage: python3 tests/rehearsal/test_mock_guards.py
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="hpl-guards-")
os.environ["HPL_RUN_DIR"] = TMP  # must be set before mock_nas is imported
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mock_nas as m  # noqa: E402

LEDGER = "/Household/Binder/home-proof-ledger.md"
RECORD = "SCAN | 2026-11-24 | /Household/Inbox | 0"


class WriteTarget(unittest.TestCase):
    def test_allowed(self):
        for path in (LEDGER, "/Household/Binder/claim-pack-2026-11-24.md", "/Household/Binder/sub/claim-pack.md"):
            self.assertTrue(m.write_target(path)[0], path)

    def test_refused(self):
        for path in ("/Household/Binder/.bashrc", "/Household/Binder/.hidden/claim-pack.md", "/Household/Binder/notes.md",
                     "/Household/Binder/startup.sh", "/Household/Inbox/home-proof-ledger.md", "/Household/Binder",
                     "/home-proof-ledger.md", "/../etc/passwd", "/Household/Binder/../Inbox/claim-pack.md"):
            ok, why = m.write_target(path)
            self.assertFalse(ok, path)
            self.assertTrue(why, path)


class Handlers(unittest.TestCase):
    """The experts refuse the write, and nothing is written."""

    def setUp(self):
        for folder in ("/Household/Binder", "/Household/Inbox"):
            m.real(folder).mkdir(parents=True, exist_ok=True)
            for f in m.real(folder).iterdir():  # each test starts from empty folders
                f.unlink()
        self.state = dict(writes=0, stage=0)

    def test_append_outside_binder_refused(self):
        stray = m.real("/Household/Inbox/home-proof-ledger.md")
        stray.write_text("header\n", encoding="utf-8")
        res, handler = m.file_agent(f"Append to the file /Household/Inbox/home-proof-ledger.md. LINES TO APPEND: {RECORD}", self.state)
        self.assertEqual((res["status"], handler), ("failed", "append-refused"))
        self.assertEqual(stray.read_text(encoding="utf-8"), "header\n")
        self.assertEqual(self.state["writes"], 0)

    def test_append_inside_binder_allowed(self):
        m.real(LEDGER).write_text("header\n", encoding="utf-8")
        res, handler = m.file_agent(f"Append to the file {LEDGER}. LINES TO APPEND: {RECORD}", self.state)
        self.assertEqual((res["status"], handler), ("completed", "append"))
        self.assertIn(RECORD, m.real(LEDGER).read_text(encoding="utf-8"))
        m.real(LEDGER).unlink()

    def test_save_outside_binder_refused(self):
        res, handler = m.knowledge_agent(f"Save as a new Markdown file in the folder /Household/Inbox. TEXT TO SAVE: {RECORD}", self.state)
        self.assertEqual((res["status"], handler), ("failed", "save-ledger-refused"))
        self.assertFalse(m.real("/Household/Inbox/home-proof-ledger.md").exists())

    def test_claim_pack_outside_binder_refused(self):
        res, handler = m.knowledge_agent(f"Save in the folder /Household/Inbox with the name prefix claim-pack. TEXT TO SAVE: # Claim pack", self.state)
        self.assertEqual((res["status"], handler), ("failed", "save-claim-refused"))
        self.assertFalse(list(m.real("/Household/Inbox").glob("claim-pack*")))


class ListPick(unittest.TestCase):
    """Since harness-v3 the file expert can mark recorded files and pick a run's files; plain listings are unchanged."""
    def setUp(self):
        inbox = m.real("/Household/Inbox")
        inbox.mkdir(parents=True, exist_ok=True)
        for f in inbox.iterdir():
            f.unlink()
        for i in range(15):
            (inbox / f"photo-{i:02d}.jpg").write_bytes(b"img %d" % i)
        (inbox / "notes.bin").write_bytes(b"other")
        self.state = dict(writes=0, stage=0)

    def test_plain_listing_unchanged(self):
        res, handler = m.file_agent("List the regular files under /Household/Inbox, oldest first, numbered.", self.state)
        self.assertEqual(handler, "list")
        self.assertNotIn("this_run", res["result"])

    def test_pick_skips_recorded_and_other(self):
        rows = m.file_agent("List the regular files under /Household/Inbox.", self.state)[0]["result"]["files"]
        recorded = [r["sha256"] for r in rows if r["type"] == "image"][:2]
        res, handler = m.file_agent("List the regular files under /Household/Inbox. Checksums already recorded: " + " ".join(recorded), self.state)
        out = res["result"]
        self.assertEqual(handler, "list-pick")
        self.assertEqual(len(out["this_run"]), 12)
        self.assertNotIn("photo-00.jpg", " ".join(r["path"] for r in out["this_run"]))
        self.assertTrue(all(r["path"].endswith(".jpg") for r in out["this_run"]))
        self.assertEqual(out["new_waiting"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
