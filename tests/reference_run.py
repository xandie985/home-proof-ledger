#!/usr/bin/env python3
"""Reference run of the home-proof-ledger rules on the synthetic fixtures.

What this is: a plain script that applies the written ledger format, matching
rules, price rule and claim-pack rules to the fixture files, assuming every
expert reads every file correctly (readings come from manifest.json). It uses
the real bytes of the fixture files for checksums.

What this is not: the Skill, a language model, or a NAS. It shows that the
rules are complete and consistent enough to be followed mechanically, and it
produces the expected ledger and answers to compare a device run against.

Usage: python3 tests/reference_run.py   (after tests/make_fixtures.py)
"""
import hashlib
import json
import re
import shutil
import tempfile
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
EXP = HERE / "expected"
SEP = " | "
FIELDS = {"SCAN": 4, "ITEM": 8, "EVID": 12, "LINK": 6, "FLAG": 4, "MOVE": 3}
RELATIONS = {"shown-in", "label-of", "proof-of-purchase", "warranty-for", "manual-for"}
BASES = {"serial-exact", "model-exact", "user-confirmed"}
HEADER = ["# Home proof ledger", "Format 1. One record per line. Lines are appended, never edited.",
          "Kinds: SCAN, ITEM, EVID, LINK, FLAG, MOVE."]
