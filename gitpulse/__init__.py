"""GitPulse — Git repository analytics: authors, hotspots, bus factor, LOC."""
from .analyzer import analyze, bus_factor, hotspots, ownership
from .git_reader import parse_log_text, read_log_file, read_repo
from .loc import count_loc
from .models import AuthorStat, Commit, FileChange, FileStat, RepoReport
from .report import to_html, to_json, to_markdown

__version__ = "1.0.0"
__all__ = [
    "analyze", "bus_factor", "hotspots", "ownership", "parse_log_text",
    "read_log_file", "read_repo", "count_loc", "to_html", "to_json",
    "to_markdown", "AuthorStat", "Commit", "FileChange", "FileStat", "RepoReport",
]
