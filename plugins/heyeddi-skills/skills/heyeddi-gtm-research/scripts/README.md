# Skill scripts

Python 3.10+, standard library only. Each script runs from any directory and never writes to the project.

- `check_artifacts.py --project <repo> [--present-only] [--check]`: required headings from `artifacts.json`, Evidence and Assumption counts, placeholders, dashes.
- `outliers.py <file.csv> [--factor 3] [--min-posts 5] [--format csv]`: videos whose views are at least `factor` times the account median. Input columns `account,url,views`; optional `date,hook`. Views accept `12,400`, `12.4K`, `1.2M`.
- `import_signals.py [--match <topic>] [--since YYYY-MM-DD] [--source reddit,x] [--format csv]`: public signals from saved last30days research.
