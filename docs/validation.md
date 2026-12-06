# Validation log (M1)

Source: ABS Lending Indicators, first home buyers (`560124.xlsx` owner occupier, `560125.xlsx` investor), sheet `Data1`, **Original** series only.

Checks in `sql/02_validation.sql` — all return zero rows:
duplicate (segment, quarter, geography) keys; null / non-positive values; WA and Australia covering the same quarters; missing quarters; WA count above Australia.

Row counts: owner occupier 194 (97 quarters x 2 geographies, Sep 2002 to Sep 2026); investor 58 (29 quarters, Sep 2019 to Sep 2026).

## Hand reconciliation: owner occupier, quarter ending 30 Sep 2026

| Geography | Raw count | Clean count | Raw value ($m) | Clean value (AUD) |
|---|---|---|---|---|
| Australia | 25,714 | 25,714 | 15,860.5 | 15,860,500,000 |
| Western Australia | 3,204 | 3,204 | 1,991.3 | 1,991,300,000 |

Unit check: the script asserts the value series unit is `$ Millions` before multiplying by 1,000,000. Quarter dates in the workbook are the 1st of the quarter's last month and are converted to the true quarter-end date.
