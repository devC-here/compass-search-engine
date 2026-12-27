# AGENTS.md — `compass-search-engine`

Guidelines for AI coding agents working in the **Compass Search Engine** repository (`compass-search-engine`).

## Project Scope

Flat single-directory full-stack web crawler, PageRank engine, SQLite FTS5 search backend, Flask server, PyQt6 desktop wrapper, and Obsidian-themed web UI. See [ABOUT.md](ABOUT.md) for the complete file/symbol catalog and [README.md](README.md) for feature details.

## Repository Layout

- `app.py` — Flask server listening on `COMPASS_PORT` (default `5000`); routes `GET /`, `GET /search`, `GET /history`.
- `crawl_and_index.py` — CLI crawler & rank indexer (`--seed`, `--max-pages`, `--strategy`, `--compute-rank-only`).
- `crawler.py` — Multi-threaded web crawler writing batches into SQLite.
- `db.py` — SQLite connection, schema init, and query history persistence.
- `filter.py` — URL normalization and keyword/extension blocklists.
- `pagerank.py` — Classic, domain, temporal, and sparse PageRank implementations.
- `search_engine.py` — Local FTS5 + fallback web search integration.
- `frontend.py` — PyQt6 desktop browser shell (`CompassApp`).
- `index.html`, `style.css`, `script.js` — Dark Obsidian browser/search UI.
- `requirements.txt` — Python dependencies.

## Rules & Guardrails

1. **No database or crawl-dump commits:** Never commit `*.db`, `*.sqlite*`, CSV crawl dumps, browser profiles, or cached history files.
2. **Secret hygiene:** Never commit `.env` files, API keys, cookies, or personal browsing history.
3. **Polite crawling:** Respect small `--max-pages` limits during tests; do not run unbounded crawls from automated checks.
4. **Preserve routes & strategies:** Keep Flask routes (`/`, `/search`, `/history`), `COMPASS_PORT`, and PageRank strategy names (`classic`, `domain`, `temporal`) backward compatible.
5. **Clean HTML/JS:** Preserve `escHtml` escaping when modifying search/history rendering in `script.js` to avoid XSS issues.

## Verification Commands

```bash
python -m py_compile app.py crawl_and_index.py crawler.py db.py filter.py pagerank.py search_engine.py frontend.py
python crawl_and_index.py --help
```

Check `git status` before committing to ensure no generated `.db` files, `.csv` exports, or `__pycache__/` directories are staged.
