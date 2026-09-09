import os
from flask import Flask, request, jsonify, send_from_directory
from db import init_db, log_query, fetch_history
from search_engine import search

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")
init_db()

@app.route("/")
def index():
    """Serves the Obsidian Luxury Search Interface."""
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/search", methods=["GET"])
def do_search():
    """Performs hybrid PageRank + Web search."""
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "No search query provided"}), 400

    try:
        log_query(q)
    except Exception:
        pass

    try:
        results = search(q, min_local_results=3, limit=10)
    except Exception as e:
        app.logger.exception("Search failed")
        return jsonify({"error": "Search error", "details": str(e)}), 500

    return jsonify({"results": results})

@app.route("/history", methods=["GET"])
def get_history():
    """Retrieves search query logs."""
    limit = int(request.args.get("limit", 50))
    try:
        data = fetch_history(limit=limit)
        return jsonify({"history": data})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    host = os.environ.get("COMPASS_HOST", "127.0.0.1")
    port = int(os.environ.get("COMPASS_PORT", 5000))
    print(f"🧭 Compass Search running at: http://{host}:{port}")
    app.run(host=host, port=port, debug=True)
