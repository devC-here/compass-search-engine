"""
pagerank.py - Multiple PageRank strategies for the search engine
---------------------------------------------------------------
This module connects to your crawl database (search_engine.db),
computes PageRank scores with different algorithms, and stores
the updated scores back into the pages table.
"""

import sqlite3
import numpy as np
from urllib.parse import urlparse

# -------------------------
# Base Helper
# -------------------------
def _build_matrix(links, urls, domain_weighting=False):
    """Build adjacency matrix from links"""
    n = len(urls)
    url_index = {url: i for i, url in enumerate(urls)}
    M = np.zeros((n, n))

    # optional domain weighting
    domain_counts = {}
    if domain_weighting:
        for u in urls:
            domain = urlparse(u).netloc
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
        domain_weights = {u: 1 / domain_counts[urlparse(u).netloc] for u in urls}
    else:
        domain_weights = {u: 1.0 for u in urls}

    for from_url, to_url in links:
        if from_url in url_index and to_url in url_index:
            M[url_index[to_url], url_index[from_url]] = domain_weights[to_url]

    # normalize columns
    for j in range(n):
        col_sum = M[:, j].sum()
        if col_sum > 0:
            M[:, j] /= col_sum
        else:
            M[:, j] = 1.0 / n  # dangling node

    return M, url_index


# -------------------------
# Classic PageRank
# -------------------------
def classic_pagerank(db="search_engine.db", damping=0.85, max_iter=100, tol=1e-6):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute("SELECT from_url, to_url FROM links")
    links = cur.fetchall()
    if not links:
        return

    urls = list(set([l[0] for l in links] + [l[1] for l in links]))
    M, url_index = _build_matrix(links, urls)

    n = len(urls)
    rank = np.ones(n) / n

    for _ in range(max_iter):
        new_rank = (1 - damping) / n + damping * M @ rank
        if np.linalg.norm(new_rank - rank, 1) < tol:
            break
        rank = new_rank

    for i, url in enumerate(urls):
        cur.execute("UPDATE pages SET pagerank=? WHERE url=?", (float(rank[i]), url))
    conn.commit()
    conn.close()
    print("✅ Classic PageRank computed.")


# -------------------------
# Domain-Aware PageRank
# -------------------------
def domain_pagerank(db="search_engine.db", damping=0.85, max_iter=100, tol=1e-6):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute("SELECT from_url, to_url FROM links")
    links = cur.fetchall()
    if not links:
        return

    urls = list(set([l[0] for l in links] + [l[1] for l in links]))
    M, url_index = _build_matrix(links, urls, domain_weighting=True)

    n = len(urls)
    rank = np.ones(n) / n

    for _ in range(max_iter):
        new_rank = (1 - damping) / n + damping * M @ rank
        if np.linalg.norm(new_rank - rank, 1) < tol:
            break
        rank = new_rank

    for i, url in enumerate(urls):
        cur.execute("UPDATE pages SET pagerank=? WHERE url=?", (float(rank[i]), url))
    conn.commit()
    conn.close()
    print("✅ Domain-Aware PageRank computed.")


# -------------------------
# Temporal PageRank (freshness boost)
# -------------------------
def temporal_pagerank(db="search_engine.db", damping=0.85, max_iter=100, tol=1e-6, decay=0.0001):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute("SELECT from_url, to_url FROM links")
    links = cur.fetchall()
    if not links:
        return

    urls = list(set([l[0] for l in links] + [l[1] for l in links]))
    M, url_index = _build_matrix(links, urls)

    n = len(urls)
    rank = np.ones(n) / n

    for _ in range(max_iter):
        new_rank = (1 - damping) / n + damping * M @ rank
        if np.linalg.norm(new_rank - rank, 1) < tol:
            break
        rank = new_rank

    # freshness adjustment (requires `crawl_date` in pages table ideally)
    # for now, just apply uniform slight boost for experimentation
    rank = rank * np.exp(-decay * np.arange(n))

    for i, url in enumerate(urls):
        cur.execute("UPDATE pages SET pagerank=? WHERE url=?", (float(rank[i]), url))
    conn.commit()
    conn.close()
    print("✅ Temporal PageRank computed (with freshness boost).")

def sparse_pagerank(db="search_engine.db", damping=0.85, max_iter=50, tol=1e-6):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    cur.execute("SELECT from_url, to_url FROM links")
    edges = cur.fetchall()
    if not edges:
        return

    # Build adjacency list
    outlinks = {}
    urls = set()
    for u, v in edges:
        urls.add(u)
        urls.add(v)
        outlinks.setdefault(u, []).append(v)

    urls = list(urls)
    n = len(urls)
    url_index = {u: i for i, u in enumerate(urls)}

    # Initialize ranks
    rank = np.ones(n) / n

    for it in range(max_iter):
        new_rank = np.ones(n) * (1 - damping) / n
        for u, outs in outlinks.items():
            if not outs:
                continue
            share = rank[url_index[u]] / len(outs)
            for v in outs:
                if v in url_index:
                    new_rank[url_index[v]] += damping * share
        # convergence check
        if np.linalg.norm(new_rank - rank, 1) < tol:
            break
        rank = new_rank

    # Save ranks
    for i, url in enumerate(urls):
        cur.execute("UPDATE pages SET pagerank=? WHERE url=?", (float(rank[i]), url))
    conn.commit()
    conn.close()
    print(f"✅ Sparse PageRank computed on {n} pages.")
