#!/usr/bin/env python3
"""Compose the public visual Job Summary after generation and artifact upload."""
import argparse
import pathlib
import re
import subprocess

REPO = "edh-project/edh-adr-preflight"
DIR = "docs/evidence/egtc"
PANELS = (
    ("Overview Dashboard", "err-dashboard.svg", "Historical reproduction, acceptance gate and reported claim counts."),
    ("Corpus Discrepancy Analysis", "corpus-discrepancy.svg", "Absolute and relative deviations from the pinned reference."),
    ("Intermediate Results Analysis", "intermediate-results.svg", "Compensating deviations that a total-only check misses."),
)

def compose(sha, detail):
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Expected full checked-out commit SHA")
    blob = f"https://github.com/{REPO}/blob/{sha}/{DIR}"
    raw = f"https://raw.githubusercontent.com/{REPO}/{sha}/{DIR}"
    out = ["# EGTC Public Disclosure Dashboard v2", "",
           "Public presentation checks and artifact upload completed. Historical task acceptance remains a separate decision.", "",
           "**Disclosure scope:** public preview · no private evidence access · no acceptance authority.", ""]
    for title, filename, description in PANELS:
        out += [f"## {title}", "", f"[![{title}]({raw}/{filename})]({blob}/{filename})",
                "", f"{description} [Open SVG]({blob}/{filename})", ""]
    out += ["## Report navigation", "",
            "| View | Purpose |", "| --- | --- |"]
    for title, filename, description in PANELS:
        out.append(f"| [{title}]({blob}/{filename}) | {description} |")
    out += [f"| [Corpus Comparison Table]({blob}/corpus-comparison.md) | Reported NotebookLM bytes vs independently checked Git reference |",
            f"| [Disclosure manifest]({blob}/manifest.json) | Correlation ID and reported aggregates |",
            f"| [Specification]({blob}/SPECIFICATION.md) | Scope, verification and delivery contract |",
            "", "**Access boundary:** This summary is identical for all readers. Restricted evidence is not embedded or fetched. Future authorized views must be served by a separate access-controlled surface.", "",
            "## Detailed public verification report", "", detail.removeprefix("# EGTC Public Dashboard v2\n").lstrip()]
    return "\n".join(out).rstrip()+"\n"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--detail",type=pathlib.Path,required=True)
    p.add_argument("--summary",type=pathlib.Path,required=True)
    a=p.parse_args()
    sha=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    body=compose(sha,a.detail.read_text(encoding="utf-8"))
    with a.summary.open("a",encoding="utf-8") as f:
        f.write(body)

if __name__=="__main__": main()
