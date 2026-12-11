# GitPulse

**Git repository analytics for engineering teams — author statistics, churn hotspots, bus factor, lines of code per language, and a self-contained HTML dashboard. Pure Python, zero dependencies.**

> 🇧🇷 Versão em português: [README-pt.md](README-pt.md)

Every team lead has asked these questions and answered them by gut feeling: *Who actually carries this codebase? Which files change so often they are probably hiding bugs? If one person leaves tomorrow, what breaks?* GitPulse answers all three from the one source of truth you already have — your Git history.

## What it does

| Question | GitPulse answer |
|---|---|
| Who carries the project? | Commits, share %, churn and files touched per author |
| Where are the risky files? | **Hotspots**: files ranked by churn (additions + deletions) |
| What if someone leaves? | **Bus factor**: the smallest set of authors behind 50% of commits |
| When does the team work? | Commits by weekday, hour and month |
| What is the codebase made of? | LOC per language (files, total / blank / code lines) |
| Who owns this file? | Ownership map: the author with most commits per file |

Reports come out as **Markdown**, **JSON**, or a **single-file HTML dashboard** (no external assets, works offline, safe to attach to a ticket).

## Quick start

```bash
pip install .
cd your-repo
gitpulse analyze                 # Markdown report to stdout
gitpulse analyze --format html --output report.html
gitpulse authors                 # who does what + bus factor
gitpulse hotspots --limit 20     # riskiest files first
gitpulse loc                     # LOC per language of the working tree
gitpulse demo                    # try it on the bundled sample log — no repo needed
```

No repository handy? Analyse any saved log dump instead:

```bash
git log --numstat --format=... > history.txt   # format in gitpulse/git_reader.py
gitpulse analyze --from-log history.txt
```

## Example output (bundled sample)

```
# GitPulse Report

- **Commits:** 6 (1 merges)
- **Churn:** +445 / -49
- **Active days:** 34
- **Bus factor:** 1 (Ana Dev)

## Hotspots (highest churn)

| File | Commits | Churn | Authors |
|---|---|---|---|
| `src/report.py` | 3 | 237 | 2 |
| `src/parser.py` | 3 | 188 | 2 |
```

## Why the bus factor matters

A bus factor of **1** means a single person is responsible for half of all commits. That is not a compliment to that person — it is a continuity risk for the project: vacations, turnover and burnout all become single points of failure. GitPulse makes the number visible so a team can pair, document and spread ownership *before* it hurts.

## Architecture

```
gitpulse/
├── models.py      # Commit, FileChange, AuthorStat, FileStat, RepoReport
├── git_reader.py  # git log subprocess + tolerant parser for log dumps
├── analyzer.py    # aggregation, hotspots, bus factor, ownership
├── loc.py         # per-language line counting over the working tree
├── report.py      # Markdown / JSON / self-contained HTML renderers
└── cli.py         # argparse CLI: analyze, authors, hotspots, loc, demo
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/USAGE.md](docs/USAGE.md).

## Tests

```bash
python -m pytest        # 26 tests: parser, analyzer, LOC, reports, CLI
python examples/demo.py # end-to-end run on the sample log
```

## Design decisions

- **Standard library only.** Nothing to install, nothing to audit; runs anywhere Python 3.11+ and Git exist.
- **Local and read-only.** GitPulse only runs `git log` and reads files. It never writes to your repository, never phones home, and the sample data uses fictional `example.com` authors.
- **Binary files count as touched, with zero churn** — exactly how `git log --numstat` reports them (`-`/`-`).

## Roadmap

- Code-review latency from PR metadata exports
- Co-change coupling (files that always change together)
- Trend sparklines in the HTML dashboard

## License

MIT © Marcelo Sampaio — see [LICENSE](LICENSE).
