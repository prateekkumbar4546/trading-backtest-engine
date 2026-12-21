#!/usr/bin/env python3
"""Print the README's walk-forward tables from the committed summary.

Usage:
    python3 scripts/readme_tables.py           # print the tables
    python3 scripts/readme_tables.py --check   # fail if README drifted

The check compares each generated table block against README.md
verbatim, so the published numbers can never silently drift from the
committed evidence in research/results/walkforward_summary.json. It
reads only committed files: no network, no market data.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "research/results/walkforward_summary.json"
README = ROOT / "README.md"


def metrics(result):
    """Use the README's precision, signed totals and Unicode minus sign."""
    return (
        f"{result['total_return_pct']:+,.2f}%".replace("-", "−"),
        f"{result['cagr_pct']:.2f}%".replace("-", "−"),
        f"{result['sharpe']:.3f}".replace("-", "−"),
        f"{result['max_drawdown_pct']:.2f}%".replace("-", "−"),
    )


def table(name, universe):
    label = "India" if name == "INDIA" else name
    total, cagr, sharpe, drawdown = metrics(universe["benchmarks"]["buy_hold_ew"])
    lines = [
        f"### {label}: benchmark buy-and-hold {total} "
        f"(CAGR {cagr}, Sharpe {sharpe}, maxDD {drawdown})",
        "",
        "| Strategy | Total | CAGR | Sharpe | maxDD | Folds > bench |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    folds = len(universe["fold_years"])
    for strategy, result in universe["strategies"].items():
        values = " | ".join(metrics(result["headline_10bps"]))
        wins = result["folds_beating_benchmark"]
        lines.append(f"| {strategy} | {values} | {wins}/{folds} |")
    return "\n".join(lines)


def tables(summary):
    """One generated table block per universe, in summary order."""
    return {name: table(name, data)
            for name, data in summary["universes"].items()}


def drifted(summary, readme_text):
    """Names of universes whose generated table is not in the README."""
    return [name for name, block in tables(summary).items()
            if block not in readme_text]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any README table differs from the "
                         "committed summary JSON")
    args = ap.parse_args(argv)
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if not args.check:
        print("\n\n".join(tables(summary).values()))
        return 0
    bad = drifted(summary, README.read_text(encoding="utf-8"))
    if bad:
        print("README tables drifted from "
              "research/results/walkforward_summary.json for: "
              + ", ".join(bad), file=sys.stderr)
        print("Regenerate with: python3 scripts/readme_tables.py",
              file=sys.stderr)
        return 1
    print("README walk-forward tables match the committed summary "
          f"({len(summary['universes'])} universes).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
