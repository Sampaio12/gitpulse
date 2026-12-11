# Architecture

GitPulse is a three-stage pipeline with no shared mutable state:

```
git log / log dump ──► git_reader ──► [Commit] ──► analyzer ──► RepoReport ──► report (md/json/html)
working tree ────────► loc ─────────► per-language line counts ─► cli
```

## Modules

- **models.py** — plain dataclasses. `Commit` aggregates its `FileChange`s;
  `churn` is always `additions + deletions`, computed in one place so every
  report agrees.
- **git_reader.py** — runs `git log --numstat` with an unambiguous format
  (record separator `\x1e`, field separator `\x1f`, ISO-8601 dates) and parses
  the same format from saved dumps. The parser is tolerant by design: malformed
  records and lines are skipped, binary files (`-`/`-`) become zero-churn
  changes, and one bad commit never loses the whole history.
- **analyzer.py** — a single pass over the commits builds author stats, file
  stats, weekday/hour/month buckets and the bus factor. Everything downstream
  reads the immutable-by-convention `RepoReport`.
- **loc.py** — walks the tree once, skipping `.git`, `node_modules`, virtual
  environments and build output, classifying by extension.
- **report.py** — three pure renderers over `RepoReport`. The HTML renderer
  escapes all interpolated values and references no external asset.
- **cli.py** — thin argparse layer; every subcommand returns an exit code and
  `RuntimeError`s from the reader become a clean `error:` message with exit 2.

## Invariants

1. Churn is defined once (`models.py`) and never recomputed differently.
2. Author identity is the lower-cased e-mail, falling back to the name —
   the same person with two names still counts once.
3. Reports are pure functions of `RepoReport`; rendering never re-reads Git.
