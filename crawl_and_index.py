#!/usr/bin/env python3
"""
crawl_and_index.py - Command-line utility to run web crawler & PageRank calculation.
"""
import argparse
import sys
from db import init_db
from pagerank import classic_pagerank, domain_aware_pagerank, temporal_pagerank

def main():
    parser = argparse.ArgumentParser(description="Compass Search: Crawl the web and compute PageRank.")
    parser.add_argument("--seed", default="https://en.wikipedia.org/wiki/Main_Page", help="Initial seed URL to begin crawling")
    parser.add_argument("--max-pages", type=int, default=50, help="Maximum number of pages to crawl")
    parser.add_argument("--strategy", choices=["classic", "domain", "temporal"], default="classic", help="PageRank calculation algorithm")
    parser.add_argument("--compute-rank-only", action="store_true", help="Skip crawling and only compute PageRank on existing database")

    args = parser.parse_args()
    init_db()

    if not args.compute_rank_only:
        print(f"🕷️ Starting crawler with seed: {args.seed} (Limit: {args.max_pages} pages)")
        try:
            from crawler import crawl
            crawl(args.seed, max_pages=args.max_pages)
        except Exception as exc:
            print(f"Crawler notice: {exc}")

    print(f"📊 Computing PageRank scores using [{args.strategy}] strategy...")
    if args.strategy == "classic":
        classic_pagerank()
    elif args.strategy == "domain":
        domain_aware_pagerank()
    elif args.strategy == "temporal":
        temporal_pagerank()

    print("✅ Search index updated and ready for queries!")

if __name__ == "__main__":
    main()
