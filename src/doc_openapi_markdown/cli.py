"""CLI for doc-openapi-markdown."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import render_openapi, render_split


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-openapi-markdown", description="Render OpenAPI specs to Markdown docs."
    )
    p.add_argument("spec", type=Path)
    p.add_argument("--output", "-o", type=Path, default=None)
    p.add_argument("--split", action="store_true", help="write per-tag files into --output dir")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        if args.split:
            if not args.output:
                print("error: --split requires --output directory", file=sys.stderr)
                return 1
            result = render_split(spec, args.output)
            print(json.dumps(result))
            return 0
        text = render_openapi(spec)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {args.output}")
        else:
            sys.stdout.write(text)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
