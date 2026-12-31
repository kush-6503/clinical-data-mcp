# Clinical Data MCP Server

**Stack:** Python · FastMCP · Databricks SQL · SQLite · Streamlit · Pytest

Model Context Protocol server that lets Claude Desktop query curated clinical-trial aggregates through three read-only tools. All data is synthetic.

```mermaid
flowchart LR
  C[Claude Desktop] -->|MCP stdio| S[FastMCP server]
  S --> T[data_quality, trial_summary, portfolio_summary]
  T --> B{Backend}
  B --> D[(Databricks SQL)]
  B --> L[(SQLite, offline)]
  P[Bronze to Silver/Gold pipeline] --> D
  P --> L
  L --> UI[Streamlit dashboard]
```

![Dashboard](docs/dashboard.png)

## Safety design
No arbitrary SQL and no record-level output: trial IDs are pattern-checked, table names are fixed, SQLite is opened read-only.

## Results
| Evidence | Value | Type |
|---|---|---|
| Unit tests | 8 passed | Re-run December 2026 (SQLite) |
| Records | 37,002 total, 36,958 accepted, 44 quarantined | Re-run December 2026 (SQLite) |
| Claude Desktop `data_quality` call against Databricks | Same counts; first call timed out, retry succeeded | Historical run |
| Warm backend retrieval latency | About 493 ms average over 30 calls (not end-to-end MCP; raw timing log not retained) | Historical measurement |
| Packaging | Wheel published to a local Sonatype Nexus repository | Historical |

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python pipeline.py            # builds the synthetic SQLite data
python -m pytest -q
streamlit run dashboard.py
```
For Claude Desktop, copy `claude_desktop_config.example.json` into your configuration and use absolute paths. For Databricks mode, copy `.env.example` to `.env`. Never commit `.env`.
