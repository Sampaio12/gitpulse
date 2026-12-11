"""Core data models for GitPulse."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FileChange:
    path: str
    additions: int = 0
    deletions: int = 0

    @property
    def churn(self) -> int:
        return self.additions + self.deletions


@dataclass
class Commit:
    sha: str
    author_name: str
    author_email: str
    date: datetime
    subject: str
    files: list[FileChange] = field(default_factory=list)

    @property
    def additions(self) -> int:
        return sum(f.additions for f in self.files)

    @property
    def deletions(self) -> int:
        return sum(f.deletions for f in self.files)

    @property
    def churn(self) -> int:
        return self.additions + self.deletions

    @property
    def author_key(self) -> str:
        return self.author_email.strip().lower() or self.author_name.strip().lower()


@dataclass
class AuthorStat:
    key: str
    name: str
    email: str
    commits: int = 0
    additions: int = 0
    deletions: int = 0
    files_touched: set[str] = field(default_factory=set)
    first_commit: datetime | None = None
    last_commit: datetime | None = None
    share: float = 0.0  # % of total commits, filled by the analyzer

    @property
    def churn(self) -> int:
        return self.additions + self.deletions


@dataclass
class FileStat:
    path: str
    commits: int = 0
    additions: int = 0
    deletions: int = 0
    authors: set[str] = field(default_factory=set)

    @property
    def churn(self) -> int:
        return self.additions + self.deletions


@dataclass
class RepoReport:
    total_commits: int = 0
    total_additions: int = 0
    total_deletions: int = 0
    authors: list[AuthorStat] = field(default_factory=list)
    files: list[FileStat] = field(default_factory=list)
    commits_by_weekday: dict[str, int] = field(default_factory=dict)
    commits_by_hour: dict[int, int] = field(default_factory=dict)
    commits_by_month: dict[str, int] = field(default_factory=dict)
    bus_factor: int = 0
    bus_factor_authors: list[str] = field(default_factory=list)
    first_commit: datetime | None = None
    last_commit: datetime | None = None
    merge_commits: int = 0

    @property
    def total_churn(self) -> int:
        return self.total_additions + self.total_deletions

    @property
    def active_days(self) -> int:
        if not self.first_commit or not self.last_commit:
            return 0
        return (self.last_commit.date() - self.first_commit.date()).days + 1
