-- 03_tier_bullwhip_summary.sql
-- Latest-quarter tier median working-capital benchmark (excluding pure IP firms with zero physical inventory).

CREATE OR REPLACE VIEW vw_tier_latest_ccc AS
WITH phys_firms AS (
    SELECT stock_id
    FROM vw_quarterly_working_capital
    GROUP BY stock_id
    HAVING COUNT(dio_days) >= 16 AND MEDIAN(inventory_ntd) > 1e7
),
latest_q AS (
    SELECT stock_id, MAX(q_end) AS max_q_end
    FROM vw_quarterly_working_capital
    WHERE dio_days IS NOT NULL
    GROUP BY stock_id
)
SELECT
    w.tier,
    w.tier_rank,
    COUNT(*) AS firms_n,
    ROUND(MEDIAN(w.dio_days), 1) AS latest_median_dio_days,
    ROUND(MEDIAN(w.dso_days), 1) AS latest_median_dso_days,
    ROUND(MEDIAN(w.dpo_days), 1) AS latest_median_dpo_days,
    ROUND(MEDIAN(w.ccc_days), 1) AS latest_median_ccc_days,
    ROUND(MEDIAN(w.gross_margin_pct), 2) AS latest_median_gm_pct,
    ROUND(SUM(w.revenue_ntd) / 1e9, 2) AS latest_total_rev_bn_ntd,
    ROUND(SUM(w.inventory_ntd) / 1e9, 2) AS latest_total_inv_bn_ntd
FROM vw_quarterly_working_capital w
JOIN phys_firms p ON p.stock_id = w.stock_id
JOIN latest_q l ON l.stock_id = w.stock_id AND l.max_q_end = w.q_end
GROUP BY w.tier, w.tier_rank;
-- Views carry no ORDER BY; callers sort (e.g. ORDER BY tier_rank).
