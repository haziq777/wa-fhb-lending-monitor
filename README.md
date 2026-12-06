# WA First-Home Buyer Lending Monitor

**Question:** is Western Australia's first-home-buyer lending leading or lagging the nation, and is the change in lending value driven by volume or by loan size?

**Answer (owner-occupier first home buyers, quarter ending Sep 2026):**
- WA lagged national growth in new loan commitments for 14 straight quarters, then led in Sep 2026: WA fell 6.8% year on year against 12.1% nationally (gap +5.3 pp). The lead comes from a weaker national market, not a stronger WA one.
- WA lending value is up 9.2% even though loan counts fell, because the average commitment rose 17.1% to about $621,500.
- Watch: WA's national share (12.5%) and whether average loan size keeps outgrowing counts, a sign of affordability pressure.

**Live dashboard:** https://haziq777.github.io/wa-fhb-lending-monitor/ (static page built by `make static`; the Streamlit version runs locally with `make app`).

## Pipeline
`ABS workbooks (Original series)` → `etl/clean_abs.py` (drop metadata, reshape, $m → $) → `sql/` (DuckDB: validation, YoY KPIs with `LAG(…, 4)`, WA vs Australia) → `data/processed/kpi_quarterly.csv` → `app/dashboard.py` (Streamlit + Plotly).

| KPI | Definition |
|---|---|
| Count / value growth YoY | this quarter ÷ same quarter last year − 1 |
| Average commitment | loan value (AUD) ÷ loan count |
| WA share | WA count ÷ Australia count |
| WA growth gap | WA count growth − Australia count growth, in percentage points |
| Value driver | (1 + value growth) = (1 + count growth) × (1 + average size growth) |

## Run it
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make all     # clean data, build KPIs, run tests
make app     # open the dashboard
```

## Data quality
Five SQL checks (`sql/02_validation.sql`) and 5 pytest tests cover key uniqueness, gaps, nulls, a hand reconciliation of the latest quarter to the raw workbook, and independent recomputation of the KPIs. See `docs/validation.md`.

## Limitations
Original (not seasonally adjusted) series, so compare only year on year. Figures are ABS first home buyer commitments and are subject to revision. A gap above zero can mean WA fell less than Australia, not that WA grew.

Source: Australian Bureau of Statistics, Lending Indicators (5601.0), first home buyers, new loan commitments.
