"""Render a RepoReport as JSON, Markdown or a self-contained HTML dashboard."""
from __future__ import annotations

import html
import json

from .models import RepoReport


def to_dict(report: RepoReport) -> dict:
    return {
        "total_commits": report.total_commits,
        "total_additions": report.total_additions,
        "total_deletions": report.total_deletions,
        "total_churn": report.total_churn,
        "merge_commits": report.merge_commits,
        "bus_factor": report.bus_factor,
        "bus_factor_authors": report.bus_factor_authors,
        "active_days": report.active_days,
        "first_commit": report.first_commit.isoformat() if report.first_commit else None,
        "last_commit": report.last_commit.isoformat() if report.last_commit else None,
        "authors": [
            {"name": a.name, "email": a.email, "commits": a.commits, "share_pct": a.share,
             "additions": a.additions, "deletions": a.deletions, "churn": a.churn,
             "files_touched": len(a.files_touched)}
            for a in report.authors
        ],
        "hotspots": [
            {"path": f.path, "commits": f.commits, "churn": f.churn,
             "additions": f.additions, "deletions": f.deletions, "authors": len(f.authors)}
            for f in report.files[:20]
        ],
        "commits_by_weekday": report.commits_by_weekday,
        "commits_by_hour": {str(k): v for k, v in report.commits_by_hour.items()},
        "commits_by_month": report.commits_by_month,
    }


def to_json(report: RepoReport) -> str:
    return json.dumps(to_dict(report), indent=2, ensure_ascii=False)


def to_markdown(report: RepoReport) -> str:
    lines = [
        "# GitPulse Report", "",
        f"- **Commits:** {report.total_commits} ({report.merge_commits} merges)",
        f"- **Churn:** +{report.total_additions} / -{report.total_deletions}",
        f"- **Active days:** {report.active_days}",
        f"- **Bus factor:** {report.bus_factor} ({', '.join(report.bus_factor_authors) or 'n/a'})",
        "", "## Authors", "",
        "| Author | Commits | Share | Churn | Files |",
        "|---|---|---|---|---|",
    ]
    for a in report.authors:
        lines.append(f"| {a.name} | {a.commits} | {a.share}% | {a.churn} | {len(a.files_touched)} |")
    lines += ["", "## Hotspots (highest churn)", "", "| File | Commits | Churn | Authors |", "|---|---|---|---|"]
    for f in report.files[:10]:
        lines.append(f"| `{f.path}` | {f.commits} | {f.churn} | {len(f.authors)} |")
    lines += ["", "## Commits by month", ""]
    for month, count in report.commits_by_month.items():
        lines.append(f"- {month}: {count}")
    return "\n".join(lines) + "\n"


def to_html(report: RepoReport) -> str:
    data = to_dict(report)
    author_rows = "".join(
        f"<tr><td>{html.escape(a['name'])}</td><td>{a['commits']}</td>"
        f"<td>{a['share_pct']}%</td><td>{a['churn']}</td><td>{a['files_touched']}</td></tr>"
        for a in data["authors"]
    )
    hotspot_rows = "".join(
        f"<tr><td><code>{html.escape(f['path'])}</code></td><td>{f['commits']}</td>"
        f"<td>{f['churn']}</td><td>{f['authors']}</td></tr>"
        for f in data["hotspots"][:10]
    )
    max_month = max(report.commits_by_month.values(), default=1)
    bars = "".join(
        f"<div class='bar-row'><span>{html.escape(m)}</span>"
        f"<div class='bar' style='width:{max(2, 100 * c / max_month)}%'></div><b>{c}</b></div>"
        for m, c in report.commits_by_month.items()
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>GitPulse Report</title>
<style>
body{{font-family:system-ui,sans-serif;background:#0d1117;color:#e6edf3;margin:2rem}}
table{{border-collapse:collapse;width:100%;margin:1rem 0}}td,th{{border:1px solid #30363d;padding:.4rem .6rem;text-align:left}}
.bar-row{{display:flex;gap:.6rem;align-items:center;margin:.25rem 0}}.bar-row span{{width:5rem}}
.bar{{height:1rem;background:#2f81f7;border-radius:3px;min-width:4px}}code{{color:#79c0ff}}
.cards{{display:flex;gap:1rem;flex-wrap:wrap}}.card{{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:1rem 1.4rem}}
.card b{{font-size:1.6rem;display:block}}
</style></head><body>
<h1>GitPulse Report</h1>
<div class="cards">
<div class="card"><b>{report.total_commits}</b>commits</div>
<div class="card"><b>{report.total_churn}</b>lines churned</div>
<div class="card"><b>{len(report.authors)}</b>authors</div>
<div class="card"><b>{report.bus_factor}</b>bus factor</div>
<div class="card"><b>{report.active_days}</b>active days</div>
</div>
<h2>Authors</h2><table><tr><th>Author</th><th>Commits</th><th>Share</th><th>Churn</th><th>Files</th></tr>{author_rows}</table>
<h2>Hotspots</h2><table><tr><th>File</th><th>Commits</th><th>Churn</th><th>Authors</th></tr>{hotspot_rows}</table>
<h2>Commits by month</h2>{bars}
</body></html>
"""
