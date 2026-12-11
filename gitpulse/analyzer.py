"""Turn a list of commits into a :class:`RepoReport`."""
from __future__ import annotations

from collections import Counter

from .models import AuthorStat, Commit, FileStat, RepoReport

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def analyze(commits: list[Commit]) -> RepoReport:
    report = RepoReport(total_commits=len(commits))
    authors: dict[str, AuthorStat] = {}
    files: dict[str, FileStat] = {}
    weekday: Counter[str] = Counter()
    hour: Counter[int] = Counter()
    month: Counter[str] = Counter()

    for commit in commits:
        report.total_additions += commit.additions
        report.total_deletions += commit.deletions
        if commit.subject.lower().startswith("merge "):
            report.merge_commits += 1
        weekday[WEEKDAYS[commit.date.weekday()]] += 1
        hour[commit.date.hour] += 1
        month[commit.date.strftime("%Y-%m")] += 1
        if report.first_commit is None or commit.date < report.first_commit:
            report.first_commit = commit.date
        if report.last_commit is None or commit.date > report.last_commit:
            report.last_commit = commit.date

        stat = authors.setdefault(
            commit.author_key,
            AuthorStat(key=commit.author_key, name=commit.author_name,
                       email=commit.author_email),
        )
        stat.commits += 1
        stat.additions += commit.additions
        stat.deletions += commit.deletions
        if stat.first_commit is None or commit.date < stat.first_commit:
            stat.first_commit = commit.date
        if stat.last_commit is None or commit.date > stat.last_commit:
            stat.last_commit = commit.date
        for change in commit.files:
            stat.files_touched.add(change.path)
            fstat = files.setdefault(change.path, FileStat(path=change.path))
            fstat.commits += 1
            fstat.additions += change.additions
            fstat.deletions += change.deletions
            fstat.authors.add(commit.author_key)

    total = max(report.total_commits, 1)
    author_list = sorted(authors.values(), key=lambda a: (-a.commits, a.name.lower()))
    for stat in author_list:
        stat.share = round(100.0 * stat.commits / total, 2)
    report.authors = author_list
    report.files = sorted(files.values(), key=lambda f: (-f.churn, f.path))
    report.commits_by_weekday = {day: weekday.get(day, 0) for day in WEEKDAYS}
    report.commits_by_hour = {h: hour.get(h, 0) for h in range(24)}
    report.commits_by_month = dict(sorted(month.items()))
    report.bus_factor, report.bus_factor_authors = bus_factor(author_list)
    return report


def bus_factor(authors: list[AuthorStat]) -> tuple[int, list[str]]:
    """Smallest number of authors responsible for at least 50% of commits.

    A bus factor of 1 means a single person carries half the project —
    a real continuity risk worth surfacing to a team lead.
    """
    if not authors:
        return 0, []
    total = sum(a.commits for a in authors)
    if total == 0:
        return 0, []
    cumulative = 0
    names: list[str] = []
    for stat in sorted(authors, key=lambda a: -a.commits):
        cumulative += stat.commits
        names.append(stat.name)
        if cumulative >= total / 2:
            break
    return len(names), names


def hotspots(report: RepoReport, limit: int = 10) -> list[FileStat]:
    """Files with the highest churn — the ones most likely to hide bugs."""
    return report.files[:limit]


def ownership(commits: list[Commit]) -> dict[str, str]:
    """Map each file to the author key with the most commits touching it."""
    per_file: dict[str, Counter[str]] = {}
    for commit in commits:
        for change in commit.files:
            per_file.setdefault(change.path, Counter())[commit.author_key] += 1
    return {path: counts.most_common(1)[0][0] for path, counts in per_file.items() if counts}
