# Aadam Seventh: professional brand

Tools for planning, checking and publishing LinkedIn posts, and for turning WordPress articles into them.

This repository is public, so it holds only code and general policy. Drafts, the profile audit, qualifications, reports and visuals are kept out by `.gitignore`. They live on the private brand desk and in the project archive.

| Path | What it does |
|---|---|
| `tools/check_post.py` | Checks a draft: length, hashtags, banned phrases, source links |
| `tools/ledger.py` | Stops the same text or article link going out twice |
| `tools/wordpress_inventory.py` | Lists public WordPress posts; `--new` shows only new ones |
| `tools/build_dashboard.py` | Builds the brand desk page |
| `tests/` | `python3 -m unittest discover -s tests` |
| `editorial-policy.md` | What may be published, and what always waits for approval |
| `automation-config.json` | Schedule, slots, content mix, limits |

Python 3.10 or later. No packages to install.
