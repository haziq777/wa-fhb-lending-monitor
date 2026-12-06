import sys
from pathlib import Path
import openpyxl
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "etl"))
from build_kpis import build  # noqa: E402


@pytest.fixture(scope="module")
def con():
    return build()


def test_one_row_per_key(con):
    assert con.execute("select count(*) from (select 1 from lending group by segment,quarter_end,geography having count(*)>1)").fetchone()[0] == 0


def test_validation_sql_returns_no_rows(con):
    for q in (ROOT / "sql/02_validation.sql").read_text().split(";"):
        q = "\n".join(l for l in q.splitlines() if not l.startswith("--")).strip()
        if q:
            assert con.execute(q).fetchall() == []


def test_latest_quarter_reconciles_to_workbook(con):
    ws = openpyxl.load_workbook(ROOT / "data/raw/560124.xlsx", data_only=True)["Data1"]
    r = ws.max_row
    row = con.execute("select wa_loan_count, wa_loan_value_aud, au_loan_count, au_loan_value_aud from kpi_quarterly "
                      "where segment='owner_occupier' order by quarter_end desc limit 1").fetchone()
    assert row == (ws.cell(r, 7).value, round(ws.cell(r, 16).value * 1e6), ws.cell(r, 2).value, round(ws.cell(r, 11).value * 1e6))


def test_kpis_recomputed_independently(con):
    rows = con.execute("select quarter_end, wa_loan_count, au_loan_count, wa_loan_value_aud, wa_count_yoy, au_count_yoy, "
                       "wa_share_of_national, wa_growth_gap_pp, wa_avg_commitment_aud from kpi_quarterly "
                       "where segment='owner_occupier' order by quarter_end").fetchall()
    for i in (len(rows) - 1, len(rows) - 6):
        cur, prev = rows[i], rows[i - 4]
        wa_g = cur[1] / prev[1] - 1
        au_g = cur[2] / prev[2] - 1
        assert cur[4] == pytest.approx(wa_g)
        assert cur[5] == pytest.approx(au_g)
        assert cur[6] == pytest.approx(cur[1] / cur[2])
        assert cur[7] == pytest.approx((wa_g - au_g) * 100)
        assert cur[8] == pytest.approx(cur[3] / cur[1])


def test_first_four_quarters_have_no_yoy(con):
    n = con.execute("select count(*) from kpi_quarterly where segment='owner_occupier' and wa_count_yoy is null").fetchone()[0]
    assert n == 4
