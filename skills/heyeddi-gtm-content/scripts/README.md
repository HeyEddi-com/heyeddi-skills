# Skill scripts

Python 3.10+, standard library only. Each script runs from any directory and never writes to the project.

- `check_artifacts.py --project <repo> [--present-only] [--check]`: required files and headings from `artifacts.json`, Evidence and Assumption counts, placeholders, dashes. Also checks drafts in `content/drafts/`.
- `shipped.py --since YYYY-MM-DD [--repo owner/name]... [--git] [--all]`: merged PRs and releases as JSON.
- `import_signals.py [--match <topic>] [--since YYYY-MM-DD] [--source reddit,x] [--format csv]`: public signals from saved last30days research.
