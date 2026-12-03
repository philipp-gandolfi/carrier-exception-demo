"""Command line: carrier-exceptions [--all-evidence] [--markdown PATH] [--data DIR]."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from carrier_exceptions.engine import evaluate
from carrier_exceptions.report import render_markdown, render_text


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="carrier-exceptions", description="Route three model carrier exceptions.")
    parser.add_argument("--all-evidence", action="store_true", help="assume every required document is on file")
    parser.add_argument("--markdown", metavar="PATH", help="also write the case report as Markdown")
    parser.add_argument("--data", metavar="DIR", type=Path, help="use another data folder")
    args = parser.parse_args(argv)
    documents = "documents-complete.json" if args.all_evidence else "documents.json"
    cases = evaluate(args.data, documents)
    print(render_text(cases), end="")
    if args.markdown:
        Path(args.markdown).write_text(render_markdown(cases), encoding="utf-8")
    return 0
