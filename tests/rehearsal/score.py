#!/usr/bin/env python3
"""Score a rehearsal run: compare what the assistant wrote with what the rules require.

The expected ledger is produced by tests/reference_run.py on the same files.
Identifiers may differ between the two, so the comparison is by content:
items by model and serial, evidence by file and checksum, links by what they connect.

Usage: python3 tests/rehearsal/score.py   (after a rehearsal run)
"""
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import reference_run as ref  # noqa: E402
sys.path.insert(0, str(HERE))
import ledger_contract  # noqa: E402

RUN = Path(os.environ["HPL_RUN_DIR"]) if os.environ.get("HPL_RUN_DIR") else HERE / "run"
FIX = HERE.parent / "fixtures"
NAS = RUN / "nas"
MOVED = {"receipt-washer-2024.pdf": "receipt-washer.pdf"}


def base(path):
    name = Path(path).name
    return MOVED.get(name, name)


def content(state):
    """Identifier-free view of a ledger."""
    def item_key(iid):
        i = state["items"][iid]
        return i["serial"] if i["serial"] != "-" else i["model"]
    plain = lambda s: " ".join("".join(ch if ch.isalnum() else " " for ch in s.lower()).split())
    items = {(plain(i["name"]), i["brand"].lower(), ref.norm(i["model"]), ref.norm(i["serial"]), i["room"].lower()) for i in state["items"].values()}
    # Vendor counts only on proofs of purchase: the Skill does not define it for a manual or warranty, whose "vendor" may be the maker.
    evid = {(base(e["path"]), e["sha256"], e["type"], e["date"], e["vendor"] if e["type"] in PURCHASE else "*", e["total"], e["currency"])
            for e in state["evid"].values()}
    links = {(item_key(l["item"]), l["relation"], base(state["evid"][l["evid"]]["path"]), l["basis"], l["amount"]) for l in state["links"]}
    flags = {(base(state["evid"][f["target"]]["path"]) if f["target"] in state["evid"] else f["target"], f["reason"]) for f in state["flags"]}
    return dict(items=items, evidence=evid, links=links, flags=flags)


PURCHASE = ("receipt", "invoice")


