# Skill scripts

Python 3.10+, standard library only. Each script runs from any directory and never writes to the project.

- `site_audit.py --dir <build> --url <url> [--json] [--check]`: robots.txt and AI crawlers, sitemap, llms.txt, titles, descriptions, canonical, Open Graph, schema.org, text without JavaScript, images, blocking scripts. GET only.
- `mention_check.py --brand <name> --domain <domain> --competitor "<name>=<domain>" [--rival-domain <domain>] --urls <file> [--json]`: for each URL, whether the page links to you, names you without a link, names only a competitor, or neither. GET only, public addresses only. Lists who wrote the pages, with the contacts those pages publish.
