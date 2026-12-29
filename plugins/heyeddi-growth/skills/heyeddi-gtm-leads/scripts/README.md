# Skill scripts

Python 3.10+, standard library only. Each script runs from any directory and never writes to the project.

- `check_artifacts.py --project <repo> [--present-only] [--check]`: required files and headings from `artifacts.json`, Evidence and Assumption counts, placeholders, dashes. Also checks the `leads/leads.csv` header.
- `import_signals.py [--match <topic>] [--since YYYY-MM-DD] [--source reddit,x] [--format csv]`: public signals from saved last30days research.
- `import_list.py --input <list.csv> [--project <repo>] [--map "Header=field"] [--list-name <name>] [--format csv]`: stages a list the user gave as lead rows. Prints; you redirect the CSV into `leads/inbox/`.
- `check_leads.py [--project <repo>] [--file <csv>] [--staging] [--freshness-days 90] [--check]`: row-level write-time checks on `leads.csv` or an inbox file, plus `UNKNOWN` counts per field.
