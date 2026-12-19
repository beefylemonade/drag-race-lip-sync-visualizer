# Drag Race Lip Sync Visualizer

An interactive graph of every lip sync in RuPaul's Drag Race, across all
seasons and franchises. Each queen is a node, and each lip sync is an edge
with an arrowhead on the winner's end.

> Work in progress. Demo: coming soon.

## How it works (planned architecture)

```mermaid
flowchart LR
    wiki[("Drag Race Wiki<br/>MediaWiki API")] --> etl["ETL pipeline<br/>Python + Gemini 2.5 Flash"]
    etl --> db[("PostgreSQL")]
    db --> api["FastAPI<br/>GET /graph"]
    api --> ui["React<br/>react-force-graph"]
```

1. **Extract:** season pages are fetched from the wiki and Gemini turns the
   lip sync text into structured data, validated with Pydantic.
2. **Store:** the data is loaded into PostgreSQL through SQLAlchemy.
3. **Serve:** FastAPI exposes the graph as nodes and links.
4. **Display:** a React app renders it as an interactive graph.

## Tech stack

| Layer | Technology |
|---|---|
| Extraction | Python 3.14, MediaWiki API, Gemini 2.5 Flash, Pydantic |
| Database | PostgreSQL, SQLAlchemy |
| API | FastAPI |
| Frontend | React, react-force-graph |
| DevOps | Docker, GitHub Actions, Render, Vercel, Supabase |

## Getting started (Windows PowerShell)

```powershell
git clone https://github.com/beefylemonade/drag-race-lip-sync-visualizer.git
cd drag-race-lip-sync-visualizer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
Copy-Item .env.example .env   # then fill in your values
python -m backend.config      # should print "Configuration OK"
```

## Project management

Work is tracked as user stories on the GitHub Project board.
See [docs/working-agreement.md](docs/working-agreement.md) and
[docs/backlog/user-stories.md](docs/backlog/user-stories.md).

## Data source and attribution

Attribution and license details will be completed before launch.

## Disclaimer

This is an unofficial fan project and is not affiliated with RuPaul's Drag Race, World of Wonder, or any network.
<!-- 

### Scraper Usage
- python report-generator.py --all
- python report-generator.py --franchise US
- python report-generator.py --franchise US --season 19

### Arguments

| Argument        | Description                                    |
|-----------------|------------------------------------------------|
| -a, --all       | Collect all franchises and seasons             |
| -f, --franchise | Franchise code (e.g. US, UK)                   |
| -s, --season    | Season number (optional, requires --franchise) |

### Franchises

| Code         | Franchise Title             |
|--------------|-----------------------------|
| US           | RuPaul's Drag Race          |
| UK           | Rupaul's Drag Race UK       |
| ...          | ...                         |

-->