-- Last 8 quarters: lead/lag summary and value-growth drivers (owner-occupier FHB).
SELECT COUNT(*) AS quarters,
       COUNT(*) FILTER (WHERE wa_growth_gap_pp > 0) AS quarters_wa_led,
       ROUND(AVG(wa_growth_gap_pp), 1) AS avg_gap_pp,
       ROUND(AVG(wa_count_yoy) * 100, 1) AS avg_wa_count_yoy_pct,
       ROUND(AVG(au_count_yoy) * 100, 1) AS avg_au_count_yoy_pct,
       ROUND(AVG(wa_value_yoy) * 100, 1) AS avg_wa_value_yoy_pct,
       ROUND(AVG(wa_avg_size_yoy) * 100, 1) AS avg_wa_avg_size_yoy_pct
FROM (SELECT * FROM kpi_quarterly WHERE segment = 'owner_occupier' ORDER BY quarter_end DESC LIMIT 8);
