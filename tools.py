"""Read-only, bounded aggregate tools. No arbitrary SQL or record-level output."""
import os, re, sqlite3
from pathlib import Path
from pipeline import DB

def query(table, trial=None):
    if table not in ('gold','quality'): raise ValueError('Invalid data product')
    if trial is not None and not re.fullmatch(r'T0[1-8]',trial): raise ValueError('Use T01 through T08')
    where=' WHERE trial_id = ?' if trial else ''
    params=(trial,) if trial else ()
    if os.getenv('CLINICAL_BACKEND','sqlite')=='databricks':
        from databricks import sql
        catalog=os.environ['DATABRICKS_CATALOG']; schema=os.getenv('DATABRICKS_SCHEMA','clinical_demo')
        if not all(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',x) for x in (catalog,schema)): raise ValueError('Invalid catalog/schema')
        with sql.connect(server_hostname=os.environ['DATABRICKS_SERVER_HOSTNAME'],http_path=os.environ['DATABRICKS_HTTP_PATH'],access_token=os.environ['DATABRICKS_TOKEN']) as conn:
            with conn.cursor() as cur:
                cur.execute(f'SELECT * FROM {catalog}.{schema}.{table}'+where,params)
                return [dict(zip([x[0] for x in cur.description],r)) for r in cur.fetchall()]
    path=Path(os.getenv('CLINICAL_DB',str(DB))).resolve()
    with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as conn:
        conn.row_factory=sqlite3.Row
        return [dict(r) for r in conn.execute(f'SELECT * FROM {table}'+where,params)]

def data_quality():
    """Return ingestion, accepted and quarantined record counts."""
    return query('quality')[0]

def trial_summary(trial_id: str):
    """Return aggregate enrollment and completion counts for a synthetic trial."""
    return sorted(query('gold',trial_id),key=lambda r:(r['country'],r['arm']))

def portfolio_summary():
    """Return aggregate counts by trial, country and study arm."""
    return sorted(query('gold'),key=lambda r:(r['trial_id'],r['country'],r['arm']))
