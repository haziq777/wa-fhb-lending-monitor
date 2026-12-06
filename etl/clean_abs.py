"""Clean ABS Lending Indicators (first home buyers) workbooks into a tidy table.

Output columns: segment, quarter_end, geography, loan_count, loan_value_aud
Keeps only Original series for Western Australia and Total Australia.
Also writes a lookup of the series IDs, units and series types used.

Usage: python etl/clean_abs.py
"""
import calendar
import csv
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
LOOKUP = ROOT / "data" / "lookup"

# workbook -> segment label
SOURCES = {"560124.xlsx": "owner_occupier", "560125.xlsx": "investor"}
GEOGRAPHIES = {"Total Australia": "Australia", "Western Australia": "Western Australia"}

# Data1 layout: row 1 series name, 2 unit, 3 series type, 10 series ID, data from row 11
ROW_NAME, ROW_UNIT, ROW_TYPE, ROW_ID, ROW_DATA = 1, 2, 3, 10, 11


def quarter_end(d):
    """ABS dates are the 1st of the quarter's last month; return the true quarter-end."""
    return d.replace(day=calendar.monthrange(d.year, d.month)[1]).date().isoformat()


def parse_series(name):
    parts = [p.strip() for p in name.split(";") if p.strip()]
    return parts[-3], parts[-1]  # geography, measure (Number / Value)


def clean(path, segment):
    ws = openpyxl.load_workbook(path, data_only=True)["Data1"]
    cols = {}  # (geography, measure) -> column index
    lookup = []
    for c in range(2, ws.max_column + 1):
        name = ws.cell(ROW_NAME, c).value
        if not name:
            continue
        geo, measure = parse_series(name)
        stype = ws.cell(ROW_TYPE, c).value
        if stype != "Original" or geo not in GEOGRAPHIES:
            continue
        cols[(GEOGRAPHIES[geo], measure)] = c
        lookup.append({
            "segment": segment, "geography": GEOGRAPHIES[geo], "measure": measure,
            "unit": ws.cell(ROW_UNIT, c).value, "series_type": stype,
            "series_id": ws.cell(ROW_ID, c).value, "source_file": path.name,
        })
    assert len(cols) == 4, f"{path.name}: expected 4 series, found {sorted(cols)}"

    rows = []
    for r in range(ROW_DATA, ws.max_row + 1):
        d = ws.cell(r, 1).value
        if d is None:
            continue
        for geo in GEOGRAPHIES.values():
            count = ws.cell(r, cols[(geo, "Number")]).value
            value_m = ws.cell(r, cols[(geo, "Value")]).value
            units = {x["unit"] for x in lookup if x["geography"] == geo and x["measure"] == "Value"}
            assert units == {"$ Millions"}, f"unexpected value unit {units}"
            rows.append({
                "segment": segment, "quarter_end": quarter_end(d), "geography": geo,
                "loan_count": int(count),
                "loan_value_aud": round(float(value_m) * 1_000_000),
            })
    return rows, lookup


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    LOOKUP.mkdir(parents=True, exist_ok=True)
    all_rows, all_lookup = [], []
    for fname, segment in SOURCES.items():
        rows, lookup = clean(RAW / fname, segment)
        all_rows += rows
        all_lookup += lookup
        print(f"{fname}: {len(rows)} rows")
    for path, data in ((OUT / "lending_clean.csv", all_rows), (LOOKUP / "series_ids.csv", all_lookup)):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
