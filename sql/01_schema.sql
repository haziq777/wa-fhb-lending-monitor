-- Tidy fact table: one row per segment x quarter x geography
CREATE OR REPLACE TABLE lending AS
SELECT segment,
       CAST(quarter_end AS DATE) AS quarter_end,
       geography,
       CAST(loan_count AS BIGINT) AS loan_count,
       CAST(loan_value_aud AS BIGINT) AS loan_value_aud
FROM read_csv_auto('data/processed/lending_clean.csv');
