import sqlite3
import os
from contextlib import closing

DB_PATH = os.environ.get("COMPASS_DB", "search_engine.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes search database tables and full-text search indexes."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()

        # 1. Crawled Pages
        cur.execute("""
        CREATE TABLE IF NOT EXISTS pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE NOT NULL,
            title TEXT,
            snippet TEXT,
            pagerank REAL DEFAULT 1.0,
            crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 2. Link Graph for PageRank
        cur.execute("""
        CREATE TABLE IF NOT EXISTS links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_url TEXT NOT NULL,
            to_url TEXT NOT NULL,
            UNIQUE(from_url, to_url)
        );
        """)

        # 3. Query History
        cur.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 4. Full-Text Search (FTS5) Table
        try:
            cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS fts_pages USING fts5(url UNINDEXED, title, snippet);")
        except sqlite3.OperationalError:
            # Fallback if FTS5 is not compiled in sqlite3 build
            pass

        conn.commit()

def log_query(q: str):
    """Logs search query into database history."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO history (query) VALUES (?)", (q,))
        conn.commit()

def fetch_history(limit: int = 50):
    """Retrieves recent user search queries."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.cursor()
        cur.execute("SELECT query, created_at FROM history ORDER BY created_at DESC LIMIT ?", (limit,))
        return [{"query": r[0], "created_at": str(r[1])} for r in cur.fetchall()]
