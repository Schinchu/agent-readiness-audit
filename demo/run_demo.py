#!/usr/bin/env python3
"""Demo: run the agent-readiness audit on a broken site and on a healthy one, side by side.

    python demo/run_demo.py            # human-readable summaries
    python demo/run_demo.py --json     # the full JSON for both runs

Nothing here touches the network. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "agent-readiness-audit" / "scripts" / "agent_readiness_audit.py"
BROKEN = ROOT / "examples"
HEALTHY = ROOT / "demo" / "healthy-site"

RUNS = [
    ("BEFORE: the broken example site", [
        "--robots", BROKEN / "robots.txt",
        "--html", BROKEN / "spa-shell.html", "--expect", "Acme Anvil",
        "--feed", BROKEN / "products.tsv", "--webmcp"]),
    ("AFTER: the same shop, fixed", [
        "--robots", HEALTHY / "robots.txt", "--path", "/products/",
        "--html", HEALTHY / "home.html", "--html", HEALTHY / "product.html", "--expect", "Acme",
        "--feed", HEALTHY / "products.tsv", "--webmcp"]),
]


def audit(args, fmt):
    rel = [str(a.relative_to(ROOT)) if isinstance(a, Path) else a for a in args]  # short labels in the report
    cmd = [sys.executable, "-B", str(SCRIPT), *rel, "--format", fmt]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    return proc.returncode, proc.stdout


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print the full JSON report for each run")
    opts = ap.parse_args()
    results = []
    for title, args in RUNS:
        code, out = audit(args, "json" if opts.json else "text")
        print(f"\n=== {title}  (exit code {code}) ===")
        print(out.rstrip())
        results.append((title, code, json.loads(out)["verdict"] if opts.json else out.split("\n", 1)[0]))
    print("\n--- Summary ---")
    for title, code, verdict in results:
        print(f"{title}: exit {code}  {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
