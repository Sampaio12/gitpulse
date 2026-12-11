from pathlib import Path

from gitpulse.analyzer import analyze, bus_factor, hotspots, ownership
from gitpulse.git_reader import read_log_file
from gitpulse.models import AuthorStat

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample_log.txt"


def _report():
    return analyze(read_log_file(SAMPLE))


def test_totals():
    report = _report()
    assert report.total_commits == 6
    assert report.merge_commits == 1
    assert report.total_additions == 445
    assert report.total_deletions == 49


def test_top_author():
    report = _report()
    top = report.authors[0]
    assert top.name == "Ana Dev"
    assert top.commits == 3
    assert top.share == 50.0


def test_bus_factor_one_for_sample():
    report = _report()
    assert report.bus_factor == 1
    assert report.bus_factor_authors == ["Ana Dev"]


def test_bus_factor_empty():
    assert bus_factor([]) == (0, [])


def test_bus_factor_needs_two():
    authors = [AuthorStat(key="a", name="A", email="a@x", commits=4),
               AuthorStat(key="b", name="B", email="b@x", commits=4),
               AuthorStat(key="c", name="C", email="c@x", commits=2)]
    factor, names = bus_factor(authors)
    assert factor == 2 and len(names) == 2


def test_hotspot_is_most_churned_file():
    report = _report()
    top = hotspots(report, 1)[0]
    assert top.path == "src/report.py"
    assert top.churn == 237


def test_weekday_and_month_buckets():
    report = _report()
    assert sum(report.commits_by_weekday.values()) == 6
    assert report.commits_by_month == {"2026-11": 3, "2026-12": 3}
    assert sum(report.commits_by_hour.values()) == 6


def test_active_days_span():
    report = _report()
    assert report.active_days == 34  # 2026-11-02 .. 2026-12-05 inclusive


def test_ownership():
    owners = ownership(read_log_file(SAMPLE))
    assert owners["src/parser.py"] == "ana@example.com"
    assert owners["README.md"] == "carla@example.com"


def test_analyze_empty():
    report = analyze([])
    assert report.total_commits == 0
    assert report.bus_factor == 0
    assert report.active_days == 0
