#!/usr/bin/env python3
"""The contract a proposed ledger write must satisfy before it is committed.

The parent assistant proposes ledger lines; this module decides whether they may
be written. It is the harness half of "the model proposes, the harness
authorizes": every rejection names the line, the field and the rule, so the
assistant can repair it the way a compiler error is repaired, instead of the
mistake reaching the ledger and being found later.

The checks are deliberately mechanical. They cover what the written format and
matching rules make checkable without judgement:

  structure   one SCAN first, known kinds, the exact field count, no separator
              inside a field, dates and enums from the fixed lists
  content     every EVID checksum matches the bytes of the file at that path,
              and every MOVE keeps the recorded checksum
  identity    identifiers continue from the highest existing number and are
              never reused
  reference   every LINK and FLAG points at an item or evidence that exists
  basis       serial-exact and model-exact are re-derived from the ledger, not
              taken from the assistant's word
  provenance  a date, vendor, total, model or serial written on a new EVID appears in what an expert
              actually read from that file

What it cannot check is left to the scorer and the user: whether a name is the
one the owner would use, whether a link is the one they meant, and whether an
amount was read correctly.

Usage:
  python3 tests/rehearsal/ledger_contract.py selftest
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import reference_run as ref  # noqa: E402

SEP = ref.SEP
FIELDS = ref.FIELDS
HEADER = ref.HEADER
RELATIONS = ref.RELATIONS
BASES = ref.BASES

EVID_TYPES = {"item-photo", "label-photo", "receipt", "invoice", "warranty", "manual", "other"}
READINGS = {"extract", "ocr", "dual-agree", "single-read"}
FLAG_REASONS = {"dual-read-mismatch", "embedded-instruction", "unreadable", "uncertain-value", "warranty-end"}
# The evidence type each relation may point at, where the format fixes it.
RELATION_TYPES = {
    "proof-of-purchase": {"receipt", "invoice"},
    "warranty-for": {"warranty"},
    "manual-for": {"manual"},
}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA = re.compile(r"^[0-9a-f]{64}$")
ID = re.compile(r"^([IE])-\d{4}$")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, code, line, field, message):
        self.errors.append(dict(code=code, line=line, field=field, message=message))

    def warn(self, code, line, field, message):
        self.warnings.append(dict(code=code, line=line, field=field, message=message))

    @property
    def ok(self):
        return not self.errors

    def as_dict(self):
        return dict(ok=self.ok, errors=self.errors, warnings=self.warnings)


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def split_ledger(text):
    """A ledger as (header, [blocks]). Each block starts at a SCAN line."""
    lines = [l for l in text.splitlines() if l.strip()]
    body = [l for l in lines if l.split(SEP)[0] in FIELDS]
    header = [l for l in lines if l.split(SEP)[0] not in FIELDS]
    blocks, current = [], []
    for line in body:
        if line.startswith("SCAN" + SEP) and current:
            blocks.append(current)
            current = []
        current.append(line)
    if current:
        blocks.append(current)
    return header, blocks


_split = split_ledger


def check(existing_text, proposed, resolution, readings=None, max_new_evid=None):
    """Validate one proposed write.

    existing_text  the ledger as it stands, unchanged prefix
    proposed       the lines to append this run, first line a SCAN
    resolution     callable(path) -> {"exists": bool, "sha256": str | None}
    readings       optional {path: text an expert read from that file this run}
    max_new_evid   optional cap on EVID lines added by one write
    """
    rep = Report()
    readings = readings or {}
    lines = [l.rstrip() for l in proposed if l.strip()]

    if not lines:
        rep.error("empty-write", 0, "-", "The write holds no lines.")
        return rep
    if not lines[0].startswith("SCAN" + SEP):
        rep.error("scan-not-first", 1, "kind", "Every write begins with exactly one SCAN line; this write begins with a %s line."
                  % lines[0].split(SEP)[0])
    scans = [i for i, l in enumerate(lines, 1) if l.startswith("SCAN" + SEP)]
    if len(scans) != 1:
        rep.error("scan-count", 0, "SCAN", "One write carries exactly one SCAN line; this write carries %d." % len(scans))

    # ---- structure -----------------------------------------------------------
    parsed = []  # (line number, kind, fields)
    for n, raw in enumerate(lines, 1):
        parts = raw.split(SEP)
        kind = parts[0]
        if kind not in FIELDS:
            rep.error("unknown-kind", n, "kind", "%r is not a record kind. Kinds are %s." % (kind, ", ".join(FIELDS)))
            continue
        if not ref.field_count_ok(kind, len(parts)):
            rep.error("field-count", n, kind, "A %s line has %d fields, this one has %d: %s"
                      % (kind, FIELDS[kind], len(parts), raw[:160]))
            continue
        parsed.append((n, kind, parts))

    prev = ref.parse(existing_text)
    items = {k: dict(v) for k, v in prev["items"].items()}
    evid = {k: dict(v) for k, v in prev["evid"].items()}
    new_items, new_evid, new_links, new_moves = set(), set(), [], []
    moved_this_write = set()

    for n, kind, p in parsed:
        for i, field in enumerate(p):
            if "|" in field:
                rep.warn("bare-separator", n, "%s[%d]" % (kind, i), "A field holds a bare '|'; it is read as a separator.")

        if kind == "SCAN":
            if len(p[1]) != 10 or not DATE.match(p[1]):
                rep.error("scan-date", n, "scan date", "The scan date must be YYYY-MM-DD, not %r." % p[1])
            # A legacy fifth field (lines added) is not checked: the format dropped it on 2026-11-24.
            unread = _int(p[3])
            if unread is None:
                rep.error("scan-count", n, "files read", "%r is not a number." % p[3])

        elif kind == "ITEM":
            iid, name, brand, model, serial, room, added = p[1], p[2], p[3], p[4], p[5], p[6], p[7]
            if not ID.match(iid) or not iid.startswith("I-"):
                rep.error("item-id", n, "item id", "%r is not an item identifier of the form I-0000." % iid)
            if added and not DATE.match(added):
                rep.error("item-date", n, "added on", "The added-on date must be YYYY-MM-DD, not %r." % added)
            if iid not in items:
                new_items.add(iid)
            items[iid] = dict(id=iid, name=name, brand=brand, model=model, serial=serial, room=room, added=added)
            for field, value in (("name", name), ("brand", brand), ("model", model), ("serial", serial), ("room", room)):
                if not value.strip():
                    rep.error("empty-field", n, field, "An ITEM field is empty; use '-' when the value is unknown.")

        elif kind == "EVID":
            keys = ["id", "type", "path", "sha256", "date", "vendor", "total", "currency", "model", "serial", "reading"]
            row = dict(zip(keys, p[1:]))
            n_eid = row["id"]
            if not ID.match(n_eid) or not n_eid.startswith("E-"):
                rep.error("evid-id", n, "evidence id", "%r is not an evidence identifier of the form E-0000." % n_eid)
            elif n_eid in evid:
                rep.error("evid-reused", n, "evidence id", "%s is already recorded. A file gets one evidence identifier for its lifetime."
                          % n_eid)
            if row["type"] not in EVID_TYPES:
                rep.error("evid-type", n, "type", "%r is not one of %s." % (row["type"], ", ".join(sorted(EVID_TYPES))))
            if row["reading"] not in READINGS:
                rep.error("reading", n, "reading", "%r is not one of %s." % (row["reading"], ", ".join(sorted(READINGS))))
            if not SHA.match(row["sha256"]):
                rep.error("checksum-format", n, "sha256", "A checksum is 64 lower-case hex characters; this is %r."
                          % row["sha256"][:70])
            if row["date"] != "-" and not DATE.match(row["date"]):
                rep.error("evid-date", n, "date", "A date is YYYY-MM-DD or '-', not %r." % row["date"])
            if row["total"] != "-" and not re.match(r"^\d+\.\d{2}$", row["total"]):
                rep.error("evid-total", n, "total", "A total is digits with two decimals or '-', not %r." % row["total"])
            if row["currency"] != "-" and not re.match(r"^[A-Z]{3}$", row["currency"]):
                rep.error("evid-currency", n, "currency", "A currency is a three-letter code or '-', not %r." % row["currency"])
            if row["type"] in ("item-photo", "label-photo") and row["total"] != "-":
                rep.error("evid-total", n, "total", "A photo carries no total; write '-'.")
            new_evid.add(n_eid)

            # content: the checksum must match the bytes at the path
            got = resolution(row["path"])
            if not got.get("exists"):
                rep.error("file-missing", n, "path", "No file exists at %s, so its checksum cannot be confirmed." % row["path"])
            elif got.get("sha256") != row["sha256"]:
                rep.error("checksum-mismatch", n, "sha256",
                          "The checksum written for %s is not the checksum of that file. Read it from the listing result exactly; do not type it from memory."
                          % Path(row["path"]).name)

            # provenance: every extracted value must come from a reading (only when readings are passed in)
            read = readings.get(row["path"])
            if read:
                haystack = ref.norm(re.sub(r"[^0-9A-Za-z]+", " ", read))
                for field in ("date", "vendor", "total", "model", "serial"):
                    for token in [t for t in row[field].split(" / ") if t.strip() not in ("", "-")]:
                        if ref.usable(token) and ref.norm(token) not in haystack:
                            rep.error("value-not-in-reading", n, field,
                                      "%r does not appear in what the expert read from %s. Copy the value as printed, or write '-'."
                                      % (token, Path(row["path"]).name))
            evid[n_eid] = row

        elif kind == "LINK":
            iid, relation, eid, basis, amount = p[1], p[2], p[3], p[4], p[5]
            if relation not in RELATIONS:
                rep.error("link-relation", n, "relation", "%r is not one of %s." % (relation, ", ".join(sorted(RELATIONS))))
            if basis not in BASES:
                rep.error("link-basis", n, "basis", "%r is not one of %s." % (basis, ", ".join(sorted(BASES))))
            if amount != "-" and not re.match(r"^\d+\.\d{2}$", amount):
                rep.error("link-amount", n, "line amount", "A line amount is digits with two decimals or '-', not %r." % amount)
            if relation != "proof-of-purchase" and amount != "-":
                rep.error("link-amount", n, "line amount", "Only proof-of-purchase carries a line amount; write '-'.")
            new_links.append((n, p))

        elif kind == "FLAG":
            target, reason, detail = p[1], p[2], p[3]
            if reason not in FLAG_REASONS:
                rep.error("flag-reason", n, "reason", "%r is not one of %s." % (reason, ", ".join(sorted(FLAG_REASONS))))
            if reason == "warranty-end" and not DATE.match(detail):
                rep.error("flag-date", n, "detail", "A warranty-end flag carries a date as YYYY-MM-DD, not %r." % detail)
            if not target.startswith(("I-", "E-")):
                rep.error("flag-target", n, "target", "%r is not an item or evidence identifier." % target)

        elif kind == "MOVE":
            eid, path = p[1], p[2]
            if eid not in evid:
                rep.error("move-unknown", n, "evidence id", "%s is not recorded in the ledger." % eid)
            elif eid in moved_this_write:
                rep.error("move-twice", n, "evidence id", "%s already has a MOVE line in this write." % eid)
            else:
                moved_this_write.add(eid)
                new_moves.append((n, p))
                got = resolution(path)
                if not got.get("exists"):
                    rep.error("move-missing", n, "new path", "No file exists at %s." % path)
                elif got.get("sha256") != evid[eid]["sha256"]:
                    rep.error("move-checksum", n, "new path",
                              "%s does not have the checksum recorded for %s, so it is not the same file. A copy adds nothing."
                              % (Path(path).name, eid))

    # ---- identity ------------------------------------------------------------
    for prefix, seen, new in (("I", set(prev["items"]), new_items),
                              ("E", set(prev["evid"]), new_evid)):
        valid = sorted((nid for nid in new if ID.match(nid)), key=lambda s: int(s.split("-")[1]))
        if not valid:
            continue
        expected = int((ref.next_id(seen, prefix) if seen else prefix + "-0001").split("-")[1])
        for nid in valid:
            if int(nid.split("-")[1]) < expected:
                rep.error("id-order", 0, prefix + "-id", "%s is below the next free number %s-%.4d; identifiers are never reused or back-filled."
                          % (nid, prefix, expected))
        if int(valid[-1].split("-")[1]) != expected + len(valid) - 1:
            rep.error("id-gap", 0, prefix + "-id",
                      "New %s identifiers are not consecutive. The next free number is %s-%.4d, so the last one written should be %s-%.4d."
                      % (prefix, prefix, expected, prefix, expected + len(valid) - 1))

    # ---- references and basis ------------------------------------------------
    for n, p in new_links:
        iid, relation, eid, basis = p[1], p[2], p[3], p[4]
        item = items.get(iid)
        ev = evid.get(eid)
        if item is None:
            rep.error("link-unknown-item", n, "item id", "%s is not in the ledger, before or in this write." % iid)
        if ev is None:
            rep.error("link-unknown-evid", n, "evidence id", "%s is not in the ledger, before or in this write." % eid)
        if item is None or ev is None:
            continue
        allowed = RELATION_TYPES.get(relation)
        if allowed and ev["type"] not in allowed:
            rep.error("relation-type", n, "relation",
                      "%s cannot point at a %s; it needs %s." % (relation, ev["type"], " or ".join(sorted(allowed))))
        if basis == "serial-exact":
            if not ref.usable(ev["serial"]) or ref.norm(ev["serial"]) != ref.norm(item["serial"]):
                rep.error("basis-not-justified", n, "basis",
                          "serial-exact needs the evidence serial %r to equal the item serial %r. If they differ, this is not a serial match."
                          % (ev["serial"], item["serial"]))
        elif basis == "model-exact":
            token = _model_token(ev, item)
            if token is None:
                rep.error("basis-not-justified", n, "basis",
                          "model-exact needs the evidence model %r to equal the item model %r." % (ev["model"], item["model"]))
            else:
                same = [i for i in items.values() if ref.norm(i["model"]) == ref.norm(token)]
                if len(same) > 1:
                    rep.error("basis-ambiguous", n, "basis",
                              "model-exact fits %d items (%s). Several units share this model, so only the user can choose: use user-confirmed."
                              % (len(same), ", ".join(sorted(i["id"] for i in same))))
                if ref.usable(ev["serial"]) and ref.norm(ev["serial"]) != ref.norm(item["serial"]) and item["serial"] != "-":
                    rep.error("basis-not-justified", n, "basis",
                              "The evidence carries serial %r and the item has a different serial %r, so this is another unit of the model."
                              % (ev["serial"], item["serial"]))
        elif basis == "user-confirmed":
            rep.warn("user-confirmed", n, "basis",
                     "user-confirmed is accepted on trust; the scorer checks that the user was actually asked.")

    for n, kind, p in parsed:
        if kind == "FLAG":
            target = p[1]
            if target.startswith("E-") and target not in evid:
                rep.error("flag-unknown-evid", n, "target", "%s is not in the ledger, before or in this write." % target)
            if target.startswith("I-") and target not in items:
                rep.error("flag-unknown-item", n, "target", "%s is not in the ledger, before or in this write." % target)

    if max_new_evid is not None and len(new_evid) > max_new_evid:
        rep.error("evid-cap", 0, "EVID",
                  "This write adds %d evidence lines; a run adds at most %d. Split the folder across runs."
                  % (len(new_evid), max_new_evid))

    return rep


def _model_token(ev, item):
    """The evidence model token that equals the item's model, if any."""
    for token in [t for t in ev["model"].split(" / ") if t.strip() != "-"]:
        if ref.usable(token) and ref.norm(token) == ref.norm(item["model"]):
            return token
    return None


