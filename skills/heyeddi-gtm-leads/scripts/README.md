# Skill scripts

Python 3.10+, standard library only. Each script runs from any directory and never writes to the project.

- `check_artifacts.py --project <repo> [--present-only] [--check]`: required files and headings from `artifacts.json`, Evidence and Assumption counts, placeholders, dashes. Also checks the `leads/leads.csv` header.
- `import_signals.py [--match <topic>] [--since YYYY-MM-DD] [--source reddit,x] [--format csv]`: public signals from saved last30days research.
