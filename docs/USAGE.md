# Usage guide

## Analyse a repository

```bash
cd ~/projects/my-app
gitpulse analyze                                  # Markdown to stdout
gitpulse analyze --format json --output r.json    # machine-readable
gitpulse analyze --format html --output r.html    # shareable dashboard
```

## Focused views

```bash
gitpulse authors            # ranking + bus factor in one screen
gitpulse hotspots           # top 10 churn files
gitpulse hotspots --limit 25
gitpulse loc                # language breakdown of the working tree
gitpulse loc ~/projects/other-app
```

## Analyse a saved log dump

Useful for archived projects or for analysing history on a machine without
the full repository:

```bash
# inside the original repository, once:
python -c "from gitpulse.git_reader import git_log_command; print(' '.join(git_log_command()))"
# run the printed command, redirect stdout to history.txt, then anywhere:
gitpulse analyze --from-log history.txt
gitpulse authors --from-log history.txt
```

## Use it as a library

```python
from gitpulse import read_repo, analyze, to_json

report = analyze(read_repo("/path/to/repo"))
print(report.bus_factor, report.bus_factor_authors)
print(to_json(report))
```

## Reading the results

- **Hotspot with many authors + high churn** → coordination cost; consider
  splitting the file or adding an owner.
- **Hotspot with one author + high churn** → knowledge silo; pair on it.
- **Bus factor 1–2 on a team project** → spread reviews and ownership now,
  not after someone leaves.
- **Commits concentrated at night/weekends** → a sustainability signal worth
  a conversation, not a metric to game.