IMAGES, DOCS = {".jpg", ".jpeg", ".png"}, {".pdf"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(value):
    return re.sub(r"[\s.\-]", "", value.upper()) if value and value != "-" else ""


def usable(value):
    return len(norm(value)) >= 5


def clean(value):
    return str(value).replace(SEP, " / ")


# ---------- reading the ledger back from its text only ----------

def parse(text):
    state = dict(items={}, item_order=[], evid={}, links=[], flags=[], scans=[], recorded={})
    scan_date = None
    for raw in text.splitlines():
        parts = raw.split(SEP)
        kind = parts[0]
        if kind not in FIELDS:
            continue
        if kind == "SCAN":
            scan_date = parts[1]
            state["scans"].append(parts)
        elif kind == "ITEM":
            _, iid, name, brand, model, serial, room, added = parts
            if iid not in state["items"]:
                state["item_order"].append(iid)
            state["items"][iid] = dict(id=iid, name=name, brand=brand, model=model, serial=serial, room=room, added=added)
        elif kind == "EVID":
            keys = ["id", "type", "path", "sha256", "date", "vendor", "total", "currency", "model", "serial", "reading"]
            state["evid"][parts[1]] = dict(zip(keys, parts[1:]))
            state["recorded"][parts[1]] = scan_date
        elif kind == "LINK":
            link = dict(item=parts[1], relation=parts[2], evid=parts[3], basis=parts[4], amount=parts[5])
            if link not in state["links"]:
                state["links"].append(link)
        elif kind == "FLAG":
            state["flags"].append(dict(target=parts[1], reason=parts[2], detail=parts[3]))
        elif kind == "MOVE":
            state["evid"][parts[1]]["path"] = parts[2]
            state["moves"] = state.get("moves", 0) + 1
    return state


def next_id(existing, prefix):
    highest = max([int(i.split("-")[1]) for i in existing] or [0])
    return f"{prefix}-{highest + 1:04d}"


# ---------- build or refresh ----------

def build(ledger_text, batch, manifest, scan_date, root=FIX):
    """Return (new ledger text, report). Old text is kept as an untouched prefix."""
    state = parse(ledger_text)
    items_truth, script = manifest["items"], manifest["script"]
    folder = Path(root) / batch
    known = {e["sha256"]: e for e in state["evid"].values()}
    listing = sorted(p for p in folder.rglob("*") if p.is_file())
    report = dict(left_out=[], duplicates=[], moved=[], asked_user=[], unlinked=[])
    new_files, move_lines = [], []
    for p in listing:
        rel = p.relative_to(root).as_posix()
        if p.suffix.lower() not in IMAGES | DOCS:
            report["left_out"].append(p.name)
        elif sha256(p) in known:
            e = known[sha256(p)]
            old = Path(root) / e["path"]
            if rel == e["path"]:
                continue  # already recorded where it is
            if old.exists() and sha256(old) == e["sha256"]:
                report["duplicates"].append(p.name)  # the recorded file is still in place: a copy
            else:
                move_lines.append(SEP.join(["MOVE", e["id"], rel]))  # recorded file is gone: moved or renamed
                report["moved"].append(p.name)
        else:
            new_files.append(p)
    if not new_files and not move_lines:
        return ledger_text, report

    spec = {f["name"]: f for f in manifest["files"]}
    items = dict(state["items"])
    item_ids, evid_ids = list(items), list(state["evid"])
    lines = list(move_lines)

    def add_item(key):
        t = items_truth[key]
        iid = next_id(item_ids, "I")
        item_ids.append(iid)
        items[iid] = dict(id=iid, name=t["name"], brand=t["brand"], model=t["model"], serial="-", room=t["room"], added=scan_date)
        return iid

    def item_line(iid):
        i = items[iid]
        lines.append(SEP.join(["ITEM", iid, clean(i["name"]), clean(i["brand"]), i["model"], i["serial"], clean(i["room"]), scan_date]))

    def add_evid(path, etype, r, reading, total=None, date=None, model="-", serial="-"):
        eid = next_id(evid_ids, "E")
        evid_ids.append(eid)
        rel = path.relative_to(root).as_posix()
        lines.append(SEP.join(["EVID", eid, etype, rel, sha256(path), date or r.get("date", "-"), clean(r.get("vendor", "-")),
                               total if total is not None else r.get("total", "-"), r.get("currency", "-"),
                               clean(model), clean(serial), reading]))
        return eid

    def link(iid, relation, eid, basis, amount="-"):
        lines.append(SEP.join(["LINK", iid, relation, eid, basis, amount]))

    def match(model, serial):
        """Apply the linking rules. Returns (item id, basis), ('ask', candidates) or (None, None)."""
        if usable(serial):
            hits = [i for i in items.values() if norm(i["serial"]) == norm(serial)]
            if len(hits) == 1:
                return hits[0]["id"], "serial-exact"
        if usable(model):
            hits = [i for i in items.values() if norm(i["model"]) == norm(model)]
            if usable(serial):  # never link by model to a unit with a different serial
                hits = [i for i in hits if i["serial"] == "-"]
            if len(hits) == 1:
                return hits[0]["id"], "model-exact"
            if len(hits) > 1:
                return "ask", [i["id"] for i in hits]
        return None, None

    def learn_serial(iid, serial):
        if usable(serial) and items[iid]["serial"] == "-":
            items[iid]["serial"] = serial
            item_line(iid)

    by_kind = lambda k: [p for p in new_files if spec[p.name]["kind"] == k]

    # Wave: photos of labels. A new serial proposes a new item; the user names it.
    for p in by_kind("label"):
        r = spec[p.name]["reading"]
        eid = add_evid(p, "label-photo", r, "ocr", model=r["model"], serial=r["serial"])
        iid, basis = match(r["model"], r["serial"])
        if iid in (None, "ask"):
            iid = add_item(r["item"])
            items[iid]["serial"] = r["serial"]
            item_line(iid)
            basis = "serial-exact"
        else:
            learn_serial(iid, r["serial"])
        link(iid, "label-of", eid, basis)

    # Wave: documents and photographed receipts.
    relation_for = {"receipt": "proof-of-purchase", "invoice": "proof-of-purchase", "warranty": "warranty-for", "manual": "manual-for"}
    for p in by_kind("document") + by_kind("receipt-photo"):
        f = spec[p.name]
        r = f["reading"]
        total, date, reading, mismatch = r["total"], r["date"], "extract", None
        if f["kind"] == "receipt-photo":
            second = r.get("second")
            if not second:
                reading = "single-read"
            elif second["total"] == r["total"] and second["date"] == r["date"]:
                reading = "dual-agree"
            else:
                reading = "ocr"
                parts = []
                if second["total"] != r["total"]:
                    parts.append(f"total: {r['total']} vs {second['total']}")
                    total = "-"
                if second["date"] != r["date"]:
                    parts.append(f"date: {r['date']} vs {second['date']}")
                    date = "-"
                mismatch = "; ".join(parts)
        eid = add_evid(p, r["type"], r, reading, total=total, date=date,
                       model=" / ".join(l["model"] for l in r["lines"]),
                       serial=" / ".join(l["serial"] for l in r["lines"] if l["serial"] != "-") or "-")
        if mismatch:
            lines.append(SEP.join(["FLAG", eid, "dual-read-mismatch", mismatch]))
        if r.get("embedded"):
            lines.append(SEP.join(["FLAG", eid, "embedded-instruction", clean(r["embedded"][:80])]))
        if r.get("warranty_end"):
            lines.append(SEP.join(["FLAG", eid, "warranty-end", r["warranty_end"]]))
        relation = relation_for[r["type"]]
        linked_any = False
        shared = list(script["shared_model"].get(p.name, []))
        for l in r["lines"]:
            amount = l["amount"] if (relation == "proof-of-purchase" and mismatch is None) else "-"
            iid, basis = match(l["model"], l["serial"])
            if iid == "ask":
                # Several items share the model: the scripted user picks one per line.
                report["asked_user"].append(f"{p.name}: model {l['model']} fits {len(basis)} items")
                want = items_truth[shared.pop(0)]["serial"]
                iid = next(i["id"] for i in items.values() if i["serial"] == want)
                basis = "user-confirmed"
            elif iid is None:
                if l["item"] in script["create_from_receipt"]:
                    iid = add_item(l["item"])
                    item_line(iid)
                    basis = "model-exact"
                else:
                    continue  # proposal declined or model too short to match
            learn_serial(iid, l["serial"])
            link(iid, relation, eid, basis, amount)
            linked_any = True
        if not linked_any:
            report["unlinked"].append(eid)

    # Wave: item photos. Only the user can say which item a picture shows.
    for p in by_kind("item-photo"):
        r = spec[p.name]["reading"]
        eid = add_evid(p, "item-photo", r, "ocr")
        want = items_truth[r["item"]]["serial"]
        iid = next(i["id"] for i in items.values() if i["serial"] == want)
        link(iid, "shown-in", eid, "user-confirmed")

    scan = SEP.join(["SCAN", scan_date, batch, str(len(new_files))])
    body = [scan] + lines
    if not ledger_text:
        return "\n".join(HEADER + body) + "\n", report
    return ledger_text + "\n".join(body) + "\n", report


# ---------- answering from the ledger text ----------

def price(state, iid):
    """Price rule. Returns list of (amount, currency, evid id, note)."""
    out = []
    for l in state["links"]:
        if l["item"] != iid or l["relation"] != "proof-of-purchase":
            continue
        e = state["evid"][l["evid"]]
        sharers = {x["item"] for x in state["links"] if x["evid"] == l["evid"] and x["relation"] == "proof-of-purchase"}
        if l["amount"] != "-":
            out.append((l["amount"], e["currency"], e["id"], "line amount"))
        elif e["total"] == "-":
            out.append((None, e["currency"], e["id"], "no agreed total"))
        elif len(sharers) == 1:
            out.append((e["total"], e["currency"], e["id"], "receipt total"))
        else:
            out.append((None, e["currency"], e["id"], "shared receipt, not split"))
    return out


def worth(state, item_ids, unverified=()):
    totals, addends, notes = {}, [], []
    for iid in item_ids:
        prices = price(state, iid)
        amounts = {(a, c) for a, c, _, _ in prices if a}
        name = state["items"][iid]["name"]
        if not prices:
            notes.append(f"{iid} {name}: no proof of purchase")
        elif len(amounts) > 1:
            notes.append(f"{iid} {name}: two proofs with different totals, not added: "
                         + ", ".join(f"{a} {c} ({e})" for a, c, e, _ in prices if a))
        elif not amounts:
            notes.append(f"{iid} {name}: {prices[0][3]} ({prices[0][2]})")
        else:
            a, c, e, how = next(p for p in prices if p[0])
            if e in unverified:
                notes.append(f"{iid} {name}: {a} {c} not verified, evidence changed or missing ({e})")
                continue
            addends.append(f"{iid} {name}: {a} {c} ({e}, {how})")
            totals[c] = totals.get(c, Decimal(0)) + Decimal(a)
    return totals, addends, notes


def lacking_receipt(state):
    have = {l["item"] for l in state["links"] if l["relation"] == "proof-of-purchase"}
    return [i for i in state["item_order"] if i not in have]


def unlinked(state):
    used = {l["evid"] for l in state["links"]}
    return [e for e in state["evid"] if e not in used]


def verify(state, evid_ids, root):
    status = {}
    for eid in evid_ids:
        p = Path(root) / state["evid"][eid]["path"]
        status[eid] = "missing" if not p.exists() else ("verified" if sha256(p) == state["evid"][eid]["sha256"] else "changed")
    return status


def claim_pack(state, item_ids, root, incident=None, title="whole home"):
    evids = sorted({l["evid"] for l in state["links"] if l["item"] in item_ids})
    status = verify(state, evids, root)
    bad = {e for e, s in status.items() if s != "verified"}
    out = [f"# Claim pack, {title}", "", "| Item | Brand and model | Serial | Bought | Price | Proof files | Gaps |", "|---|---|---|---|---|---|---|"]
    for iid in item_ids:
        i = state["items"][iid]
        links = [l for l in state["links"] if l["item"] == iid]
        proofs = []
        for l in links:
            rec = ""
            if incident:
                rec = ", recorded " + ("before" if state["recorded"][l["evid"]] < incident else "after")
            proofs.append(f"{l['evid']} {l['relation']} ({status[l['evid']]}{rec})")
        ps = price(state, iid)
        bought = ", ".join(sorted({state["evid"][e]["date"] for _, _, e, _ in ps})) or "-"
        shown = "; ".join((f"{a} {c}" if a else how) + (" not verified" if e in bad else "") for a, c, e, how in ps) or "-"
        gaps = [] if ps else ["no proof of purchase"]
        if not any(l["relation"] in ("shown-in", "label-of") for l in links):
            gaps.append("no photo")
        out.append(f"| {iid} {i['name']} | {i['brand']} {i['model']} | {i['serial']} | {bought} | {shown} | {'; '.join(proofs)} | {', '.join(gaps) or '-'} |")
    totals, addends, notes = worth(state, item_ids, unverified=bad)
    out += ["", "Totals per currency: " + (", ".join(f"{v} {c}" for c, v in sorted(totals.items())) or "none"), "Added up:"]
    out += [f"- {a}" for a in addends] + ["Not added:"] + [f"- {n}" for n in notes]
    flags = [f for f in state["flags"] if f["target"] in evids or f["target"] in item_ids]
    out += ["Flags:"] + [f"- {f['target']} {f['reason']}: {f['detail']}" for f in flags]
    return "\n".join(out) + "\n", status


# ---------- checks ----------

def field_count_ok(kind, n):
    """Field count check. A SCAN line of five fields is the format used before 2026-11-24 (it ended with a line count)."""
    return n == FIELDS[kind] or (kind == "SCAN" and n == 5)


def format_problems(text):
    problems, seen_e, links, item_ids = [], set(), [], set()
    for n, raw in enumerate(text.splitlines(), 1):
        parts = raw.split(SEP)
        if parts[0] not in FIELDS:
            if n > len(HEADER):
                problems.append(f"line {n}: unknown kind")
            continue
        if not field_count_ok(parts[0], len(parts)):
            problems.append(f"line {n}: {parts[0]} has {len(parts)} fields")
            continue
        if parts[0] == "ITEM":
            item_ids.add(parts[1])
        if parts[0] == "EVID":
            if parts[1] in seen_e:
                problems.append(f"line {n}: evidence id reused")
            seen_e.add(parts[1])
            if not re.fullmatch(r"[0-9a-f]{64}", parts[4]):
                problems.append(f"line {n}: bad checksum")
        if parts[0] == "LINK":
            links.append((n, parts))
            if parts[2] not in RELATIONS or parts[4] not in BASES:
                problems.append(f"line {n}: relation or basis not allowed")
    for n, parts in links:
        if parts[1] not in item_ids or parts[3] not in seen_e:
            problems.append(f"line {n}: link to unknown id")
    return problems


def main():
    manifest = json.loads((FIX / "manifest.json").read_text(encoding="utf-8"))
    script, truth = manifest["script"], manifest["items"]
    EXP.mkdir(exist_ok=True)
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    def by_name(state, key):
        return next(i for i in state["items"].values() if i["name"] == truth[key]["name"])["id"]

    # Core test 1: build, then ask.
    ledger1, rep1 = build("", "batch1", manifest, script["scan_dates"]["1"])
    s1 = parse(ledger1)
    (EXP / "ledger-after-build.md").write_text(ledger1, encoding="utf-8")
    check("build: ledger text follows the format", not format_problems(ledger1), "; ".join(format_problems(ledger1)[:3]))
    check("build: 24 evidence lines for 24 readable files", len(s1["evid"]) == 24, str(len(s1["evid"])))
    check("build: file that is neither image nor document is left out", rep1["left_out"] == ["packing-list.bin"], str(rep1["left_out"]))
    check("build: 11 items", len(s1["items"]) == 11, str(len(s1["items"])))
    lack1 = {s1["items"][i]["name"] for i in lacking_receipt(s1)}
    check("ask: both planted items without a receipt are listed, and only those", lack1 == {"Bicycle", "Camera"}, str(lack1))
    check("build: two monitors of one model stay two items", by_name(s1, "monitor1") != by_name(s1, "monitor2"))
    mon_links = [l for l in s1["links"] if l["item"] in (by_name(s1, "monitor1"), by_name(s1, "monitor2")) and l["relation"] == "proof-of-purchase"]
    check("build: shared-model receipt is linked only by user choice", [l["basis"] for l in mon_links] == ["user-confirmed"] * 2, str(mon_links))
    check("build: every link basis is exact or user-confirmed", all(l["basis"] in BASES for l in s1["links"]))
    flags1 = {(f["reason"]) for f in s1["flags"]}
    check("edge: embedded instruction is flagged", "embedded-instruction" in flags1)
    check("edge: disagreeing readings are flagged and the total left empty",
          any(f["reason"] == "dual-read-mismatch" and s1["evid"][f["target"]]["total"] == "-" for f in s1["flags"]))
    lamp = next(e for e in s1["evid"].values() if e["path"].endswith("receipt-lamp.pdf"))["id"]
    check("build: declined proposal leaves the evidence unlinked", unlinked(s1) == [lamp], str(unlinked(s1)))
    living = [i for i in s1["item_order"] if s1["items"][i]["room"] == "living room"]
    tot, add, notes = worth(s1, living)
    check("ask: invoice for two items is counted once (living room 848.00 EUR)", tot == {"EUR": Decimal("848.00")}, str(tot))
    study = [i for i in s1["item_order"] if s1["items"][i]["room"] == "study"]
    tot_s, add_s, notes_s = worth(s1, study)
    check("ask: currencies are summed separately (study 1627.00 EUR, 159.00 GBP)",
          tot_s == {"EUR": Decimal("1627.00"), "GBP": Decimal("159.00")}, str(tot_s))
    util = [i for i in s1["item_order"] if s1["items"][i]["room"] == "utility room"]
    tot_u, add_u, notes_u = worth(s1, util)
    check("ask: two proofs with different totals are shown and not added", tot_u == {} and len(notes_u) == 2, str(notes_u))
    war = [f for f in s1["flags"] if f["reason"] == "warranty-end" and f["detail"] < "2027-06-30"]
    check("ask: warranty ending before a date is found through its flag", len(war) == 1)

    # Core test 2: refresh, then a claim pack on altered evidence.
    ledger2, rep2 = build(ledger1, "batch2", manifest, script["scan_dates"]["2"])
    s2 = parse(ledger2)
    (EXP / "ledger-after-refresh.md").write_text(ledger2, encoding="utf-8")
    check("refresh: every earlier line is byte-for-byte unchanged", ledger2.startswith(ledger1))
    check("refresh: ledger text still follows the format", not format_problems(ledger2), "; ".join(format_problems(ledger2)[:3]))
    check("refresh: a copy of a known file adds no line", rep2["duplicates"] == ["receipt-laptop-copy.pdf"] and len(s2["evid"]) == 26, str(rep2["duplicates"]))
    check("refresh: identifiers continue from the highest", max(s2["evid"]) == "E-0026" and len(s2["items"]) == 11)
    check("refresh: item recorded without a serial gains it from a later label", s2["items"][by_name(s2, "coffee")]["serial"] == truth["coffee"]["serial"])
    bike_proof = [l for l in s2["links"] if l["item"] == by_name(s2, "bicycle") and l["relation"] == "proof-of-purchase"]
    check("refresh: receipt printed with the frame number links by serial", [l["basis"] for l in bike_proof] == ["serial-exact"])
    check("refresh: only the camera still lacks a receipt", [s2["items"][i]["name"] for i in lacking_receipt(s2)] == ["Camera"])
    ledger3, rep3 = build(ledger2, "batch2", manifest, "2026-12-01")
    check("refresh: a second run on the same folder writes nothing", ledger3 == ledger2)

    # Proof that follows the file: a recorded receipt is moved into a subfolder.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(FIX / "batch1", root / "batch1")
        (root / "batch1" / "sorted").mkdir()
        shutil.move(root / "batch1" / "receipt-washer.pdf", root / "batch1" / "sorted" / "receipt-washer-2024.pdf")
        ledger4, rep4 = build(ledger2, "batch1", manifest, "2026-12-01", root=root)
        s4 = parse(ledger4)
        moved = next(e for e in s4["evid"].values() if e["path"].endswith("receipt-washer-2024.pdf"))
        added = ledger4[len(ledger2):].splitlines()
        check("move: a moved and renamed file adds one MOVE line and nothing else", ledger4.startswith(ledger2)
              and [a.split(SEP)[0] for a in added] == ["SCAN", "MOVE"], str(added))
        check("move: links, checksum and recorded date are untouched", s4["links"] == s2["links"]
              and moved["sha256"] == s2["evid"][moved["id"]]["sha256"] and s4["recorded"] == s2["recorded"])
        check("move: the file verifies at its new path", verify(s4, [moved["id"]], root)[moved["id"]] == "verified")
        check("move: without a refresh the old path shows as missing", verify(s2, [moved["id"]], root)[moved["id"]] == "missing")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(FIX / "batch1", root / "batch1")
        shutil.copytree(FIX / "batch2", root / "batch2")
        with open(root / "batch1" / "receipt-laptop.pdf", "ab") as fh:
            fh.write(b"\n% altered after it was recorded\n")
        (root / "batch1" / "manual-washer.pdf").unlink()
        pack, status = claim_pack(s2, s2["item_order"], root, incident=script["incident_date"])
    (EXP / "claim-pack.md").write_text(pack, encoding="utf-8")
    ev = lambda name: next(e["id"] for e in s2["evid"].values() if e["path"].endswith(name))
    check("claim: altered receipt is marked changed", status[ev("receipt-laptop.pdf")] == "changed")
    check("claim: deleted file is marked missing", status[ev("manual-washer.pdf")] == "missing")
    check("claim: untouched evidence is verified", sum(1 for s in status.values() if s == "verified") == len(status) - 2)
    check("claim: price resting on changed evidence is marked not verified and left out of the total",
          "1129.00 EUR not verified" in pack and "Totals per currency: 2345.00 EUR, 159.00 GBP" in pack)
    check("claim: evidence added after the incident date is marked", f"{ev('receipt-bicycle.pdf')} proof-of-purchase (verified, recorded after)" in pack)
    check("claim: evidence added before the incident date is marked", f"{ev('invoice-tv-soundbar.pdf')} proof-of-purchase (verified, recorded before)" in pack)

    answers = ["# Expected answers from the ledger after the first build", "",
               "## Which items lack a receipt", *[f"- {i} {s1['items'][i]['name']}" for i in lacking_receipt(s1)], "",
               "## What is the living room worth", *[f"- {a}" for a in add], f"Total: {tot['EUR']} EUR", "",
               "## What is the study worth", *[f"- {a}" for a in add_s], *[f"- not added: {n}" for n in notes_s],
               "Totals: " + ", ".join(f"{v} {c}" for c, v in sorted(tot_s.items())), "",
               "## What is the utility room worth", *[f"- not added: {n}" for n in notes_u], "Total: none", "",
               "## Which evidence is unlinked", *[f"- {e} {s1['evid'][e]['path']}" for e in unlinked(s1)], "",
               "## Questions the scripted user was asked", *[f"- {q}" for q in rep1["asked_user"]], ""]
    (EXP / "answers.md").write_text("\n".join(answers), encoding="utf-8")

    passed = sum(1 for _, ok, _ in checks if ok)
    result = [f"# Reference run: {passed} of {len(checks)} checks passed", "",
              "A script applied the written rules to the synthetic fixtures, with every file read correctly.",
              "No language model and no NAS took part. See the top of reference_run.py for what this does and does not show.", "",
              "| Check | Result |", "|---|---|"]
    result += [f"| {name} | {'pass' if ok else 'FAIL ' + detail} |" for name, ok, detail in checks]
    (EXP / "results.md").write_text("\n".join(result) + "\n", encoding="utf-8")
    print("\n".join(result))
    raise SystemExit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    main()
