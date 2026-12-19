# Skill scripts

Python 3.10+, standard library only. Each script runs from any directory and never writes to the project.

- `check_artifacts.py --project <repo> [--present-only] [--check]`: required headings from `artifacts.json`, Evidence and Assumption counts, placeholders, dashes.
- `price_scan.py <file.csv> [--mine 49] [--currency USD] [--stale-days 90]`: price per month for each plan, spread per currency, rows with no URL or an old read date, and where your price sits. Columns `competitor,plan,price,period,url,date_read`; optional `currency`. Period is month, year, week, once, or free.
- `import_signals.py [--match <topic>] [--since YYYY-MM-DD] [--source reddit,x] [--format csv]`: public signals from saved last30days research.
