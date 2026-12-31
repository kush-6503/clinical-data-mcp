# Clinical Data MCP Server

**Stack:** Python · PySpark · Delta Lake · Unity Catalog · Databricks SQL · FastMCP · SQLite · Streamlit · Pytest · Sonatype Nexus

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

## Part of the AI-Powered Clinical Data Product & MCP Integration Platform

This repository is the **MCP access and dashboard** component. The other component is [Clinical Trial Data Platform](https://github.com/kush-6503/clinical-trial-databricks-ml-platform).

The two are complementary. Each runs its own pipeline and writes its own tables (`clinical_trial_portfolio` and `clinical_demo`). The MCP server does not read the data platform's Gold tables.

## Highlights
- Bronze, Silver and Gold Delta tables built with PySpark in Unity Catalog (`databricks/clinical_notebook.py`).
- 37,002 synthetic records: 36,958 accepted (99.88%), 44 invalid records quarantined.
- Claude Desktop connected to Databricks SQL through three read-only tools: `data_quality`, `trial_summary`, `portfolio_summary`.
- Streamlit dashboard for trial analytics and data quality monitoring (offline SQLite data).
- 8 automated tests.
- Versioned Python package built, published to and installed from Sonatype Nexus (see evidence below).

## Safety design
No arbitrary SQL and no record-level output: trial IDs are pattern-checked, table names are fixed, SQLite is opened read-only.

## Results

### Independently verified (31 December 2026)
| Item | Evidence |
|---|---|
| 8 automated tests pass | Re-run on SQLite |
| 37,002 total, 36,958 accepted, 44 quarantined | Re-run on SQLite |
| Delta tables created and queried on Databricks (December 2026) | Databricks notebook run and SQL query history |
| 30-call benchmark structure (3 tools x 10 timed calls) | SQL query history; it does not record client-side latency |
| Wheel builds and installs in a clean environment | Local build, not through Nexus |

### Historical results confirmed by the author
No timing log or repository publish record is retained for these.

| Item | Result |
|---|---|
| Warm backend retrieval latency | About 493 ms average across 30 direct Python executions (not end-to-end MCP) |
| Sonatype Nexus | Versioned package built, published and installed |
| Claude Desktop `data_quality` call against Databricks | Same counts; first call timed out, retry succeeded |

Details: [verification evidence](docs/verification_evidence.md).

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python pipeline.py            # builds the synthetic SQLite data
python -m pytest -q
streamlit run dashboard.py
```
For Claude Desktop, copy `claude_desktop_config.example.json` into your configuration and use absolute paths. For Databricks mode, copy `.env.example` to `.env`. Never commit `.env`.
