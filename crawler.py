import sqlite3
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urlunparse
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import queue
import time

# --- Configuration ---
DB_NAME = "search_engine.db"
CSV_FILE = "top-1m.csv"
CRAWL_LIMIT = 2000
DEPTH_LIMIT = 3
MAX_WORKERS = 60 # Optimized for speed vs RAM
WRITE_BATCH_SIZE = 25

BLOCKLIST_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".svg", ".pdf", ".zip", ".exe"}
BLOCKLIST_KEYWORDS = {"login", "signup", "cart", "checkout", "reset-password"}

# Thread-safe queue for the Writer Thread
result_queue = queue.Queue()

# --- Helper Functions ---
def _build_session():
    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"})
    retry = Retry(total=2, backoff_factor=0.3, status_forcelist=(429, 500, 502, 503, 504))
    adapter = HTTPAdapter(max_retries=retry, pool_connections=MAX_WORKERS, pool_maxsize=MAX_WORKERS)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s

def normalize_url(url: str) -> str:
    if not url: return ""
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"): return ""
        # Remove fragments and tracking params
        p = p._replace(fragment="")
        return urlunparse(p)
    except: return ""

def is_relevant_url(url: str) -> bool:
    u = url.lower()
    return not (any(u.endswith(ext) for ext in BLOCKLIST_EXTENSIONS) or 
                any(bad in u for bad in BLOCKLIST_KEYWORDS))

# --- Database Operations ---
def fetch_next_batch(conn, limit=MAX_WORKERS):
    cur = conn.cursor()
    cur.execute("SELECT id, url, depth FROM queue LIMIT ?", (limit,))
    rows = cur.fetchall()
    if not rows: return []
    ids = [r[0] for r in rows]
    cur.execute(f"DELETE FROM queue WHERE id IN ({','.join(['?']*len(ids))})", ids)
    conn.commit()
    return [(r[1], r[2]) for r in rows]

def db_worker():
    """Single thread dedicated to DB writes to prevent 'Database is Locked' errors."""
    conn = sqlite3.connect(DB_NAME, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    
    pages_buf, links_buf = [], []
    
    while True:
        try:
            item = result_queue.get(timeout=3)
            if item is None: break 
            
            p_row, l_rows, depth = item
            if p_row: pages_buf.append(p_row)
            if l_rows: links_buf.extend(l_rows)
            
            if len(pages_buf) >= WRITE_BATCH_SIZE:
                _commit_to_db(conn, pages_buf, links_buf, depth)
                pages_buf.clear(); links_buf.clear()
            result_queue.task_done()
        except queue.Empty:
            if pages_buf or links_buf:
                _commit_to_db(conn, pages_buf, links_buf, 0)
                pages_buf.clear(); links_buf.clear()

    conn.close()

def _commit_to_db(conn, pages, links, depth):
    cur = conn.cursor()
    cur.execute("BEGIN IMMEDIATE")
    try:
        cur.executemany("INSERT OR IGNORE INTO pages (url, title, snippet, crawled) VALUES (?,?,?,1)", pages)
        cur.executemany("INSERT INTO links (from_url, to_url) VALUES (?,?)", links)
        if depth + 1 <= DEPTH_LIMIT:
            # Only queue unique URLs we haven't seen in 'pages'
            unique_links = [(l[1], depth + 1) for l in links]
            cur.executemany("INSERT OR IGNORE INTO queue (url, depth) VALUES (?,?)", unique_links)
        conn.execute("COMMIT")
    except Exception as e:
        conn.execute("ROLLBACK")
        print(f"Commit Error: {e}")

# --- Crawler Worker ---
def crawl_page(url, depth, session):
    try:
        # stream=True + content-length check prevents downloading huge files
        with session.get(url, timeout=8, stream=True) as resp:
            if "text/html" not in resp.headers.get("Content-Type", ""): return False
            content = resp.raw.read(500000).decode('utf-8', 'ignore') # Read first 0.5MB
            
        soup = BeautifulSoup(content, "lxml") # Needs: pip install lxml
        title = (soup.title.string or "No Title").strip()[:150]
        snippet = soup.get_text(separator=' ', strip=True)[:400]

        links = []
        for a in soup.find_all("a", href=True):
            abs_url = normalize_url(urljoin(url, a.get("href")))
            if abs_url and is_relevant_url(abs_url):
                links.append((url, abs_url))
        
        result_queue.put(((url, title, snippet), links, depth))
        return True
    except: return False

# --- Main Execution ---
def main():
    # Setup DB Tables
    init_conn = sqlite3.connect(DB_NAME)
    init_conn.executescript("""
        CREATE TABLE IF NOT EXISTS pages (id INTEGER PRIMARY KEY, url TEXT UNIQUE, title TEXT, snippet TEXT, crawled INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS links (id INTEGER PRIMARY KEY, from_url TEXT, to_url TEXT);
        CREATE TABLE IF NOT EXISTS queue (id INTEGER PRIMARY KEY, url TEXT UNIQUE, depth INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS idx_pages_url ON pages(url);
    """)
    # Add seeds if empty
    if init_conn.execute("SELECT COUNT(*) FROM queue").fetchone()[0] == 0:
        df = pd.read_csv(CSV_FILE, names=["id", "url"])
        seeds = [(normalize_url("https://" + str(u)), 0) for u in df["url"].head(200)]
        init_conn.executemany("INSERT OR IGNORE INTO queue (url, depth) VALUES (?,?)", seeds)
        init_conn.commit()
    init_conn.close()

    # Start Writer Thread
    writer = threading.Thread(target=db_worker, daemon=True)
    writer.start()

    session = _build_session()
    crawled_count = 0
    pbar = tqdm(total=CRAWL_LIMIT, desc="Crawling")

    # Reader Connection
    read_conn = sqlite3.connect(DB_NAME)

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        while crawled_count < CRAWL_LIMIT:
            batch = fetch_next_batch(read_conn)
            if not batch: 
                print("Queue empty. Waiting for workers...")
                time.sleep(2)
                continue

            futures = {executor.submit(crawl_page, url, d, session): url for url, d in batch}
            for f in as_completed(futures):
                if f.result():
                    crawled_count += 1
                    pbar.update(1)
                if crawled_count >= CRAWL_LIMIT: break

    result_queue.put(None) # Stop writer
    writer.join()
    read_conn.close()
    print("✅ Done! Run PageRank next.")

if __name__ == "__main__":
    main()