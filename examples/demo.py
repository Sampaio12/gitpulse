"""Run GitPulse against the bundled sample log — no Git repository needed.

    python examples/demo.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gitpulse import analyze, read_log_file, to_markdown  # noqa: E402

if __name__ == "__main__":
    commits = read_log_file(Path(__file__).with_name("sample_log.txt"))
    print(to_markdown(analyze(commits)))
