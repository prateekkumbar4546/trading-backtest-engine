#!/usr/bin/env python3
"""Tests for scripts/readme_tables.py: the README drift guard.

Stdlib only, offline. The point of the guard: published README numbers
must always match the committed walk-forward summary JSON, so a stale
or hand-edited table fails loudly instead of misleading readers.
Run: python3 tests/test_readme_tables.py
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import readme_tables as rt  # noqa: E402

PASS = []


def check(name, cond):
    PASS.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name)


summary = json.loads(rt.SUMMARY.read_text(encoding="utf-8"))
readme = rt.README.read_text(encoding="utf-8")

# The committed README currently matches the committed evidence.
check("README tables match committed summary", rt.drifted(summary, readme) == [])
check("--check exits 0 on the committed files", rt.main(["--check"]) == 0)

# Formatting: signed totals, Unicode minus, fold counts from fold_years.
blocks = rt.tables(summary)
check("one table per universe", set(blocks) == set(summary["universes"]))
india = blocks["INDIA"]
check("benchmark header carries headline metrics",
      india.startswith("### India: benchmark buy-and-hold +163.68%"))
check("negative drawdown uses Unicode minus", "−55.29%" in india)
check("fold count uses fold_years length", "| 3/7 |" in india)

# Drift is detected: a hand-edited README number...
tampered = readme.replace("+1,031.81%", "+1,500.00%")
check("edited README number is flagged", rt.drifted(summary, tampered) == ["US"])

# ...and a summary that moved without the README following.
moved = copy.deepcopy(summary)
moved["universes"]["ETF"]["strategies"]["mom_top5_252"]["headline_10bps"][
    "total_return_pct"] = 999.99
check("moved summary without README update is flagged",
      rt.drifted(moved, readme) == ["ETF"])

# A universe missing from the README entirely is drift, not a pass.
check("empty README flags every universe",
      rt.drifted(summary, "") == list(summary["universes"]))

print(f"\n{sum(PASS)}/{len(PASS)} passed")
sys.exit(0 if all(PASS) else 1)
