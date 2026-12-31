# Verification evidence

Recorded 31 December 2026. All data is synthetic. Workspace addresses, account details and tokens are left out.

## Evidence status

| Status | Meaning |
|---|---|
| Verified | Checked against a retained record or re-run |
| Recorded output | Copied from the author's saved Claude Desktop conversation |
| Author-confirmed | Historical result confirmed by the author; no log or publish record retained |

## Databricks SQL query history (verified)

Transcribed from the workspace's Query History. Times are US Eastern. The history itself expires, so this is a summary, not an export. 63 queries were listed for the last 30 days.

| When (2026) | What ran |
|---|---|
| 10 Dec, about 16:12 | `databricks/clinical_notebook.py`: schema creation, Delta table writes, count and uniqueness assertions |
| 10 to 11 Dec | `SELECT` on `clinical_demo.quality` and `clinical_demo.gold` from the Databricks SQL Connector for Python |
| 11 Dec, 01:48 to 01:49 | 33 queries: 1 warm-up and 10 further calls for each of the 3 tools |

In the 30 calls after warm-up, warehouse query duration was mostly about 94 to 150 ms (one took 272 ms), and calls started about 0.5 s apart. Warehouse duration is not client latency, and the history does not show whether the client was a direct Python script or an MCP session.

## Latency (author-confirmed)

About 493 ms average warm backend retrieval across 30 direct Python executions. This is not end-to-end MCP latency. The timing log was not retained.

## Test results (verified)

SQLite backend, 31 December 2026:

```text
$ python -m pytest -q
........                                                                 [100%]
8 passed
```

## MCP tool outputs (recorded output)

`data_quality`:

| total | accepted | rejected |
|---:|---:|---:|
| 37,002 | 36,958 | 44 |

`trial_summary` for `T01`: country US, arm A, 4,620 records, 1,578 completed.

`portfolio_summary`:

| trial | country | arm | records | completed |
|---|---|---|---:|---:|
| T01 | US | A | 4,620 | 1,578 |
| T02 | UK | A | 4,620 | 1,515 |
| T03 | IN | A | 4,619 | 1,557 |
| T04 | DE | A | 4,619 | 1,584 |
| T05 | US | B | 4,620 | 1,546 |
| T06 | UK | B | 4,620 | 1,561 |
| T07 | IN | B | 4,620 | 1,544 |
| T08 | DE | B | 4,620 | 1,508 |

Some calls timed out and succeeded on retry. The generator is deterministic, so SQLite and Databricks give the same numbers; these outputs alone do not show which backend answered.

## Package build (verified) and Nexus (author-confirmed)

On 31 December 2026, `python -m build --wheel` produced `kush_clinical_data_mcp-1.0.0-py3-none-any.whl`. It installed into a new virtual environment, and the installed `tools.data_quality()` returned the counts above from a SQLite database. This check did not use Nexus.

Building, publishing and installing the versioned package through Sonatype Nexus is author-confirmed.