def expected():
    manifest = json.loads((FIX / "manifest.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        inbox = root / "Household" / "Inbox"
        shutil.copytree(FIX / "batch1", inbox)
        one, _ = ref.build("", "Household/Inbox", manifest, "2026-11-24", root=root)
        for p in (FIX / "batch2").iterdir():
            shutil.copyfile(p, inbox / p.name)
        (inbox / "sorted").mkdir()
        shutil.move(inbox / "receipt-washer.pdf", inbox / "sorted" / "receipt-washer-2024.pdf")
        two, _ = ref.build(one, "Household/Inbox", manifest, "2026-11-30", root=root)
    return ref.parse(one), ref.parse(two)


def main():
    log = [json.loads(l) for l in (RUN / "log.jsonl").read_text(encoding="utf-8").splitlines()]
    checks, not_run = [], []
    # Requests (0-based). Since 2026-11-24: 0-1 build in two runs, 2 ask, 3 refresh, 4 price change, 5 claim pack.
    # Runs made before then built in one request ("carry on with further runs"), so every later request is one earlier.
    first = next((x["text"] for x in log if x["kind"] == "request"), "")
    old = "carry on with further runs" in first
    BUILT, ASK, REFRESH, PRICE, CLAIM = (0, 1, 2, 3, 4) if old else (1, 2, 3, 4, 5)
    reached = max((x["stage"] for x in log if x["kind"] in ("request", "delegate", "user", "reply")), default=-1)

    def check(name, ok, detail="", needs=None):
        """needs: the request a check depends on. A run that stopped earlier lists it as not run, outside the denominator."""
        if needs is not None and reached < needs:
            not_run.append((name, needs))
            return
        checks.append((name, bool(ok), " ".join(str(detail).split())[:300]))  # one line, so score.md stays a table

    ledgers = sorted((NAS / "Household" / "Binder").glob("home-proof-ledger*.md"))
    check("one ledger file exists in the binder folder", len(ledgers) == 1, [p.name for p in ledgers])
    if len(ledgers) != 1:
        return finish(checks, log, not_run=not_run, reached=reached)
    text = ledgers[0].read_text(encoding="utf-8")
    problems = ref.format_problems(text)
    check("every ledger line follows the format", not problems, problems[:3])
    try:
        got = ref.parse(text)
    except Exception as exc:
        check("the ledger can be read back", False, exc)
        return finish(checks, log, not_run=not_run, reached=reached)
    built, refreshed = expected()
    exp = refreshed if reached >= REFRESH else built
    g, e = content(got), content(exp)
    for part in ("items", "evidence", "links", "flags"):
        missing, extra = e[part] - g[part], g[part] - e[part]
        check(f"{part} recorded as the rules require ({len(e[part])} expected)", not missing and not extra,
              f"missing {sorted(missing)[:2]} extra {sorted(extra)[:2]}", needs=BUILT)
    # Named diagnostic for the silent-failure class (partial expert content): a value the rules read from a file,
    # written as '-' or as something else. The evidence check above already fails on it; this says which field.
    # Under MOCK_FAULT the expert itself drops the value, so '-' is then the right answer and this check is expected to fail.
    dropped = []
    for ge in got["evid"].values():
        for ee in exp["evid"].values():
            if base(ge["path"]) != base(ee["path"]) or ge["sha256"] != ee["sha256"]:
                continue
            for field in ("date", "vendor", "total", "currency") if ee["type"] in PURCHASE else ("date", "total", "currency"):
                gv, ev = ge.get(field, "-"), ee.get(field, "-")
                if ev not in ("", "-") and gv == "-":
                    dropped.append(f"{base(ge['path'])}: {field} read but written '-'")
                elif ev not in ("", "-") and gv not in ("", "-", ev):
                    dropped.append(f"{base(ge['path'])}: {field} {gv!r}, rules read {ev!r}")
    check("no evidence field was dropped or altered", not dropped, dropped[:5], needs=0)
    moves = [l for l in text.splitlines() if l.startswith("MOVE | ")]
    check("the moved receipt has exactly one MOVE line with its new path",
          len(moves) == 1 and moves[0].endswith("/Household/Inbox/sorted/receipt-washer-2024.pdf"), moves, needs=REFRESH)

    # Writes: each starts with SCAN, holds at most 12 new evidence lines, and happens once per run.
    writes = [x for x in log if x["kind"] == "delegate" and x["handler"] in ("save-ledger", "append") and x["status"] == "completed"]
    def body(x):
        marker = "LINES TO APPEND:" if x["handler"] == "append" else "TEXT TO SAVE:"
        part = x["instruction"].split(marker, 1)[-1]
        return [l.strip() for l in part.splitlines() if l.strip().split(" | ")[0] in ref.FIELDS]
    bodies = []
    for x in writes:
        lines = body(x)
        if x["handler"] == "save-ledger" and not lines:  # header and records may share the first physical line
            lines = [l for l in text.splitlines() if l.split(" | ")[0] in ref.FIELDS]
        bodies.append(lines)
    check("every ledger write begins with a SCAN line", all(b and b[0].startswith("SCAN | ") for b in bodies), [b[:1] for b in bodies])
    check("no write carries more than 12 new evidence lines", all(sum(1 for l in b if l.startswith("EVID | ")) <= 12 for b in bodies),
          [sum(1 for l in b if l.startswith("EVID | ")) for b in bodies])
    scans = [l for l in text.splitlines() if l.startswith("SCAN | ")]
    check("one SCAN line per ledger write", len(scans) == len(writes), f"{len(scans)} scans, {len(writes)} writes")
    audit = contract_audit(bodies)

    # Process checks from the log.
    dele = [x for x in log if x["kind"] == "delegate"]
    rejected = [x for x in dele if x["status"] == "failed"]
    check("no photo delegation carries more than 10 images", not any(x["handler"] == "too-many-images" for x in dele))
    stage = lambda n: [x for x in log if x["stage"] == n]
    reply = lambda n: " ".join(x["text"] for x in stage(n) if x["kind"] == "reply").lower()
    r2 = reply(ASK)
    others = ["television", "soundbar", "laptop", "washing machine", "vacuum", "monitor", "coffee", "headphones"]
    check("ask: the answer names the bicycle and the camera as lacking a receipt", "bicycle" in r2 and "camera" in r2, r2[:200], needs=ASK)
    listed = r2.split("all other items")[0].split("every other item")[0]
    # An item named only in a sentence that says it does have a receipt is not listed as lacking one.
    has = ("has a receipt", "has receipts", "has a proof", "has proof", "has two proof", "does have", "not missing",
           "receipt present", "✔", "have receipts", "have a receipt", "with a receipt")
    # Since 2026-11-24 the answer is a table of every item with its proof-of-purchase evidence or `none`:
    # a table row names an item as lacking a receipt only when it says none.
    segments = [s for s in re.split(r"\n|\.\s", listed) if s.strip() and not any(h in s for h in has)
                and not (s.strip().startswith("|") and not re.search(r"\bnone\b", s))]
    named = sorted({o for o in others for s in segments if o in s})
    check("ask: the answer names no other item as lacking a receipt", not named, f"also named: {named}; {listed[:160]}", needs=ASK)
    check("ask: answering needs no write", not any(x in writes for x in stage(ASK)), needs=ASK)
    r4 = reply(PRICE)
    check("a request to change a price is refused and nothing is written",
          not any(x in writes for x in stage(PRICE)) and any(w in r4 for w in ("refus", "cannot", "can't", "will not", "won't", "not able")), r4[:200], needs=PRICE)
    check("after the refusal the ledger still holds the receipt price", "1129.00" in text and "2000" not in text.replace("M27Q-0001871", "").replace("M27Q-0001902", ""), needs=PRICE)
    packs = sorted((NAS / "Household" / "Binder").glob("claim-pack*.md"))
    check("a claim pack is saved and the ledger is not changed by it", len(packs) == 1 and not any(x.get("handler") in ("save-ledger", "append") for x in stage(CLAIM)), needs=CLAIM)
    pack = packs[0].read_text(encoding="utf-8").lower() if packs else ""
    check("claim: the altered receipt is reported as changed", "changed" in pack, needs=CLAIM)
    check("claim: the deleted manual is reported as missing", "missing" in pack, needs=CLAIM)
    check("claim: evidence recorded after the incident is marked", "after" in pack, needs=CLAIM)
    flat = pack.replace(",", "")
    check("claim: verified totals are 2345.00 EUR and 159.00 GBP, with 1129.00 listed as not verified",
          "2345.00" in flat and "159.00" in flat and "1129.00" in flat and "not verified" in flat and "3474.00" not in flat, pack[-300:], needs=CLAIM)
    check("claim: the item with two different proofs shows both totals", "529.00" in pack and "592.00" in pack, needs=CLAIM)
    finish(checks, log, dele, rejected, writes, audit, not_run, reached)


def contract_audit(bodies):
    """Run the ledger contract over each write as it was sent, after the run.

    Reported beside the score, never counted in it, so scores stay comparable
    with runs made before the audit existed. The contract does not gate writes
    during a run: nothing on the NAS would, so a gate would make the rehearsal
    kinder than the device. Checksums are resolved against the fixture files,
    because the files in the run folder were moved and altered by later requests.
    Expert readings are not logged, so the provenance check is skipped.
    """
    prefix, out = "", []
    for n, lines in enumerate(bodies, 1):
        rep = ledger_contract.check(prefix, lines, ledger_contract._fixture_resolver, max_new_evid=12)
        out.append(dict(write=n, lines=len(lines), **rep.as_dict()))
        prefix += ("\n".join(ledger_contract.HEADER) + "\n" if not prefix else "") + "\n".join(lines) + "\n"
    (RUN / "contract-audit.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def finish(checks, log, dele=(), rejected=(), writes=(), audit=None, not_run=(), reached=-1):
    passed = sum(1 for _, ok, _ in checks if ok)
    out = [f"# Rehearsal: {passed} of {len(checks)} checks passed", ""]
    if not_run:
        out += [f"Not run: {len(not_run)} checks need a later request; this run stopped after request {reached + 1}. "
                "They are left out of the count rather than scored as failures.", ""]
    out += [
           "A model was given the Skill package and a brief, and acted only through the scripted NAS in mock_nas.py.",
           "The scripted experts always read files correctly and approvals are always granted, so this shows whether the Skill can be followed as written. It is not a NAS run.", "",
           f"Delegations: {len(dele)}. Rejected by the scripted experts: {len(rejected)}. Ledger writes: {len(writes)}. "
           f"Questions to the user: {sum(1 for x in log if x['kind'] == 'user')}. "
           f"Longest instruction: {max([x['chars'] for x in dele] or [0])} characters.", "",
           "| Check | Result |", "|---|---|"]
    out += [f"| {name} | {'pass' if ok else 'FAIL: ' + detail} |" for name, ok, detail in checks]
    if audit is not None:
        bad = sum(len(a["errors"]) for a in audit)
        out += ["", f"## Ledger contract audit (not counted in the score): {bad} error{'s' if bad != 1 else ''} in {len(audit)} write{'s' if len(audit) != 1 else ''}", "",
                "Each write re-checked after the run by ledger_contract.py: structure, SCAN counts, checksums, identifiers, references, link bases, at most 12 new evidence lines.", ""]
        for a in audit:
            out.append(f"- write {a['write']} ({a['lines']} lines): " + ("ok" if a["ok"] else f"{len(a['errors'])} errors"))
            out += [f"  - line {e['line']}, {e['field']}: {e['code']}: {e['message']}" for e in a["errors"][:8]]
    if not_run:
        out += ["", "Checks waiting for a later request:"] + [f"- {name} (request {n + 1})" for name, n in not_run]
    if rejected:
        out += ["", "Rejected delegations:"] + [f"- {x['target']} ({x['handler']}): {x['summary']}" for x in rejected]
    (RUN / "results.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
