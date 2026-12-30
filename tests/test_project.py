import pytest, sqlite3
from pipeline import build
from tools import data_quality, trial_summary, portfolio_summary, query
@pytest.fixture(autouse=True)
def setup(tmp_path,monkeypatch):
    path=tmp_path/'clinical.db'; build(path); monkeypatch.setenv('CLINICAL_DB',str(path)); monkeypatch.setenv('CLINICAL_BACKEND','sqlite'); return path

def test_counts(): assert data_quality()=={'total':37002,'accepted':36958,'rejected':44}
def test_gold_reconciles(): assert sum(r['records'] for r in portfolio_summary())==36958
def test_trial_filter(): assert all(r['trial_id']=='T01' for r in trial_summary('T01')) and trial_summary('T01')
def test_injection():
    with pytest.raises(ValueError): trial_summary("T01' OR 1=1 --")
def test_no_raw_data():
    with pytest.raises(ValueError): query('bronze')
def test_completion_bounds(): assert all(0<=r['completed']<=r['records'] for r in portfolio_summary())
def test_idempotent(setup): assert build(setup)==(37002,36958,44)
def test_unique(setup):
    with sqlite3.connect(setup) as c: assert c.execute('SELECT COUNT(DISTINCT record_id) FROM silver').fetchone()[0]==36958
