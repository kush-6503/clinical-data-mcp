"""Deterministic synthetic clinical data; no real patient information."""
import csv, random, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DB=ROOT/'data'/'clinical.db'

def records():
    rng=random.Random(42)
    for i in range(37002):
        yield (f'R{i:06}', f'T{1+i%8:02}', ['US','UK','IN','DE'][i%4], ['A','B'][(i//4)%2], -1 if i<44 else rng.randint(18,85), ['completed','active','withdrawn'][rng.randrange(3)])

DDL='record_id TEXT, trial_id TEXT, country TEXT, arm TEXT, age INTEGER, status TEXT'
VALID="record_id IS NOT NULL AND trial_id IS NOT NULL AND country IN ('US','UK','IN','DE') AND arm IN ('A','B') AND age BETWEEN 18 AND 85 AND status IN ('completed','active','withdrawn')"
GOLD="SELECT trial_id,country,arm,COUNT(*) AS records,SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) AS completed FROM silver GROUP BY trial_id,country,arm"

def build(db=DB):
    db=Path(db); db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db) as c:
        for t in ('gold','quality','quarantine','silver','bronze'): c.execute(f'DROP TABLE IF EXISTS {t}')
        c.execute(f'CREATE TABLE bronze ({DDL})')
        c.executemany('INSERT INTO bronze VALUES (?,?,?,?,?,?)',records())
        c.execute(f'CREATE TABLE silver AS SELECT * FROM bronze WHERE COALESCE(({VALID}),0)')
        c.execute(f'CREATE TABLE quarantine AS SELECT *, \'validation_failed\' AS reason FROM bronze WHERE NOT COALESCE(({VALID}),0)')
        c.execute(f'CREATE TABLE gold AS {GOLD}')
        c.execute('CREATE TABLE quality AS SELECT (SELECT COUNT(*) FROM bronze) AS total, (SELECT COUNT(*) FROM silver) AS accepted, (SELECT COUNT(*) FROM quarantine) AS rejected')
        return c.execute('SELECT * FROM quality').fetchone()

if __name__=='__main__':
    print('total, accepted, rejected:',build())
    with (DB.parent/'synthetic_clinical.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['record_id','trial_id','country','arm','age','status']); w.writerows(records())
