# ABOUT — `compass-search-engine`

> **Stack:** Python · Flask · SQLite FTS5 · BeautifulSoup4 · Requests · NumPy · PyQt6 / WebEngine · HTML/CSS/JS
> **Distribution:** Sanitized public repository (`@devC-here`)
> **Agent Guidelines:** [AGENTS.md](AGENTS.md) · **Usage:** [README.md](README.md)

## Overview

`compass-search-engine` is a flat single-directory search engine combining a multi-threaded web crawler, four PageRank algorithms (classic, domain-weighted, temporal, and sparse), SQLite FTS5 local indexing, a Flask JSON/UI server, a PyQt6 desktop wrapper, and a tabbed dark-mode web frontend.

## Dependencies

`requirements.txt`: `Flask>=2.3.0`, `requests>=2.31.0`, `beautifulsoup4>=4.12.0`, `numpy>=1.24.0`, `PyQt6>=6.5.0`, `PyQt6-WebEngine>=6.5.0`.

## File & Symbol Reference

| File | Description & Key Symbols |
| :--- | :--- |
| `app.py` | Flask server (`COMPASS_PORT`, default `5000`). Functions: `index`, `do_search`, `get_history`. Routes: `GET /`, `GET /search`, `GET /history`. |
| `crawl_and_index.py` | `main()`. CLI flags: `--seed` (default Wikipedia Main Page), `--max-pages` (`50`), `--strategy` (`classic` / `domain` / `temporal`), `--compute-rank-only`. |
| `crawler.py` | Constants: `DB_NAME`, `CSV_FILE`, `CRAWL_LIMIT`, `DEPTH_LIMIT`, `MAX_WORKERS`, `WRITE_BATCH_SIZE`, `BLOCKLIST_EXTENSIONS`, `BLOCKLIST_KEYWORDS`. Functions: `_build_session`, `normalize_url`, `is_relevant_url`, `fetch_next_batch`, `db_worker`, `_commit_to_db`, `crawl_page`, `main`. |
| `db.py` | `DB_PATH`, `get_conn`, `init_db`, `log_query`, `fetch_history`. |
| `filter.py` | `BLOCKLIST_KEYWORDS`, `BLOCKLIST_EXTENSIONS`, `normalize_url`, `is_relevant_url`, `is_relevant_content`. |
| `pagerank.py` | `_build_matrix`, `classic_pagerank`, `domain_pagerank`, `temporal_pagerank`, `sparse_pagerank`. |
| `search_engine.py` | `search_local(query, limit)`, `search_web(query, limit)`, `search(query, min_local_results, limit)`. |
| `frontend.py` | `CompassApp` (`__init__`, `start_auto_reload`) — PyQt6 desktop wrapper. |
| `index.html`, `style.css` | Obsidian dark-mode browser and search interface. |
| `script.js` | Tab/history UI logic (`updateClock`, `showLoad`, `addHistory`, `renderHistory`, `formatRelTime`, `faviconFor`, `escHtml`, `createTab`, `setActive`, `showHome`, `closeTab`, `getFrame`, `updateNavBtns`, `updateTabCount`, `toURL`, `openURL`, `openPanel`, `closePanel`, `persist`, `restore`). |

## Quick Start

```bash
pip install -r requirements.txt
python crawl_and_index.py --max-pages 20 --strategy classic
python app.py
```

## Notes

- Runtime SQLite databases (`*.db`) and CSV exports must remain git-ignored.
- Zero hardcoded secrets or API keys exist in this repository.
