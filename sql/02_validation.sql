-- Each query should return zero rows (a failed check returns the offending rows).
-- 1. quarter x geography appears once per segment
SELECT 'duplicate_key' AS check, segment, quarter_end, geography, COUNT(*) n
FROM lending GROUP BY ALL HAVING COUNT(*) > 1;

-- 2. no nulls or non-positive values
SELECT 'bad_value' AS check, * FROM lending
WHERE loan_count IS NULL OR loan_value_aud IS NULL OR loan_count <= 0 OR loan_value_aud <= 0;

-- 3. WA and Australia cover identical quarters, and no quarter is missing
SELECT 'geo_mismatch' AS check, segment, quarter_end FROM lending
GROUP BY ALL HAVING COUNT(DISTINCT geography) <> 2;

SELECT 'quarter_gap' AS check, segment, quarter_end, prev FROM (
  SELECT segment, quarter_end, LAG(quarter_end) OVER (PARTITION BY segment, geography ORDER BY quarter_end) prev
  FROM lending) WHERE prev IS NOT NULL AND date_diff('month', prev, quarter_end) <> 3;

-- 4. WA must be smaller than Australia
SELECT 'wa_gt_au' AS check, w.segment, w.quarter_end FROM lending w JOIN lending a
  ON w.segment = a.segment AND w.quarter_end = a.quarter_end
WHERE w.geography = 'Western Australia' AND a.geography = 'Australia' AND w.loan_count >= a.loan_count;
