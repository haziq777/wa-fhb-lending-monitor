"""Run the SQL files against data/processed/lending_clean.csv and export kpi_quarterly.csv."""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent


def build(db=None):
    con = duckdb.connect(db or ":memory:")
    import os
    os.chdir(ROOT)
    for f in ("sql/01_schema.sql", "sql/03_kpis.sql"):
        con.execute((ROOT / f).read_text())
    return con


if __name__ == "__main__":
    con = build()
    out = ROOT / "data" / "processed" / "kpi_quarterly.csv"
    con.execute(f"COPY kpi_quarterly TO '{out}' (HEADER, DELIMITER ',')")
    print("wrote", out.relative_to(ROOT))
    print(con.execute("""select quarter_end, wa_loan_count, round(wa_count_yoy*100,1) wa_yoy, round(au_count_yoy*100,1) au_yoy,
        round(wa_growth_gap_pp,1) gap, round(wa_share_of_national*100,1) share, round(wa_avg_commitment_aud) wa_avg,
        round(wa_value_yoy*100,1) wa_val_yoy, round(wa_avg_size_yoy*100,1) wa_size_yoy
        from kpi_quarterly where segment='owner_occupier' order by quarter_end desc limit 9""").fetchdf().to_string())
