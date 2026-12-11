"""GitPulse command line interface.

Usage:
    gitpulse analyze [PATH] [--format md|json|html] [--output FILE]
    gitpulse authors [PATH]
    gitpulse hotspots [PATH] [--limit N]
    gitpulse loc [PATH]
    gitpulse demo            # analyse the bundled sample log, no repo needed
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .analyzer import analyze, hotspots
from .git_reader import read_log_file, read_repo
from .loc import count_loc
from .report import to_html, to_json, to_markdown

SAMPLE_LOG = Path(__file__).resolve().parent.parent / "examples" / "sample_log.txt"


def _load(args) -> object:
    if getattr(args, "from_log", None):
        return read_log_file(args.from_log)
    return read_repo(args.path)


def cmd_analyze(args) -> int:
    report = analyze(_load(args))
    render = {"md": to_markdown, "json": to_json, "html": to_html}[args.format]
    out = render(report)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(out)
    return 0


def cmd_authors(args) -> int:
    report = analyze(_load(args))
    for a in report.authors:
        print(f"{a.name} <{a.email}>: {a.commits} commits ({a.share}%), "
              f"churn {a.churn}, {len(a.files_touched)} files")
    print(f"Bus factor: {report.bus_factor} ({', '.join(report.bus_factor_authors)})")
    return 0


def cmd_hotspots(args) -> int:
    report = analyze(_load(args))
    for f in hotspots(report, args.limit):
        print(f"{f.path}: {f.commits} commits, churn {f.churn}, {len(f.authors)} authors")
    return 0


def cmd_loc(args) -> int:
    counts = count_loc(args.path)
    total = 0
    for language, entry in counts.items():
        total += entry["lines"]
        print(f"{language}: {entry['files']} files, {entry['lines']} lines ({entry['code']} code)")
    print(f"Total: {total} lines")
    return 0


def cmd_demo(args) -> int:
    if not SAMPLE_LOG.exists():
        print("examples/sample_log.txt not found", file=sys.stderr)
        return 1
    args.from_log = str(SAMPLE_LOG)
    args.format = "md"
    args.output = None
    return cmd_analyze(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gitpulse", description="Git repository analytics")
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("path", nargs="?", default=".", help="repository path (default: .)")
        p.add_argument("--from-log", help="read a saved git log dump instead of a repository")

    p = sub.add_parser("analyze", help="full report"); common(p)
    p.add_argument("--format", choices=["md", "json", "html"], default="md")
    p.add_argument("--output", help="write the report to this file")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("authors", help="author statistics"); common(p); p.set_defaults(func=cmd_authors)
    p = sub.add_parser("hotspots", help="highest-churn files"); common(p)
    p.add_argument("--limit", type=int, default=10); p.set_defaults(func=cmd_hotspots)
    p = sub.add_parser("loc", help="lines of code per language")
    p.add_argument("path", nargs="?", default="."); p.set_defaults(func=cmd_loc)
    p = sub.add_parser("demo", help="analyse the bundled sample log"); p.set_defaults(func=cmd_demo)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
