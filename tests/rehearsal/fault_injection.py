#!/usr/bin/env python3
"""Fault injection for the ledger contract.

Each case mutates one line of a real expected ledger, then asks the contract
whether the write may proceed. The point is not that every mutation must be
rejected: it is to know exactly which mistakes the gate catches, which ones it
lets through, and which valid writes it would falsely refuse.

Usage:
  python3 tests/rehearsal/fault_injection.py            # table to stdout
  python3 tests/rehearsal/fault_injection.py --json     # machine-readable
  python3 tests/rehearsal/fault_injection.py --strict   # non-zero on a missed must-catch

Run it after any change to ledger_contract.py. A new check should turn a MISS
into a CATCH; a new check must never turn a valid write into a FALSE REFUSAL.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import reference_run as ref  # noqa: E402
import ledger_contract as contract  # noqa: E402

FIX = HERE.parent / "fixtures"
EXP = HERE.parent / "expected"
SEP = ref.SEP


def resolver(vpath):
    p = FIX / vpath
    if p.is_file():
        return {"exists": True, "sha256": ref.sha256(p)}
    # The reference ledger may alias a renamed fixture; fall back to base name.
    for hit in FIX.rglob(Path(vpath).name):
        if hit.is_file():
            return {"exists": True, "sha256": ref.sha256(hit)}
    return {"exists": False, "sha256": None}


def readings_for(block):
    """What the mock experts actually read, keyed by the path in the ledger."""
    manifest = json.loads((FIX / "manifest.json").read_text())
    items = manifest["items"]
    by_name = {f["name"]: f for f in manifest["files"]}

    def text_for(f):
        if f["kind"] == "copy":
            return text_for(by_name[f["reading"]["of"]])
        if f["kind"] == "label":
            it = items[f["reading"]["item"]]
            return "%s MODEL: %s SERIAL NO: %s" % (
                it["brand"].upper(), f["reading"]["model"], f["reading"]["serial"])
        if f["kind"] in ("document", "receipt-photo"):
            r = f["reading"]
            lines = " ".join(
                "%s Model %s %s %s" % (l["desc"], l["model"],
                                       ("Serial " + l["serial"]) if l.get("serial") not in (None, "-") else "",
                                       l["amount"])
                for l in r["lines"])
            text = "%s RECEIPT Date: %s %s TOTAL %s %s" % (
                r["vendor"], r["date"], lines, r["currency"], r["total"])
            second = r.get("second")
            if second:
                text += " SECOND READING Date: %s TOTAL %s %s" % (second["date"], r["currency"], second["total"])
            return text
        return ""

    out = {}
    for line in block:
        parts = line.split(SEP)
        if parts[0] == "EVID" and len(parts) == 12:
            f = by_name.get(Path(parts[3]).name)
            out[parts[3]] = text_for(f) if f else ""
    return out


def block_of(text, index=0):
    return list(contract.split_ledger(text)[1][index])


def replace_line(block, prefix, **changes):
    """Replace a line beginning with prefix, setting positional fields by name."""
    keys = {
        "EVID": ["kind", "id", "type", "path", "sha256", "date", "vendor", "total", "currency", "model", "serial", "reading"],
        "LINK": ["kind", "item", "relation", "evid", "basis", "amount"],
        "MOVE": ["kind", "id", "path"],
        "SCAN": ["kind", "date", "folder", "files_read"],  # 4 fields since 2026-11-24
    }
    out = list(block)
    for i, line in enumerate(out):
        parts = line.split(SEP)
        if line.startswith(prefix):
            for name, value in changes.items():
                parts[keys[parts[0]].index(name)] = value
            out[i] = SEP.join(parts)
            return out
    raise AssertionError("no line starts with %r" % prefix)


def run_case(name, block, expect, readings=None, note=""):
    rep = contract.check("", block, resolver, readings=readings)
    got = "CATCH" if rep.errors else "PASS"
    if expect == "reject":
        ok = got == "CATCH"
    elif expect == "accept":
        ok = got == "PASS"
    else:  # document a known gap: the write is accepted
        ok = got == "PASS"
    return {
        "case": name,
        "expected": expect,
        "result": got,
        "as_designed": ok,
        "codes": sorted({e["code"] for e in rep.errors}),
        "warnings": sorted({w["code"] for w in rep.warnings}),
        "note": note,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    build = (EXP / "ledger-after-build.md").read_text(encoding="utf-8")
    block = block_of(build)
    readings = readings_for(block)
    cases = []

    cases.append(run_case("valid write (control)", block, "accept",
                          readings, "The unmodified first write must be accepted."))

    cases.append(run_case(
        "checksum typo", replace_line(block, "EVID | E-0001", sha256="0" * 64), "reject",
        readings, "One hex character or the whole digest wrong."))

    cases.append(run_case(
        "fabricated model", replace_line(block, "EVID | E-0010", model="NV-99Q9 / NB-210"), "reject",
        readings, "A model token no expert read from the invoice."))

    cases.append(run_case(
        "fabricated serial", replace_line(block, "EVID | E-0001", serial="CVT3-999999"), "reject",
        readings, "A serial no expert read from the label."))

    cases.append(run_case(
        "total transposed (1129 -> 1192)", replace_line(block, "EVID | E-0015", total="1192.00"), "reject",
        readings, "The reading says 1129.00, so the digits do not come from the file."))

    cases.append(run_case(
        "purchase date shifted by 9 days", replace_line(block, "EVID | E-0015", date="2025-03-01"), "reject",
        readings, "The reading says 2025-03-10, so the date does not come from the file."))

    cases.append(run_case(
        "vendor truncated", replace_line(block, "EVID | E-0015", vendor="Portside"), "known-gap",
        readings, "The reading says Portside Computers; a prefix is still printed text, so only the scorer can object."))

    empty = replace_line(block, "EVID | E-0015",
                         date="-", vendor="-", total="-", model="-", serial="-")
    empty = replace_line(empty, "LINK | I-0003 | proof-of-purchase | E-0015", basis="user-confirmed", amount="-")
    cases.append(run_case(
        "empty extraction kept as '-'", empty,
        "known-gap", readings, "A silent empty read passes; '-' is legal in every optional field, and the gate cannot know the expert saw a value."))

    scan = block[0].split(SEP)
    scan[3] = str(int(scan[3]) - 1)  # files read, kept consistent with the shorter write
    omitted = [SEP.join(scan)] + [l for l in block[1:]
                                  if not l.startswith("EVID | E-0024")
                                  and not l.startswith("LINK | I-0007 | shown-in")]
    cases.append(run_case(
        "last evidence line omitted, files-read count rebalanced",
        omitted,
        "known-gap", readings, "A file silently left out; the gate sees a self-consistent shorter write."))

    cases.append(run_case(
        "unjustified serial-exact basis",
        replace_line(block, "LINK | I-0007 | proof-of-purchase | E-0010 | model-exact", basis="serial-exact"),
        "reject", readings, "The invoice has no serial equal to the TV serial."))

    cases.append(run_case(
        "ambiguous model-exact basis",
        replace_line(block, "LINK | I-0004 | proof-of-purchase | E-0016 | user-confirmed", basis="model-exact"),
        "reject", readings, "Two units share M27-QHD; only the user can choose."))

    cases.append(run_case(
        "reused evidence identifier",
        replace_line(block, "EVID | E-0016", id="E-0001"), "reject",
        readings, "A second file claims an existing identifier."))

    cases.append(run_case(
        "missing field",
        [block[0]] + [l.rsplit(SEP, 1)[0] if l.startswith("EVID | E-0002") else l for l in block[1:]],
        "reject", readings, "An EVID line with 11 fields instead of 12."))

    cases.append(run_case(
        "write without SCAN", block[1:], "reject", readings,
        "Every write must open with exactly one SCAN line."))

    cases.append(run_case(
        "MOVE to a different file",
        block + ["MOVE | E-0001 | batch1/photo-bicycle.jpg"], "reject", readings,
        "The new path does not carry the recorded checksum, so it is not the same file."))

    missed = [c for c in cases if c["expected"] == "reject" and not c["as_designed"]]
    gaps = [c for c in cases if c["expected"] == "known-gap"]
    false_refusals = [c for c in cases if c["expected"] == "accept" and not c["as_designed"]]

    if args.json:
        print(json.dumps({"cases": cases, "missed": len(missed), "gaps": len(gaps),
                          "false_refusals": len(false_refusals)}, indent=1))
    else:
        print("# Ledger contract fault injection\n")
        print("| Case | Expected | Result | Codes |")
        print("|---|---|---|---|")
        for c in cases:
            print("| %s | %s | %s | %s |" % (c["case"], c["expected"], c["result"], ", ".join(c["codes"]) or "-"))
        caught = sum(1 for c in cases if c["expected"] == "reject" and c["as_designed"])
        print("\n%d cases: %d rejected as designed, %d documented gaps accepted, %d false refusals, %d missed."
              % (len(cases), caught, len(gaps), len(false_refusals), len(missed)))
        if gaps:
            print("\nDocumented gaps (the gate accepts, the ledger can be wrong):")
            for c in gaps:
                print("- %s: %s" % (c["case"], c["note"]))

    if args.strict and (missed or false_refusals):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
