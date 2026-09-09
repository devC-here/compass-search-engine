import os
import sqlite3
import requests
from db import get_conn, DB_PATH

def search_local(query: str, limit: int = 10) -> list[dict]:
    """
    Ranks local SQLite indexed pages combining FTS5 BM25 text relevance
    and computed PageRank authority scores.
    """
    if not os.path.exists(DB_PATH):
        return []

    clean_query = "".join(c for c in query if c.isalnum() or c.isspace()).strip()
    if not clean_query:
        return []

    results = []
    fts_expression = " ".join([f'"{t}"*' for t in clean_query.split()])

    try:
        with get_conn() as conn:
            cur = conn.cursor()
            # Attempt FTS5 BM25 search
            query_sql = """
            SELECT 
                p.url, 
                p.title, 
                p.snippet, 
                p.pagerank,
                bm25(fts_pages) AS bm25_score
            FROM fts_pages f
            JOIN pages p ON f.rowid = p.id
            WHERE fts_pages MATCH ?
            ORDER BY (bm25(fts_pages) - (p.pagerank * 10.0)) ASC
            LIMIT ?;
            """
            cur.execute(query_sql, (fts_expression, limit))
            rows = cur.fetchall()

            for r in rows:
                results.append({
                    "title": r["title"] or r["url"],
                    "url": r["url"],
                    "snippet": r["snippet"] or "Indexed page",
                    "pagerank": round(float(r["pagerank"]), 4),
                    "source": "local_index"
                })
    except Exception:
        # Fallback to standard LIKE matching if FTS5 table is empty or error occurs
        try:
            with get_conn() as conn:
                cur = conn.cursor()
                cur.execute("""
                    SELECT url, title, snippet, pagerank
                    FROM pages
                    WHERE title LIKE ? OR snippet LIKE ?
                    ORDER BY pagerank DESC
                    LIMIT ?;
                """, (f"%{clean_query}%", f"%{clean_query}%", limit))
                rows = cur.fetchall()
                for r in rows:
                    results.append({
                        "title": r["title"] or r["url"],
                        "url": r["url"],
                        "snippet": r["snippet"] or "Indexed page",
                        "pagerank": round(float(r["pagerank"]), 4),
                        "source": "local_index"
                    })
        except Exception:
            pass

    return results

def search_web(query: str, limit: int = 10) -> list[dict]:
    """
    Fetches real-time web results from DuckDuckGo Instant Answer API.
    Does not require an API key.
    """
    url = "https://api.duckduckgo.com/"
    params = {
        "q": query,
        "format": "json",
        "no_redirect": 1,
        "no_html": 1,
        "skip_disambig": 1
    }

    results = []
    try:
        resp = requests.get(url, params=params, timeout=5)
        data = resp.json()

        if data.get("AbstractText"):
            results.append({
                "title": data.get("Heading") or data.get("AbstractText")[:60],
                "url": data.get("AbstractURL") or "",
                "snippet": data.get("AbstractText"),
                "source": "web"
            })

        for topic in data.get("RelatedTopics", [])[:limit]:
            if "FirstURL" in topic and "Text" in topic:
                results.append({
                    "title": topic["Text"].split(" - ")[0],
                    "url": topic["FirstURL"],
                    "snippet": topic["Text"],
                    "source": "web"
                })
            elif "Topics" in topic:
                for sub in topic["Topics"][:3]:
                    if "FirstURL" in sub and "Text" in sub:
                        results.append({
                            "title": sub["Text"].split(" - ")[0],
                            "url": sub["FirstURL"],
                            "snippet": sub["Text"],
                            "source": "web"
                        })
    except Exception as exc:
        results.append({
            "title": "Web Search Unavailable",
            "url": "",
            "snippet": f"Could not reach web search provider: {exc}",
            "source": "error"
        })

    return results[:limit]

def search(query: str, min_local_results: int = 3, limit: int = 10) -> list[dict]:
    """
    Unified search entry point. Prioritizes local PageRank-indexed pages,
    and enriches or falls back to live web search if needed.
    """
    local_matches = search_local(query, limit=limit)
    if len(local_matches) >= min_local_results:
        return local_matches

    web_matches = search_web(query, limit=limit - len(local_matches))
    return local_matches + web_matches
