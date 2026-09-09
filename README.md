# 🧭 Compass: Full-Stack Web Crawler & PageRank Search Engine

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-Web%20API-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Database-SQLite%20FTS5-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)
[![NumPy](https://img.shields.io/badge/Algorithms-NumPy%20PageRank-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Compass** is an autonomous search engine and web indexing platform built from the ground up in Python. It pairs a multi-threaded web crawler and link graph analyzer with NumPy-based PageRank calculation, full-text SQLite search (FTS5 BM25), and a "Luxury Obsidian" dark aesthetic web interface + PyQt6 desktop launcher.

---

## ✨ Features

- **Multi-Threaded Web Crawler**: Crawls web pages with configurable depth limits, link extraction, domain boundaries, and garbage filtering.
- **3 PageRank Graph Algorithms**:
  - **Classic PageRank**: Power-iteration algorithm modeling random web surfer probabilities.
  - **Domain-Aware PageRank**: Mitigates link-farming by discounting intra-domain circular links.
  - **Temporal PageRank**: Weights recent links more heavily to surface up-to-date information.
- **Hybrid Ranking Engine**: Combines SQLite FTS5 BM25 textual relevance with PageRank link authority scores (`BM25 - (10.0 * PageRank)`), with seamless web search enrichment.
- **Modern Obsidian UI**: Dark-mode, glassmorphic web frontend with live instant query suggestions and search history.
- **Desktop Launcher**: Native PyQt6 wrapper to run the search engine as a standalone desktop browser.

---

## 📁 Repository Structure

```
compass-search-engine/
├── app.py                 # Flask search server & static frontend host
├── search_engine.py       # Hybrid BM25 + PageRank + Web query engine
├── db.py                  # SQLite FTS5 database auto-initializer
├── crawler.py             # Multi-threaded web crawler
├── pagerank.py            # Classic, Domain-Aware & Temporal PageRank
├── filter.py              # URL quality filters and thin content cleaners
├── crawl_and_index.py     # Unified CLI tool to crawl and compute rankings
├── frontend.py            # PyQt6 desktop window wrapper
├── index.html             # Obsidian luxury dark search interface
├── style.css              # Custom styling & animations
├── script.js              # Interactive UI client logic
├── requirements.txt       # Dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1. Installation

```bash
git clone https://github.com/your-username/compass-search-engine.git
cd compass-search-engine
pip install -r requirements.txt
```

### 2. Crawl and Build Your Search Index

Use the CLI tool to crawl a starting seed website and compute PageRank authority scores:

```bash
python crawl_and_index.py --seed "https://en.wikipedia.org/wiki/Computer_science" --max-pages 50 --strategy classic
```

To recompute PageRank scores on existing crawled data:
```bash
python crawl_and_index.py --compute-rank-only --strategy domain
```

### 3. Launch the Web Interface

```bash
python app.py
```
Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.

### 4. Launch Desktop Application (Optional)

```bash
python frontend.py
```

---

## 🔬 How the Ranking Math Works

1. **Adjacency Matrix Construction**:
   The crawler stores incoming and outgoing hyperlinks in the `links` table. An $N \times N$ column-normalized adjacency matrix $M$ is constructed where:
   $$M_{i,j} = \frac{1}{\text{outlinks}(j)}$$

2. **Power Iteration with Damping Factor ($\alpha = 0.85$)**:
   $$\mathbf{r}^{(k+1)} = \alpha M \mathbf{r}^{(k)} + \frac{1 - \alpha}{N} \mathbf{e}$$
   Iterated until $\|\mathbf{r}^{(k+1)} - \mathbf{r}^{(k)}\|_1 < 10^{-6}$.

3. **Composite Scoring**:
   $$\text{Final Rank} = \text{BM25}(\text{FTS5}) - (\text{PageRank} \times 10.0)$$

---

## 📄 License

MIT License. Designed for education, research, and independent search engine development.
