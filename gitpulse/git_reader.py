"""Read commits from a Git repository or from a saved `git log` dump.

Expected log format (produced by :func:`git_log_command`)::

    \x1e<sha>\x1f<author name>\x1f<author email>\x1f<ISO date>\x1f<subject>
    <additions>\t<deletions>\t<path>
    ...

Binary files appear as ``-\\t-\\t<path>`` in ``--numstat`` output and are
counted as a file change with zero line churn.
"""
from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

from .models import Commit, FileChange

RECORD_SEP = "\x1e"
FIELD_SEP = "\x1f"


def git_log_command(since: str | None = None, until: str | None = None) -> list[str]:
    cmd = [
        "git", "log", "--numstat", "--no-renames",
        f"--format={RECORD_SEP}%H{FIELD_SEP}%an{FIELD_SEP}%ae{FIELD_SEP}%aI{FIELD_SEP}%s",
    ]
    if since:
        cmd.append(f"--since={since}")
    if until:
        cmd.append(f"--until={until}")
    return cmd


def parse_log_text(text: str) -> list[Commit]:
    """Parse text in the format produced by :func:`git_log_command`."""
    commits: list[Commit] = []
    current: Commit | None = None
    # NOTE: split("\n"), not splitlines() — Python also treats \x1e as a line
    # boundary, which would eat the record separator before we can match it.
    for raw in text.split("\n"):
        if raw.startswith(RECORD_SEP):
            fields = raw[1:].split(FIELD_SEP)
            if len(fields) != 5:
                continue
            sha, name, email, date_s, subject = fields
            try:
                date = datetime.fromisoformat(date_s.strip())
            except ValueError:
                continue
            current = Commit(sha=sha.strip(), author_name=name.strip(),
                             author_email=email.strip(), date=date,
                             subject=subject.strip())
            commits.append(current)
            continue
        if current is None or not raw.strip():
            continue
        parts = raw.split("\t")
        if len(parts) != 3:
            continue
        add_s, del_s, path = parts
        try:
            additions = 0 if add_s == "-" else int(add_s)
            deletions = 0 if del_s == "-" else int(del_s)
        except ValueError:
            continue
        current.files.append(FileChange(path=path.strip(), additions=additions,
                                        deletions=deletions))
    return commits


def read_repo(path: str | Path, since: str | None = None,
              until: str | None = None) -> list[Commit]:
    """Run ``git log`` inside *path* and return the parsed commits."""
    result = subprocess.run(
        git_log_command(since, until), cwd=str(path),
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git log failed in {path}: {result.stderr.strip() or 'not a git repository'}"
        )
    return parse_log_text(result.stdout)


def read_log_file(path: str | Path) -> list[Commit]:
    return parse_log_text(Path(path).read_text(encoding="utf-8", errors="replace"))
