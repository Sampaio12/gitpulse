from pathlib import Path

from gitpulse.git_reader import git_log_command, parse_log_text, read_log_file

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample_log.txt"


def test_parse_sample_counts():
    commits = read_log_file(SAMPLE)
    assert len(commits) == 6


def test_parse_first_commit_fields():
    commit = read_log_file(SAMPLE)[0]
    assert commit.author_name == "Ana Dev"
    assert commit.author_email == "ana@example.com"
    assert commit.subject == "feat: add parser core"
    assert commit.additions == 160
    assert commit.deletions == 10
    assert len(commit.files) == 2


def test_binary_file_counts_zero_churn():
    commits = read_log_file(SAMPLE)
    chore = [c for c in commits if c.subject.startswith("chore")][0]
    logo = [f for f in chore.files if f.path.endswith(".png")][0]
    assert logo.churn == 0


def test_parse_empty_text():
    assert parse_log_text("") == []


def test_parse_ignores_garbage_lines():
    text = "not a commit line\n\n\x1ebad-fields-only\n"
    assert parse_log_text(text) == []


def test_git_log_command_shape():
    cmd = git_log_command(since="2026-01-01", until="2026-12-31")
    assert cmd[0] == "git" and cmd[1] == "log"
    assert "--since=2026-01-01" in cmd
    assert "--until=2026-12-31" in cmd
