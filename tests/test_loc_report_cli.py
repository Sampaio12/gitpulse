import json
from pathlib import Path

from gitpulse.analyzer import analyze
from gitpulse.cli import main
from gitpulse.git_reader import read_log_file
from gitpulse.loc import count_loc
from gitpulse.report import to_html, to_json, to_markdown

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample_log.txt"


def test_loc_counts(tmp_path):
    (tmp_path / "a.py").write_text("x = 1\n\n\ny = 2\n")
    (tmp_path / "b.js").write_text("let a = 1;\n")
    sub = tmp_path / "node_modules"
    sub.mkdir()
    (sub / "skip.js").write_text("ignored();\n" * 50)
    counts = count_loc(tmp_path)
    assert counts["Python"] == {"files": 1, "lines": 4, "blank": 2, "code": 2}
    assert counts["JavaScript"]["lines"] == 1


def test_loc_ignores_unknown_extensions(tmp_path):
    (tmp_path / "data.bin").write_text("hello\n")
    assert count_loc(tmp_path) == {}


def test_json_report_roundtrip():
    data = json.loads(to_json(analyze(read_log_file(SAMPLE))))
    assert data["total_commits"] == 6
    assert data["bus_factor"] == 1
    assert data["authors"][0]["name"] == "Ana Dev"


def test_markdown_report_sections():
    md = to_markdown(analyze(read_log_file(SAMPLE)))
    assert "## Authors" in md and "## Hotspots" in md and "Ana Dev" in md


def test_html_report_is_self_contained():
    page = to_html(analyze(read_log_file(SAMPLE)))
    assert page.startswith("<!DOCTYPE html>")
    assert "http://" not in page and "https://" not in page
    assert "src/report.py" in page


def test_cli_demo(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "GitPulse Report" in out


def test_cli_authors_from_log(capsys):
    assert main(["authors", "--from-log", str(SAMPLE)]) == 0
    out = capsys.readouterr().out
    assert "Bus factor: 1" in out


def test_cli_hotspots_from_log(capsys):
    assert main(["hotspots", "--from-log", str(SAMPLE), "--limit", "2"]) == 0
    out = capsys.readouterr().out
    assert "src/report.py" in out


def test_cli_analyze_json_to_file(tmp_path, capsys):
    target = tmp_path / "report.json"
    assert main(["analyze", "--from-log", str(SAMPLE), "--format", "json",
                 "--output", str(target)]) == 0
    assert json.loads(target.read_text())["total_commits"] == 6


def test_cli_loc_on_examples(capsys):
    root = Path(__file__).resolve().parent.parent
    assert main(["loc", str(root / "gitpulse")]) == 0
    out = capsys.readouterr().out
    assert "Python" in out and "Total:" in out
