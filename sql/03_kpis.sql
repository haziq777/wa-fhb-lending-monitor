-- KPIs per segment x quarter x geography, then one wide row per quarter (WA vs Australia).
CREATE OR REPLACE TABLE kpi_geo AS
SELECT segment, quarter_end, geography, loan_count, loan_value_aud,
       loan_value_aud * 1.0 / loan_count                                        AS avg_commitment_aud,
       loan_count     * 1.0 / NULLIF(LAG(loan_count, 4)     OVER w, 0) - 1      AS count_yoy,
       loan_value_aud * 1.0 / NULLIF(LAG(loan_value_aud, 4) OVER w, 0) - 1      AS value_yoy
FROM lending
WINDOW w AS (PARTITION BY segment, geography ORDER BY quarter_end);

CREATE OR REPLACE TABLE kpi_geo2 AS
SELECT *, (1 + value_yoy) / NULLIF(1 + count_yoy, 0) - 1 AS avg_size_yoy  -- value = count x avg size
FROM kpi_geo;

CREATE OR REPLACE TABLE kpi_quarterly AS
SELECT w.segment, w.quarter_end,
       w.loan_count AS wa_loan_count,           a.loan_count AS au_loan_count,
       w.loan_value_aud AS wa_loan_value_aud,   a.loan_value_aud AS au_loan_value_aud,
       w.avg_commitment_aud AS wa_avg_commitment_aud, a.avg_commitment_aud AS au_avg_commitment_aud,
       w.count_yoy AS wa_count_yoy,   a.count_yoy AS au_count_yoy,
       w.value_yoy AS wa_value_yoy,   a.value_yoy AS au_value_yoy,
       w.avg_size_yoy AS wa_avg_size_yoy, a.avg_size_yoy AS au_avg_size_yoy,
       w.loan_count * 1.0 / a.loan_count AS wa_share_of_national,
       (w.count_yoy - a.count_yoy) * 100 AS wa_growth_gap_pp
FROM kpi_geo2 w JOIN kpi_geo2 a
  ON w.segment = a.segment AND w.quarter_end = a.quarter_end
WHERE w.geography = 'Western Australia' AND a.geography = 'Australia'
ORDER BY w.segment, w.quarter_end;