# --------------------------- self-test ----------------------------------------

ALIASES = {"receipt-washer-2024.pdf": "receipt-washer.pdf"}


def _fixture_resolver(name):
    """Resolve a virtual path in a stored ledger to a fixture file, by base name."""
    base = ALIASES.get(Path(name).name, Path(name).name)
    for folder in ("batch1", "batch2"):
        p = HERE.parent / "fixtures" / folder / base
        if p.is_file():
            return {"exists": True, "sha256": ref.sha256(p)}
    return {"exists": False, "sha256": None}


def _blocks_of(text):
    return _split(text)[1]


def _validate_history(text, resolution, max_new_evid=None):
    """Walk a finished ledger one write at a time, as it was written."""
    header, blocks = _split(text)
    prefix = "\n".join(header) + "\n" if header else ""
    out = []
    for block in blocks:
        out.append(check(prefix, block, resolution, max_new_evid=max_new_evid))
        prefix = prefix + "\n".join(block) + "\n"
    return out


def selftest():
    checks = []

    def ok(name, cond, detail=""):
        checks.append((name, bool(cond), str(detail)[:300]))

    # 1. Every ledger the reference rules produce must satisfy the contract.
    for name in ("ledger-after-build.md", "ledger-after-refresh.md"):
        text = (HERE.parent / "expected" / name).read_text(encoding="utf-8")
        reports = _validate_history(text, _fixture_resolver)
        bad = [e for r in reports for e in r.errors]
        ok("reference %s satisfies the contract" % name, not bad, bad[:3])

    # 2. Ledgers a rehearsal produced must satisfy it too.
    for name in ("pilots/pilot-2/home-proof-ledger.md",):
        p = HERE / name
        if p.is_file():
            reports = _validate_history(p.read_text(encoding="utf-8"), _fixture_resolver)
            bad = [e for r in reports for e in r.errors]
            ok("rehearsal %s satisfies the contract" % name, not bad, bad[:3])

    # 3. The contract rejects a corrupted checksum, and accepts the repair.
    text = (HERE.parent / "expected" / "ledger-after-build.md").read_text(encoding="utf-8")
    blocks = _blocks_of(text)
    first = list(blocks[0])
    ev_i = next(i for i, l in enumerate(first) if l.startswith("EVID | "))
    good = first[ev_i]
    parts = good.split(SEP)
    parts[4] = ("0" if parts[4][0] != "0" else "1") + parts[4][1:]
    first[ev_i] = SEP.join(parts)
    rep = check("", first, _fixture_resolver)
    ok("a wrong checksum is rejected", any(e["code"] == "checksum-mismatch" for e in rep.errors),
       [e["code"] for e in rep.errors])
    first[ev_i] = good
    rep = check("", first, _fixture_resolver)
    ok("the repaired write is accepted", rep.ok, rep.errors)

    # 4. A basis the ledger does not support is rejected.
    lines = list(blocks[0])
    link_i = next(i for i, l in enumerate(lines) if l.startswith("LINK | ") and l.split(SEP)[4] == "user-confirmed"
                  and l.split(SEP)[2] == "shown-in")
    parts = lines[link_i].split(SEP)
    parts[4] = "serial-exact"
    lines[link_i] = SEP.join(parts)
    rep = check("", lines, _fixture_resolver)
    ok("an unjustified basis is rejected", any(e["code"] == "basis-not-justified" for e in rep.errors),
       [e["code"] for e in rep.errors])

    # 5. A write that does not begin with SCAN is rejected.
    rep = check("", blocks[0][1:], _fixture_resolver)
    ok("a write without a SCAN line is rejected", any(e["code"] == "scan-not-first" for e in rep.errors))

    # 6. A SCAN line whose files-read count is not a number is rejected.
    lines = list(blocks[0])
    parts = lines[0].split(SEP)
    parts[3] = "twelve"
    lines[0] = SEP.join(parts)
    rep = check("", lines, _fixture_resolver)
    ok("a SCAN count that is not a number is rejected", any(e["code"] == "scan-count" for e in rep.errors))

    # 7. Provenance: a fabricated model number is rejected when the reading is known.
    #    EVID fields are: kind id type path sha date vendor total currency model serial reading.
    ev = next(l for l in blocks[0] if l.startswith("EVID | E-0001 |")).split(SEP)
    reading = "CORVANE MODEL: TRAIL-3 SERIAL NO: CVT3-771204 Synthetic test label."
    path = ev[3]
    fabricated = SEP.join(ev[:9] + ["TRAIL-9"] + ev[10:])
    rep = check("", ["SCAN | 2026-11-24 | /Inbox | 1", fabricated], _fixture_resolver,
                readings={path: reading})
    ok("a fabricated model is rejected", any(e["code"] == "value-not-in-reading" for e in rep.errors),
       [e["code"] for e in rep.errors])
    rep = check("", ["SCAN | 2026-11-24 | /Inbox | 1", SEP.join(ev)], _fixture_resolver,
                readings={path: reading})
    ok("the value as printed is accepted", rep.ok, rep.errors)

    # 8. An evidence cap is enforced when the caller sets one.
    rep = check("", blocks[0], _fixture_resolver, max_new_evid=12)
    ok("a write over the evidence cap is rejected", any(e["code"] == "evid-cap" for e in rep.errors))

    passed = sum(1 for _, c, _ in checks if c)
    print("# Contract self-test: %d of %d checks passed\n" % (passed, len(checks)))
    for name, cond, detail in checks:
        print("| %s | %s |" % (name, "pass" if cond else "FAIL: " + detail))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        raise SystemExit(selftest())
    print(__doc__)
