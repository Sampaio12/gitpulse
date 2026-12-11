"""Count lines of code per language by walking a working tree."""
from __future__ import annotations

from pathlib import Path

LANGUAGES: dict[str, str] = {
    ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".jsx": "JavaScript", ".java": "Java", ".c": "C", ".h": "C", ".cpp": "C++",
    ".cs": "C#", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL", ".html": "HTML",
    ".css": "CSS", ".md": "Markdown", ".yml": "YAML", ".yaml": "YAML",
    ".toml": "TOML", ".json": "JSON", ".kt": "Kotlin", ".swift": "Swift",
}

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build", ".tox"}


def count_loc(root: str | Path) -> dict[str, dict[str, int]]:
    """Return ``{language: {"files": n, "lines": n, "blank": n, "code": n}}``."""
    root = Path(root)
    result: dict[str, dict[str, int]] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        language = LANGUAGES.get(path.suffix.lower())
        if language is None:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        blank = sum(1 for line in lines if not line.strip())
        entry = result.setdefault(language, {"files": 0, "lines": 0, "blank": 0, "code": 0})
        entry["files"] += 1
        entry["lines"] += len(lines)
        entry["blank"] += blank
        entry["code"] += len(lines) - blank
    return dict(sorted(result.items(), key=lambda kv: -kv[1]["lines"]))
